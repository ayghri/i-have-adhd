"""Checks installation paths in INSTALL.md and translations."""

import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class ClaudeCodeUpdateTest(unittest.TestCase):
    def test_marketplace_refresh_is_paired_with_plugin_update(self):
        # `claude plugin marketplace update` refreshes only the marketplace
        # listing; the installed copy stays at its old version until
        # `claude plugin update` runs, so the docs must never offer the first alone.
        refresh = "claude plugin marketplace update i-have-adhd"
        update = "claude plugin update i-have-adhd@i-have-adhd"
        translations = sorted((ROOT / ".github/install").glob("INSTALL.*.md"))
        self.assertTrue(translations, "No translated installation guides found")
        for path in [ROOT / "INSTALL.md", *translations]:
            with self.subTest(file=path.name):
                text = path.read_text(encoding="utf8")
                self.assertIn(update, text)
                for block in re.split(r"\n[^\S\n]*\n", text):
                    if refresh in block:
                        self.assertIn(update, block)


class ZedInstallPathTest(unittest.TestCase):
    def test_zed_install_paths(self):
        translations = sorted((ROOT / ".github/install").glob("INSTALL.*.md"))
        self.assertTrue(translations, "No translated installation guides found")
        for path in [ROOT / "INSTALL.md", *translations]:
            with self.subTest(file=path.name):
                text = path.read_text(encoding="utf8")
                marker = "<summary><strong>Zed</strong></summary>"
                self.assertIn(marker, text)
                section = text.split(marker, 1)[1]
                self.assertIn("</details>", section)
                section = section.split("</details>", 1)[0]

                self.assertNotIn("~/.config/zed/skills", section)
                self.assertIn(
                    "mkdir -p ~/.agents/skills\n"
                    "cp -R i-have-adhd/skills/i-have-adhd ~/.agents/skills/",
                    section,
                )
                self.assertIn("~/.agents/skills/i-have-adhd", section)


class MuseInstallPathTest(unittest.TestCase):
    def test_muse_install_does_not_rebind_a_different_source(self):
        text = (ROOT / "INSTALL.md").read_text(encoding="utf8")
        marker = "<summary><strong>Muse Code (<code>muse</code>)</strong></summary>"
        section = text.split(marker, 1)[1].split("</details>", 1)[0]
        all_installs = re.findall(r"^muse plugins install .*", section, re.MULTILINE)
        self.assertTrue(all("--scope" not in command for command in all_installs))
        self.assertIn("muse plugins install i-have-adhd@i-have-adhd", all_installs)
        installs = [command for command in all_installs if '"$HOME/.local/share/i-have-adhd"' in command]
        self.assertEqual(3, len(installs))
        self.assertIn(
            'git clone https://github.com/ayghri/i-have-adhd.git '
            '"$HOME/.local/share/i-have-adhd" &&\n' + installs[0],
            section,
        )
        self.assertIn(
            'git -C "$HOME/.local/share/i-have-adhd" pull --ff-only &&\n' + installs[2],
            section,
        )
        self.assertIn("muse plugins approve '<stable-id>'", section)
        self.assertIn("including its `plugin:` prefix", section)


class GrokInstallPathTest(unittest.TestCase):
    def test_grok_install_commands(self):
        text = (ROOT / "INSTALL.md").read_text(encoding="utf8")
        marker = "<summary><strong>Grok (<code>grok</code>)</strong></summary>"
        self.assertIn(marker, text)
        section = text.split(marker, 1)[1]
        self.assertIn("</details>", section)
        section = section.split("</details>", 1)[0]

        self.assertIn("grok plugin install ayghri/i-have-adhd --trust", section)
        self.assertIn("grok plugin enable i-have-adhd", section)
        self.assertIn("grok plugin update i-have-adhd", section)
        self.assertIn("grok plugin uninstall i-have-adhd --confirm", section)
        self.assertIn("/i-have-adhd", section)
        self.assertIn("~/.grok/AGENTS.md", section)
        self.assertIn("~/.grok/rules/i-have-adhd.md", section)
        self.assertNotIn("~/.claude/.i-have-adhd-always", section)


class AlwaysOnSnippetTest(unittest.TestCase):
    # The pasted always-on snippets and the Gemini command are condensed copies
    # of SKILL.md. They must keep its off-switch, and the English snippet must
    # keep rule 9 presentation-only (#96) rather than a bare "cap at 5".
    def rule_blocks(self, path):
        text = path.read_text(encoding="utf8")
        blocks = re.findall(r"```markdown\n(.*?)```", text, re.S)
        return [block for block in blocks if re.search(r"^10\. ", block, re.M)]

    def test_snippets_keep_off_switch(self):
        translations = sorted((ROOT / ".github/install").glob("INSTALL.*.md"))
        self.assertTrue(translations, "No translated installation guides found")
        for path in [ROOT / "INSTALL.md", *translations]:
            with self.subTest(file=path.name):
                blocks = self.rule_blocks(path)
                self.assertTrue(blocks, "No always-on rule snippets found")
                for block in blocks:
                    self.assertIn("stop adhd mode", block)
                    self.assertIn("normal mode", block)

    def test_english_snippet_rule_9_is_presentation_only(self):
        for block in self.rule_blocks(ROOT / "INSTALL.md"):
            self.assertIn("presentation only", block)
            self.assertNotIn("9. Cap lists to 5 items.\n", block)

    def test_gemini_command_keeps_off_switch(self):
        text = (ROOT / "skills/i-have-adhd/agents/gemini.toml").read_text(encoding="utf8")
        self.assertIn("stop adhd mode", text)
        self.assertIn("normal mode", text)

    def test_gemini_rules_keep_canonical_conditions(self):
        skill = (ROOT / "skills/i-have-adhd/SKILL.md").read_text(encoding="utf8")
        command = (ROOT / "skills/i-have-adhd/agents/gemini.toml").read_text(
            encoding="utf8"
        )
        for number in (3, 9):
            with self.subTest(rule=number):
                section = re.search(
                    rf"^### {number}\. [^\n]+\n\n(.*?)(?=\n### |\Z)",
                    skill,
                    re.M | re.S,
                )
                self.assertIsNotNone(section)
                body = section.group(1).split("\n\nBad:", 1)[0]
                rule = re.search(rf"^{number}\. (.+)$", command, re.M)
                self.assertIsNotNone(rule)
                self.assertEqual(rule.group(1), " ".join(body.split()))


class CopilotInstallPathTest(unittest.TestCase):
    def test_copilot_personal_skill_paths(self):
        translations = sorted((ROOT / ".github/install").glob("INSTALL.*.md"))
        self.assertTrue(translations, "No translated installation guides found")
        command = "npx skills add ayghri/i-have-adhd -a github-copilot -g"

        for path in [ROOT / "INSTALL.md", *translations]:
            with self.subTest(file=path.name):
                text = path.read_text(encoding="utf8")
                self.assertIn(command, text)
                command_index = text.index(command)
                section_start = text.rfind("<details>", 0, command_index)
                section_end = text.index("</details>", command_index)
                self.assertNotEqual(-1, section_start)
                section = text[section_start:section_end]

                self.assertIn("~/.copilot/skills/", section)
                self.assertIn("~/.agents/skills/", section)
                self.assertNotIn("~/.claude/skills/", section)


if __name__ == "__main__":
    unittest.main()
