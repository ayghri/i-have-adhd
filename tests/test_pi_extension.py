import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "tests" / "pi_extension_driver.mjs"
RULES = "i-have-adhd-rules"
DISABLED = "i-have-adhd-disabled"

# Stands in for the Pi package the extension imports at runtime. Only
# getAgentDir() is used as a value; everything else is a type.
STUB_PACKAGE = {
    "package.json": json.dumps(
        {"name": "@earendil-works/pi-coding-agent", "type": "module", "main": "index.js"}
    ),
    "index.js": "export const getAgentDir = () => process.env.PI_TEST_AGENT_DIR;\n",
}


def node_runs_typescript():
    """Node 22.18+ and 23.6+ strip TypeScript types without a flag."""
    if not shutil.which("node"):
        return False
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "probe.ts"
        probe.write_text("export const ok: boolean = true;\n")
        result = subprocess.run(
            ["node", "--input-type=module", "-e", "await import(process.argv[1])", probe.as_uri()],
            check=False,
            capture_output=True,
            text=True,
        )
        return result.returncode == 0


@unittest.skipUnless(node_runs_typescript(), "node with built-in TypeScript support is required")
class PiExtensionTest(unittest.TestCase):
    """Unit tests for extensions/i-have-adhd.ts, the Pi and OMP extension.

    scripts/check_pi_extension.py smoke-tests the package inside a real Pi
    install; these tests run the extension against a stub Pi API instead, so
    they need only Node and cover the rules text the model actually receives."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.plugin_root = Path(self.temp_dir.name).resolve() / "plugin"
        shutil.copytree(ROOT / "extensions", self.plugin_root / "extensions")
        shutil.copytree(ROOT / "skills", self.plugin_root / "skills")
        stub = self.plugin_root / "node_modules" / "@earendil-works" / "pi-coding-agent"
        stub.mkdir(parents=True)
        for name, text in STUB_PACKAGE.items():
            (stub / name).write_text(text)
        # getAgentDir(): holds the always-on flag file and i-have-adhd.json.
        self.agent_dir = Path(self.temp_dir.name) / "agent"
        self.agent_dir.mkdir()

    def run_extension(self, *steps):
        env = os.environ.copy()
        env["PI_TEST_AGENT_DIR"] = str(self.agent_dir)
        result = subprocess.run(
            [
                "node",
                "--disable-warning=MODULE_TYPELESS_PACKAGE_JSON",
                str(DRIVER),
                str(self.plugin_root / "extensions" / "i-have-adhd.ts"),
                *steps,
            ],
            check=False,
            capture_output=True,
            encoding="utf-8",
            env=env,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def opt_in(self):
        (self.agent_dir / ".i-have-adhd-always").touch()

    def write_skill(self, text):
        (self.plugin_root / "skills" / "i-have-adhd" / "SKILL.md").write_text(text)

    def injected_rules(self, output):
        rules = [m["content"] for m in output["sent"] if m["customType"] == RULES]
        self.assertEqual(1, len(rules), output)
        return rules[0]

    # --- always-on at session start ---

    def test_silent_without_opt_in(self):
        self.assertEqual([], self.run_extension("start")["sent"])

    def test_flag_file_injects_the_ruleset(self):
        self.opt_in()
        rules = self.injected_rules(self.run_extension("start"))
        self.assertTrue(rules.startswith("ADHD MODE ACTIVE."), rules)
        self.assertIn("Working memory is small", rules)
        self.assertNotIn("name: i-have-adhd", rules)

    def test_config_always_on_injects_the_ruleset(self):
        (self.agent_dir / "i-have-adhd.json").write_text('{"alwaysOn": true}')
        self.injected_rules(self.run_extension("start"))

    def test_ruleset_is_injected_once(self):
        # A second session_start in the same session (e.g. /tree) must see
        # the rules already in context and not add a second copy.
        self.opt_in()
        self.injected_rules(self.run_extension("start", "start"))

    # --- frontmatter stripping, matching the hooks and the OpenCode plugin ---

    def test_strips_frontmatter_with_trailing_whitespace(self):
        self.write_skill("---   \nname: fixture\n--- \t\nFixture body.\n")
        self.opt_in()
        rules = self.injected_rules(self.run_extension("start"))
        self.assertNotIn("name: fixture", rules)
        self.assertTrue(rules.endswith("\n\nFixture body."), rules)

    def test_keeps_content_when_frontmatter_is_unclosed(self):
        self.write_skill("---\nname: fixture\nFixture body, fence never closed.\n")
        self.opt_in()
        rules = self.injected_rules(self.run_extension("start"))
        self.assertIn("Fixture body, fence never closed.", rules)

    # --- toggling ---

    def test_command_turns_the_mode_on_and_off(self):
        output = self.run_extension("cmd:on", "cmd:off")
        self.assertEqual([RULES, DISABLED], [m["customType"] for m in output["sent"]])

    def test_stop_phrase_turns_the_mode_off(self):
        output = self.run_extension("cmd:on", "input:stop adhd mode")
        self.assertEqual([RULES, DISABLED], [m["customType"] for m in output["sent"]])
        # Without a UI, the extension asks the model to confirm in one line.
        self.assertEqual("transform", output["results"][-1]["action"])

    def test_stop_phrase_is_ignored_when_the_mode_is_off(self):
        output = self.run_extension("input:stop adhd mode")
        self.assertEqual([], output["sent"])
        self.assertEqual({"action": "continue"}, output["results"][-1])


if __name__ == "__main__":
    unittest.main()
