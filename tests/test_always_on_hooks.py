import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AlwaysOnHookTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.plugin_root = Path(self.temp_dir.name) / "plugin with spaces"
        shutil.copytree(ROOT / "hooks", self.plugin_root / "hooks")
        shutil.copytree(ROOT / "skills", self.plugin_root / "skills")
        self.config_dir = Path(self.temp_dir.name) / "claude config"
        self.config_dir.mkdir()

    def runtimes(self):
        runtimes = []
        if node := shutil.which("node"):
            runtimes.append(("node", [node, self.plugin_root / "hooks" / "always-on.mjs"]))
        if sh := shutil.which("sh"):
            runtimes.append(("sh", [sh, self.plugin_root / "hooks" / "always-on.sh"]))
        if powershell := shutil.which("pwsh") or shutil.which("powershell"):
            runtimes.append(
                (
                    "powershell",
                    [
                        powershell,
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        self.plugin_root / "hooks" / "always-on.ps1",
                    ],
                )
            )
        return runtimes

    def run_hook(self, command):
        env = os.environ.copy()
        env["CLAUDE_CONFIG_DIR"] = str(self.config_dir)
        return subprocess.run(
            [str(part) for part in command],
            check=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )

    def run_codex_hook(self, plugin_root=None, *, set_env=True, substitute_command=False):
        config = json.loads((ROOT / "hooks" / "hooks.json").read_text())
        hook = config["hooks"]["SessionStart"][0]["hooks"][0]
        env = os.environ.copy()
        env["CLAUDE_CONFIG_DIR"] = str(self.config_dir)
        plugin_root = plugin_root or self.plugin_root
        command = hook["command"]
        if set_env:
            env["CLAUDE_PLUGIN_ROOT"] = str(plugin_root)
            env["PLUGIN_ROOT"] = str(plugin_root)
        else:
            env.pop("CLAUDE_PLUGIN_ROOT", None)
            env.pop("PLUGIN_ROOT", None)
        if substitute_command:
            command = command.replace("${CLAUDE_PLUGIN_ROOT}", str(plugin_root))
        return subprocess.run(
            command,
            check=False,
            capture_output=True,
            env=env,
            input=json.dumps(
                {
                    "session_id": "test-session",
                    "cwd": str(self.plugin_root),
                    "hook_event_name": "SessionStart",
                    "source": "startup",
                }
            ),
            shell=True,
            text=True,
        )

    @staticmethod
    def normalize(stdout):
        # The banner embeds the flag path. On Windows the sh runtime joins it
        # with "/" while node and PowerShell join with "\"; both name the same
        # file, so unify separators (and newlines) before comparing runtimes.
        return stdout.replace("\r\n", "\n").replace("\\", "/")

    def test_hook_is_silent_without_opt_in_flag(self):
        self.assertTrue(self.runtimes(), "no hook runtime is available")

        for name, command in self.runtimes():
            with self.subTest(runtime=name):
                result = self.run_hook(command)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stdout)
                self.assertEqual("", result.stderr)

    def test_runtimes_strip_frontmatter_with_trailing_whitespace(self):
        skill_path = self.plugin_root / "skills" / "i-have-adhd" / "SKILL.md"
        skill_path.write_text("---   \nname: fixture\n--- \t\nFixture body.\n")
        (self.config_dir / ".i-have-adhd-always").touch()
        outputs = {}

        for name, command in self.runtimes():
            with self.subTest(runtime=name):
                result = self.run_hook(command)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                self.assertNotIn("name: fixture", normalized)
                self.assertIn("\n\nFixture body.\n", normalized)
                outputs[name] = normalized

        self.assertEqual(1, len(set(outputs.values())))

    def test_runtimes_strip_an_empty_frontmatter_block(self):
        # A block with no keys in it is still frontmatter: "---" on the first
        # two lines. A pattern that demands a content line before the closing
        # delimiter leaves both fences in the injected ruleset.
        skill_path = self.plugin_root / "skills" / "i-have-adhd" / "SKILL.md"
        skill_path.write_text("---\n---\nFixture body.\n")
        (self.config_dir / ".i-have-adhd-always").touch()
        outputs = {}

        for name, command in self.runtimes():
            with self.subTest(runtime=name):
                result = self.run_hook(command)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                banner, separator, body = normalized.rstrip("\n").partition("\n\n")
                self.assertTrue(separator, normalized)
                self.assertNotIn("---", banner)
                self.assertEqual("Fixture body.", body)
                outputs[name] = normalized

        self.assertEqual(1, len(set(outputs.values())))

    def test_runtimes_keep_content_when_frontmatter_is_unclosed(self):
        # An opening --- with no closing delimiter is not frontmatter. Keeping
        # the whole file beats injecting a banner that promises "the ruleset
        # below" followed by nothing.
        skill_path = self.plugin_root / "skills" / "i-have-adhd" / "SKILL.md"
        skill_path.write_text("---\nname: fixture\nFixture body, fence never closed.\n")
        (self.config_dir / ".i-have-adhd-always").touch()
        outputs = {}

        for name, command in self.runtimes():
            with self.subTest(runtime=name):
                result = self.run_hook(command)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                self.assertIn("Fixture body, fence never closed.", normalized)
                outputs[name] = normalized

        self.assertEqual(1, len(set(outputs.values())))

    def test_codex_command_runs_the_hook_instead_of_parsing_session_json(self):
        (self.config_dir / ".i-have-adhd-always").touch()

        result = self.run_codex_hook()

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertIn("ADHD MODE ACTIVE (always-on)", result.stdout)

    def test_codex_command_is_silent_without_opt_in_flag(self):
        result = self.run_codex_hook()

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertEqual("", result.stdout)

    def test_codex_command_swallows_missing_plugin_errors(self):
        result = self.run_codex_hook(self.plugin_root / "missing plugin")

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertEqual("", result.stdout)

    def test_command_falls_back_to_substituted_plugin_root_when_env_is_unset(self):
        (self.config_dir / ".i-have-adhd-always").touch()

        result = self.run_codex_hook(set_env=False, substitute_command=True)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertIn("ADHD MODE ACTIVE (always-on)", result.stdout)

    def test_command_is_silent_when_plugin_root_is_unset_and_unsubstituted(self):
        (self.config_dir / ".i-have-adhd-always").touch()

        result = self.run_codex_hook(set_env=False, substitute_command=False)

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertEqual("", result.stdout)

    def test_hook_uses_a_shared_claude_and_codex_launcher(self):
        config = json.loads((ROOT / "hooks" / "hooks.json").read_text())
        hook = config["hooks"]["SessionStart"][0]["hooks"][0]

        self.assertNotIn("args", hook)
        command = hook["command"]
        self.assertRegex(command, r'^node(?: --input-type=module)? -e "')
        self.assertIn("process.env.CLAUDE_PLUGIN_ROOT", command)
        self.assertIn("process.env.PLUGIN_ROOT", command)
        self.assertIn("process.argv[1]", command)
        self.assertIn("await import", command)
        self.assertIn(".catch", command)
        self.assertTrue(command.endswith('"${CLAUDE_PLUGIN_ROOT}"'))

    def _install_cached_plugin(self, config_dir):
        cached_root = config_dir / "plugins" / "cache" / "i-have-adhd" / "i-have-adhd" / "0.5.0"
        shutil.copytree(ROOT / "hooks", cached_root / "hooks")
        shutil.copytree(ROOT / "skills", cached_root / "skills")
        return cached_root

    def _runtimes_for(self, plugin_root):
        runtimes = []
        if node := shutil.which("node"):
            runtimes.append(("node", [node, plugin_root / "hooks" / "always-on.mjs"]))
        if sh := shutil.which("sh"):
            runtimes.append(("sh", [sh, plugin_root / "hooks" / "always-on.sh"]))
        if powershell := shutil.which("pwsh") or shutil.which("powershell"):
            runtimes.append(
                (
                    "powershell",
                    [
                        powershell,
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        plugin_root / "hooks" / "always-on.ps1",
                    ],
                )
            )
        return runtimes

    def test_runtimes_resolve_config_dir_from_plugin_cache_when_env_scrubbed(self):
        custom_config = Path(self.temp_dir.name) / "custom claude"
        cached_root = self._install_cached_plugin(custom_config)
        flag_path = custom_config / ".i-have-adhd-always"
        flag_path.touch()
        fake_home = Path(self.temp_dir.name) / "empty home"
        fake_home.mkdir()

        env = os.environ.copy()
        env.pop("CLAUDE_CONFIG_DIR", None)
        env.pop("PLUGIN_ROOT", None)
        env.pop("CLAUDE_PLUGIN_ROOT", None)
        env.pop("I_HAVE_ADHD_CLIENT", None)
        env["HOME"] = str(fake_home)
        env["USERPROFILE"] = str(fake_home)

        outputs = {}
        for name, command in self._runtimes_for(cached_root):
            with self.subTest(runtime=name):
                result = subprocess.run(
                    [str(part) for part in command],
                    check=False,
                    capture_output=True,
                    text=True,
                    env=env,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                self.assertIn("ADHD MODE ACTIVE (always-on)", normalized)
                self.assertIn("custom claude/.i-have-adhd-always", normalized)
                outputs[name] = normalized

        self.assertTrue(outputs)

    def test_runtimes_fall_back_to_home_claude_when_cache_parent_has_no_flag(self):
        codex_home = Path(self.temp_dir.name) / "codex home"
        cached_root = self._install_cached_plugin(codex_home)
        fake_home = Path(self.temp_dir.name) / "fake home"
        (fake_home / ".claude").mkdir(parents=True)
        (fake_home / ".claude" / ".i-have-adhd-always").touch()

        env = os.environ.copy()
        env.pop("CLAUDE_CONFIG_DIR", None)
        env.pop("PLUGIN_ROOT", None)
        env.pop("CLAUDE_PLUGIN_ROOT", None)
        env.pop("I_HAVE_ADHD_CLIENT", None)
        env["HOME"] = str(fake_home)
        env["USERPROFILE"] = str(fake_home)

        for name, command in self._runtimes_for(cached_root):
            if name == "powershell":
                # PowerShell resolves UserProfile via the OS profile API rather than $env:USERPROFILE.
                continue
            with self.subTest(runtime=name):
                result = subprocess.run(
                    [str(part) for part in command],
                    check=False,
                    capture_output=True,
                    text=True,
                    env=env,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                self.assertIn("ADHD MODE ACTIVE (always-on)", normalized)
                self.assertIn(".claude/.i-have-adhd-always", normalized)

    def test_codex_plugin_root_does_not_read_flag_from_codex_cache_parent(self):
        codex_home = Path(self.temp_dir.name) / "codex home"
        cached_root = self._install_cached_plugin(codex_home)
        (codex_home / ".i-have-adhd-always").touch()
        fake_home = Path(self.temp_dir.name) / "empty home"
        fake_home.mkdir()

        env = os.environ.copy()
        env.pop("CLAUDE_CONFIG_DIR", None)
        env.pop("CLAUDE_PLUGIN_ROOT", None)
        env.pop("I_HAVE_ADHD_CLIENT", None)
        env["PLUGIN_ROOT"] = str(cached_root)
        env["HOME"] = str(fake_home)
        env["USERPROFILE"] = str(fake_home)

        for name, command in self._runtimes_for(cached_root):
            if name == "powershell":
                continue
            with self.subTest(runtime=name):
                result = subprocess.run(
                    [str(part) for part in command],
                    check=False,
                    capture_output=True,
                    text=True,
                    env=env,
                )
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertEqual("", result.stderr)
                self.assertEqual("", result.stdout)

    def test_copilot_ignores_claude_cache_parent_flag(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node is not available")
        custom_config = Path(self.temp_dir.name) / "custom claude"
        cached_root = self._install_cached_plugin(custom_config)
        (custom_config / ".i-have-adhd-always").touch()
        copilot_home = Path(self.temp_dir.name) / "copilot home"
        copilot_home.mkdir()

        env = os.environ.copy()
        env.pop("CLAUDE_CONFIG_DIR", None)
        env.pop("PLUGIN_ROOT", None)
        env.pop("CLAUDE_PLUGIN_ROOT", None)
        env["I_HAVE_ADHD_CLIENT"] = "copilot"
        env["COPILOT_HOME"] = str(copilot_home)

        result = subprocess.run(
            [node, str(cached_root / "hooks" / "always-on.mjs")],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stderr)
        self.assertEqual("", result.stdout)

    def test_runtimes_emit_the_body_as_utf8(self):
        # The ruleset is injected verbatim into every response, so a runtime
        # that re-encodes it corrupts the rules themselves. Windows PowerShell
        # writes [Console]::Out through the console code page -- IBM437 on a
        # default en-US install -- which has no mapping for these characters.
        body = "Regla: di la conclusion primero. \u4e2d\u6587\u89c4\u5219\u3002 Caf\u00e9 \u2014 r\u00e8gle."
        skill_path = self.plugin_root / "skills" / "i-have-adhd" / "SKILL.md"
        skill_path.write_text(f"---\nname: fixture\n---\n{body}\n", encoding="utf-8")
        (self.config_dir / ".i-have-adhd-always").touch()
        outputs = {}

        for name, command in self.runtimes():
            with self.subTest(runtime=name):
                result = self.run_hook(command)
                self.assertEqual(0, result.returncode)
                self.assertEqual("", result.stderr)
                normalized = self.normalize(result.stdout)
                self.assertIn(body, normalized)
                outputs[name] = normalized

        self.assertEqual(1, len(set(outputs.values())))


if __name__ == "__main__":
    unittest.main()
