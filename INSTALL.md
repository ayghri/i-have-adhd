# How to install

<details>
<summary><strong>Antigravity (<code>agy</code>)</strong></summary>

### Install

```bash
agy plugin install https://github.com/ayghri/i-have-adhd
```

### Verify

```bash
agy plugin list
```

### Update

```bash
agy plugin uninstall i-have-adhd
agy plugin install https://github.com/ayghri/i-have-adhd
```

### Uninstall

```bash
agy plugin uninstall i-have-adhd
```

Or keep it installed and turn it off: `agy plugin disable i-have-adhd`.

### Always-on (optional)

Add to `~/.gemini/GEMINI.md`:

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>

<details>
<summary><strong>AstronClaw (custom skill)</strong></summary>

AstronClaw supports importing a Markdown file as a custom skill. This route uses
the existing `SKILL.md`; see its [official skills guide](https://github.com/iflytek/astronclaw-tutorial/blob/main/docs/guide/astronclaw/skills.md)
for the upload and management controls.

This procedure follows AstronClaw's documentation but has not been tested with
this skill. Check the exported instructions before enabling it.

### Install

1. Download the [canonical SKILL.md](https://raw.githubusercontent.com/ayghri/i-have-adhd/main/skills/i-have-adhd/SKILL.md) and save it as `SKILL.md`. Review its contents before uploading.
2. In AstronClaw, open **我的技能 (My skills)**, choose **新建 (New)**, and upload that `.md` file.
3. Check that the imported skill is named `i-have-adhd`. Use **启用/禁用 (Enable/Disable)** to control its availability.

Only the skill Markdown is needed. Uploading sends that file to AstronClaw;
the repository's plugin manifests and hooks are not part of this setup.

### Verify and activate

Confirm `i-have-adhd` appears in **My skills**. Use **下载 (Download)** to review
the imported instructions against the original skill, then enable it and try:

```text
Use the i-have-adhd skill for this conversation. Explain how to create an empty Git repository in a new folder.
```

Check that the reply leads with the action and numbers the steps. This is a
manual check of the imported skill; a successful upload alone does not verify
that its response rules are being applied.

### Activation note

AstronClaw supports both explicit requests and automatic skill invocation.
Its guide does not specify whether it honors `disable-model-invocation: true`,
so use **Disable** when you do not want the skill available. There is no need
to rely on a `/i-have-adhd` slash command.

The skill instructs the assistant to keep the style for the conversation until
you say `stop adhd mode` or `normal mode`. That instruction does not change the
platform toggle; disable the skill and start a new conversation for a fresh
session without it.

### Update

Download the latest canonical `SKILL.md`. If you customized the imported copy,
use **下载 (Download)** to keep a backup first. For a clean replacement, delete
the old `i-have-adhd` entry, repeat the import, and run the verification prompt
in a new conversation.

### Uninstall

In **My skills**, select `i-have-adhd` and choose **删除 (Delete)**, then start a
new conversation. To keep the imported copy for later, choose **Disable** instead.

</details>

<details>
<summary><strong>Claude Code</strong></summary>

### Install

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Type `/i-have-adhd`.

### Verify

```bash
claude plugin list
```

### Update

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

The first command refreshes the marketplace listing. The second updates the installed plugin. Restart Claude Code to load it.

`claude plugin update` skips a plugin whose `version` has not changed. If you maintain a fork, bump `version` in `.claude-plugin/plugin.json` after you edit the rules.

### Uninstall

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

Or keep it installed and turn it off: `claude plugin disable i-have-adhd`.

### Always-on (optional)

A `SessionStart` hook loads the full ruleset at the start of every session, no `/i-have-adhd` needed:

```bash
touch ~/.claude/.i-have-adhd-always
```

If you use a custom Claude configuration directory, create the flag there instead:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

Back to on-demand:

```bash
rm ~/.claude/.i-have-adhd-always
```

The hook only fires when the flag file exists, so installing the plugin changes nothing by itself. "stop adhd mode" still turns it off for the current session.

</details>


<details>
<summary><strong>Claude (web app)</strong></summary>

Claude's web app supports custom skills. This uploads the canonical `SKILL.md`
as a Claude skill; it does not install the Claude Code plugin or its
always-on hook.

### Prerequisites

In Claude, open **Settings → Capabilities** and enable **Code execution and
file creation**. On Team or Enterprise plans, an owner may need to enable
Skills and code execution for the organization. If **Create skill** is missing,
ask the organization owner whether custom skill uploads are allowed.

### Install

1. Download the [canonical `SKILL.md`](https://raw.githubusercontent.com/ayghri/i-have-adhd/main/skills/i-have-adhd/SKILL.md).
2. Put it in a folder named `i-have-adhd`, then compress that folder to a ZIP.
   The ZIP must contain `i-have-adhd/SKILL.md` at its top level.
3. In Claude, open **Customize → Skills**, select **+ → Create skill → Upload a
   skill**, and choose the ZIP file.
4. Turn on `i-have-adhd` in your Skills list.

### Verify

Start a chat and ask Claude to use the `i-have-adhd` skill for the conversation.
For example, ask it to explain how to create an empty Git repository in a new
folder. Check that the response leads with an action and numbers the steps.

Claude can use enabled skills when relevant; explicitly naming the skill is a
useful check. This web setup does not use the `/i-have-adhd` Claude Code command
or the Claude Code `SessionStart` hook.

### Update or remove

To update, delete the old custom skill from **Customize → Skills** and upload a
ZIP containing the latest canonical `SKILL.md`. To stop using it without
deleting it, switch it off in your Skills list. To delete it, open its **…**
menu and choose **Delete**.

</details>

<details>
<summary><strong>Codex</strong></summary>

### Install

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

Invoke the skill explicitly by typing `$i-have-adhd`. Codex will not activate
it automatically.

### Verify

```bash
codex plugin list
```

### Update

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### Uninstall

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### Always-on (optional)

Add to `~/.codex/AGENTS.md`:

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>


<details>
<summary><strong>Muse Code (<code>muse</code>)</strong></summary>

Muse Code imports the existing Claude-compatible plugin. Check `muse plugins list` and inspect any existing `i-have-adhd` installation before changing it.

### Install from the marketplace

For a new installation, you can let Muse manage the marketplace checkout. First run `muse plugins marketplace list` and `muse plugins list`. If the marketplace name or plugin is already present, stop and inspect its source before proceeding. Do not use these commands if either belongs to a different source. If the intended marketplace is already registered, skip the `marketplace add` command. If the plugin is already installed, inspect its enabled state and source before deciding whether to reinstall it. Stop other Muse plugin operations while making changes.

```bash
muse plugins marketplace add i-have-adhd ayghri/i-have-adhd &&
muse plugins install i-have-adhd@i-have-adhd
```

Muse clones the marketplace internally; you do not need a separate checkout. In Muse 1.4.14, a same-version marketplace reinstall retained the disabled state in a sequential guest test. This does not establish concurrent safety. See the update limitation below before choosing this route.

### Install from a local checkout

Use a local checkout if you need to update from the same source path. Keep the checkout at that path for updates. Do not switch the source of an existing installation without inspecting it first.

If the checkout path already exists, stop and inspect its remote and local changes before using it. Inspect any existing Muse installation and confirm its source before installing.

```bash
mkdir -p "$HOME/.local/share" &&
git clone https://github.com/ayghri/i-have-adhd.git "$HOME/.local/share/i-have-adhd" &&
muse plugins install "$HOME/.local/share/i-have-adhd"
```

If the checkout already exists, verify its remote and local changes and confirm that it is the intended source. Then install it without cloning:

```bash
muse plugins install "$HOME/.local/share/i-have-adhd"
```

### Inspect the installation

After either installation, inspect the plugin and list its skills:

```bash
muse plugins inspect i-have-adhd
muse skills list --json
```

In Muse Code 1.4.14, the default-scope install refused to replace a same-ID plugin from a different source in a sequential guest test. Do not add `--scope user`: it can rebind that ID to the new source. In a fresh installation, the JSON listing identified the skill as `plugin:i-have-adhd:i-have-adhd` with `user-invocable-only` activation. This is a skill identifier, not a verified slash command. [Muse’s skills documentation](https://meta-models.github.io/muse-code-sdk/next/guides/extend/skills/) describes opening `/skills` and pressing Enter on a selected skill; this interaction has not yet been verified for this plugin.

### Always-on (optional)

The session hook needs Node.js on `PATH` and Muse approval. It reads the same `~/.claude/.i-have-adhd-always` flag used by Claude Code and Codex when their hooks use the default Claude configuration directory. Other compatible agents may use it too. Creating or removing this flag can enable or disable always-on mode in those agents as well. If the flag already exists, leave it in place unless you also want to change the other agents' behavior.

Inspect the hook with `muse plugins inspect i-have-adhd`. After reviewing the hook, copy its displayed stable ID and use it as the selector:

```bash
muse plugins approve '<stable-id>'
```

Replace `<stable-id>` with the full ID shown by `inspect`, including its `plugin:` prefix. If the shared flag does not exist and you want its effect in the other agents too, create it:

```bash
mkdir -p "$HOME/.claude" &&
touch "$HOME/.claude/.i-have-adhd-always"
```

In Muse Code 1.4.14, the hook did not receive a custom `CLAUDE_CONFIG_DIR`; use the default flag path above. Start a new session to load the rules. Remove the shared flag only if you also want to turn off flag-enabled always-on mode in its other consumers.

### Update

For a Git marketplace installation, refreshing the marketplace does not necessarily update the installed plugin. In a Muse 1.4.14 guest test with a synthetic marketplace, `muse plugins update` reported success after a refresh but kept the old version. A subsequent marketplace reinstall was refused as a different source. Muse documents a remove-and-reinstall route that forgets approvals; that route has not been verified to preserve disabled state or recover from failure. Keep the existing installation until you have reviewed those consequences.

For a local-checkout installation, inspect the installed plugin's source and the checkout's remote and local changes first. Stop other Muse plugin operations, then update the checkout you intend to use and reinstall from that same path.

```bash
git -C "$HOME/.local/share/i-have-adhd" pull --ff-only &&
muse plugins install "$HOME/.local/share/i-have-adhd"
```

Inspect the plugin again after an update. A package change can require you to review and approve its runtime capabilities again.

### Uninstall

Inspect `i-have-adhd` and confirm its source before removing it.

```bash
muse plugins remove i-have-adhd
```

Removing the plugin does not remove the source checkout or the optional flag. Remove those separately if you no longer need them.

</details>

<details>
<summary><strong>Grok (<code>grok</code>)</strong></summary>

Grok loads the repository's existing plugin and skill files; no separate Grok manifest is required. Install directly from GitHub, enable the plugin, then invoke the skill. Two Grok-only steps: `--trust` (hooks and skills stay inactive without it) and `grok plugin enable` (plugins stay off until enabled).

### Install

```bash
grok plugin install ayghri/i-have-adhd --trust
grok plugin enable i-have-adhd
```

Start a new Grok session and type `/i-have-adhd`. Grok honors `disable-model-invocation: true`, so nothing applies until you invoke the skill or turn on always-on.

### Verify

```bash
grok plugin list
grok plugin details i-have-adhd
```

Confirm `i-have-adhd` is listed, enabled, and shows a skill plus hooks.

### Update

```bash
grok plugin update i-have-adhd
```

### Uninstall

```bash
grok plugin uninstall i-have-adhd --confirm
```

Or keep it installed and turn it off: `grok plugin disable i-have-adhd`.

### Always-on (optional)

Add the block to `~/.grok/AGENTS.md`, or drop it in `~/.grok/rules/i-have-adhd.md` (Grok loads both at session start):

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

Gemini CLI has no plugin marketplace, so there are two native routes: a **custom command** (opt-in, off until you invoke it) or an **extension** (always-on once installed). The command route matches this skill's default posture; pick it unless you want the rules on every session.

### Install (command, opt-in)

```bash
mkdir -p ~/.gemini/commands
curl -fsSL https://raw.githubusercontent.com/ayghri/i-have-adhd/main/skills/i-have-adhd/agents/gemini.toml \
  -o ~/.gemini/commands/i-have-adhd.toml
```

Start a new session, type `/i-have-adhd`. It stays on for that session.

### Install (extension, always-on)

```bash
gemini extensions install https://github.com/ayghri/i-have-adhd
```

The extension loads `GEMINI.md`, which imports the full skill, so the rules apply from message one. `git` must be installed.

### Verify

```bash
gemini extensions list          # extension route
ls ~/.gemini/commands           # command route: i-have-adhd.toml present
```

Or type `/` in a session and confirm `i-have-adhd` is listed.

### Update

```bash
gemini extensions update i-have-adhd    # extension route
# command route: re-run the curl above
```

### Uninstall

```bash
gemini extensions uninstall i-have-adhd    # extension route
rm ~/.gemini/commands/i-have-adhd.toml     # command route
```

</details>

<details>
<summary><strong>GitHub Copilot (VS Code and Copilot CLI)</strong></summary>

This repository is packaged as an [Agent Plugins](https://github.com/agentplugins/agent-plugins-spec) 1.0 plugin: the skill from `skills/`, a `/i-have-adhd` chat command, and an optional always-on hook. VS Code and Copilot CLI both install it from the Git repository.

### Install

In VS Code, open a Copilot chat session and run:

```text
/plugin install https://github.com/ayghri/i-have-adhd
```

Or from the terminal with Copilot CLI:

```bash
copilot plugin install ayghri/i-have-adhd
```

The marketplace route also works, because this repository doubles as its own marketplace (`.claude-plugin/marketplace.json`), and unlike direct Git installs it allows enable/disable in VS Code:

```text
/plugin marketplace add https://github.com/ayghri/i-have-adhd
/plugin install i-have-adhd@i-have-adhd
```

### Verify

- VS Code: type `/` in a Copilot chat and confirm `i-have-adhd` is offered; `@agentPlugins` in the Extensions view lists the installed plugin.
- Copilot CLI: run `copilot plugin list`.

### Update

```bash
copilot plugin update i-have-adhd
```

VS Code re-checks plugin sources automatically every 24 hours, or on **Extensions: Check for Extension Updates**. Both routes pick up the `version` field in `plugin.json`.

### Uninstall

```text
/plugin uninstall i-have-adhd
```

Or `copilot plugin uninstall i-have-adhd` from the terminal.

### Activation note

Copilot respects `disable-model-invocation`: nothing applies until you run `/i-have-adhd`, same as Claude Code (tested in [#60](https://github.com/ayghri/i-have-adhd/pull/60)).

### Always-on (plugin, optional)

The plugin's sessionStart hook injects the full ruleset at every session start, no `/i-have-adhd` needed. It stays off until you create the flag:

```bash
mkdir -p ~/.copilot
touch ~/.copilot/.i-have-adhd-always
```

If `COPILOT_HOME` is set, create the flag there instead:

```bash
mkdir -p "$COPILOT_HOME"
touch "$COPILOT_HOME/.i-have-adhd-always"
```

Turn it back off:

```bash
rm ~/.copilot/.i-have-adhd-always
```

`"stop adhd mode"` still turns it off for the current session.

### Skill-only install

Copilot also reads Agent Skills natively: the same `SKILL.md`, no conversion. It scans `.github/skills/`, `.claude/skills/`, and `.agents/skills/` in the project, and `~/.copilot/skills/` and `~/.agents/skills/` globally.

```bash
npx skills add ayghri/i-have-adhd -a github-copilot        # this project
npx skills add ayghri/i-have-adhd -a github-copilot -g     # all projects
```

Without the CLI, copy the skill folder into any directory Copilot scans:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.copilot/skills
cp -R i-have-adhd/skills/i-have-adhd ~/.copilot/skills/
```

Update or remove it with `npx skills update i-have-adhd` and `npx skills remove i-have-adhd`, or by deleting the `i-have-adhd` folder from the skills directory it landed in.

### Always-on without the plugin

Add the block below to `.github/copilot-instructions.md` in the project (Copilot reads it into every chat):

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>


<details>
<summary><strong>Hermes</strong></summary>

### Install

```bash
hermes skills install ayghri/i-have-adhd/skills/i-have-adhd
```

The skill installs into `~/.hermes/skills/`.

To activate it explicitly, ask Hermes to use the `i-have-adhd` skill, for example:

> Use the i-have-adhd skill for this session.

Hermes may also load the skill automatically when the conversation matches its description.

Prefer to browse first? Add this repo as a skill source (a "tap"), then search and install:

```bash
hermes skills tap add ayghri/i-have-adhd
hermes skills search adhd
hermes skills install ayghri/i-have-adhd/skills/i-have-adhd
```

### Verify

```bash
hermes skills list
```

### Update

```bash
hermes skills update i-have-adhd
```

### Uninstall

```bash
hermes skills uninstall i-have-adhd
```

Or remove the tap too: `hermes skills tap remove ayghri/i-have-adhd`.

### Always-on (optional)

Add to the `AGENTS.md` in your working directory (Hermes loads it per workdir), or to your persona `SOUL.md` for every session:

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>

<details>
<summary><strong>Kimi Code CLI</strong></summary>

### Install

Start a Kimi Code session, then:

1. Run `/plugins`.
2. Press `Tab` to select the **Custom** tab.
3. Paste `https://github.com/ayghri/i-have-adhd` and press `Enter`.
4. Choose **Trust and install**.
5. Run `/reload` or start a new session to activate.

The ADHD rules load automatically at session start. To invoke the skill explicitly, use `/skill:i-have-adhd:i-have-adhd`.

### Update

`/plugins` in Kimi Code session, cursor to **I Have ADHD**, press `Enter`.

### Uninstall

`/plugins` in Kimi Code session, cursor to **I Have ADHD**, press `D`.


</details>

<details>
<summary><strong>Kiro CLI</strong></summary>

Kiro CLI discovers skills from `~/.kiro/skills/*/SKILL.md` (global) and `.kiro/skills/*/SKILL.md` (workspace). Clone the repo once, outside your projects, then copy the skill folder to either location.

### Install

```bash
git clone https://github.com/ayghri/i-have-adhd ~/i-have-adhd
```

Global (every project):

```bash
mkdir -p ~/.kiro/skills
cp -R ~/i-have-adhd/skills/i-have-adhd ~/.kiro/skills/
```

Workspace (this project only), from the project root:

```bash
mkdir -p .kiro/skills
cp -R ~/i-have-adhd/skills/i-have-adhd .kiro/skills/
```

### Verify

Start a Kiro session and type `/i-have-adhd`. The ruleset applies for the rest of that session. Say "stop adhd mode" or "normal mode" to turn it off.

### Update

Pull, then re-run the copy command that matches your install:

```bash
git -C ~/i-have-adhd pull --ff-only
cp -R ~/i-have-adhd/skills/i-have-adhd ~/.kiro/skills/   # global
cp -R ~/i-have-adhd/skills/i-have-adhd .kiro/skills/     # workspace, from the project root
```

### Uninstall

```bash
rm -rf ~/.kiro/skills/i-have-adhd   # global
rm -rf .kiro/skills/i-have-adhd     # workspace
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

The plugin supports OpenCode V1 **1.18.29+** and V2. It registers the skill and `/i-have-adhd` command, and adds optional always-on mode. Older V1 versions need an upgrade or the plugin from the previous skill release.

### Install

For OpenCode V2, install the package. OpenCode then tracks it for you: `Ctrl+R` in the plugin dialog checks for updates, `Ctrl+U` applies one, and from the CLI `opencode plugin check` / `opencode plugin update` do the same.

```bash
opencode plugin add github:ayghri/i-have-adhd
```

Alternatively, from a clone — this is also the method for OpenCode V1, which does not load packages:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

For an existing V1 installation, keep the `plugin` entry in `opencode.json`. If switching to the loader above, remove that entry.

Start a new session and type `/i-have-adhd`. The rules apply until you say `stop adhd mode` or `normal mode`.

#### Skill and command only (without always-on)

Alternatively, from a checkout, copy the skill and command into OpenCode's global directories:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### Verify

Start OpenCode, type `/`, and confirm `i-have-adhd` appears in the command list.

### Update

For the package install, OpenCode does it: `Ctrl+R` (dialog) or `opencode plugin check` shows whether a newer commit exists, and `Ctrl+U` or `opencode plugin update` applies it.

For the clone install:

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

For the copy-based install, pull your checkout and re-copy the two files.

### Uninstall

Remove `~/.config/opencode/plugins/i-have-adhd.js`. For the copy-based install, remove `~/.config/opencode/skills/i-have-adhd/` and `~/.config/opencode/commands/i-have-adhd.md`. For an existing V1 config-based install, remove its `plugin` entry.

### Always-on (optional)

Requires the plugin. The flag adds the complete ruleset to the system prompt on every turn:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` or `normal mode` asks the agent to return to its normal style for the current session. Delete the flag to stop automatic injection:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

If `XDG_CONFIG_HOME` is set, replace `~/.config` in these paths with that directory.

</details>

<details>
<summary><strong>Pi</strong></summary>

Pi discovers this repository as a native package: `extensions/` provides the session-persistent mode and `skills/` keeps the Agent Skills entry point available.

### Install

```bash
pi install https://github.com/ayghri/i-have-adhd
```

Start a new Pi session. Toggle ADHD-friendly output for the current session:

```text
/i-have-adhd
```

The footer shows `● ADHD ON` while the mode is active. Run the command again to turn it off, or be explicit:

```text
/i-have-adhd on
/i-have-adhd off
stop adhd mode
```

Like the Claude Code hook, the extension adds the ruleset to the conversation once instead of rewriting the system prompt on every request, and adds it again after compaction drops it.

The existing Agent Skills command remains available as an alias:

```text
/skill:i-have-adhd
```

Start a new Pi session with the mode enabled by default:

```bash
pi --adhd
```

### Verify

```bash
pi list
```

Confirm the GitHub package is listed, then type `/i-have-adhd` and check that `● ADHD ON` appears in the footer.

### Update

```bash
pi update https://github.com/ayghri/i-have-adhd
```

Or update every unpinned Pi package with `pi update --extensions`.

### Uninstall

```bash
pi remove https://github.com/ayghri/i-have-adhd
```

### Always-on (optional)

Create a flag in Pi's agent configuration directory:

```bash
touch ~/.pi/agent/.i-have-adhd-always
```

The extension checks the flag at every new, resumed, forked, or reloaded session. A saved choice for the current session wins over this default, so `stop adhd mode` keeps that session disabled.

Back to on-demand:

```bash
rm ~/.pi/agent/.i-have-adhd-always
```

### Config file (optional)

Create `~/.pi/agent/i-have-adhd.json` in Pi's agent configuration directory:

```json
{
  "alwaysOn": true,
  "hideStatus": true
}
```

- `alwaysOn`: start every session with the rules active — same as the `.i-have-adhd-always` flag file, which still works
- `hideStatus`: keep the `● ADHD ON` status-bar entry hidden; the rules and the `/i-have-adhd` command still work

Read once at extension startup, so restart Pi after changing it. A saved choice for the current session wins over `alwaysOn`, so `stop adhd mode` keeps that session disabled.

If `PI_CODING_AGENT_DIR` is set, put `.i-have-adhd-always` in that directory instead. Run `/reload` or start a new session after changing the flag.

</details>


<details>
<summary><strong>Oh My Pi (OMP)</strong></summary>

### Install

```bash
omp plugin marketplace add ayghri/i-have-adhd
omp plugin install --scope user i-have-adhd@i-have-adhd
```

Start a new OMP session and run `/i-have-adhd` to toggle the mode.

### Update

```bash
omp plugin marketplace update i-have-adhd
omp plugin upgrade --scope user i-have-adhd@i-have-adhd
```

### Uninstall

```bash
omp plugin uninstall --scope user i-have-adhd@i-have-adhd
omp plugin marketplace remove i-have-adhd
```

</details>


<details>
<summary><strong>Qwen Code</strong></summary>

### Install

```bash
qwen extensions install ayghri/i-have-adhd
```

Qwen Code supports the GitHub shorthand and installs the repository as a
native extension. The extension discovers the skill under `skills/`.

Type `/i-have-adhd` to invoke the skill explicitly. Installing the extension
does not change output until the skill is invoked.

### Verify

```bash
qwen extensions list
```

Then start a new Qwen Code session and run:

```text
/skills
```

Confirm that `i-have-adhd` appears in the list.

### Update

```bash
qwen extensions update i-have-adhd
```

### Uninstall

```bash
qwen extensions uninstall i-have-adhd
```

</details>

<details>
<summary><strong>Zed</strong></summary>

Zed's Agent reads Agent Skills natively using the same SKILL.md format without conversion. Note that Zed's older "Rules" have been replaced by Skills alongside AGENTS.md instructions.

### Install

In the Agent Panel, open the Skills manager and choose **Create skill from URL** (also in the command palette as `agent: create skill from url`), then paste:

```
https://github.com/ayghri/i-have-adhd/blob/main/skills/i-have-adhd/SKILL.md
```

Save it in **User** scope for every project, or **Project** scope for one. Then type `/i-have-adhd` in the Agent Panel.

Prefer the filesystem? Clone the repo and drop the skill folder into your user skills directory:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.agents/skills
cp -R i-have-adhd/skills/i-have-adhd ~/.agents/skills/
```

### Verify

Open the Skills manager in the Agent Panel and confirm `i-have-adhd` is listed. Or type `/` and confirm it appears.

### Update

Re-import from the same URL (overwrites), or re-copy the folder after `git pull`.

### Uninstall

Remove `i-have-adhd` from the Skills manager, or delete `~/.agents/skills/i-have-adhd`.

### Always-on (optional)

Add to your personal `~/.config/zed/AGENTS.md`:

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```

</details>

<details>
<summary><strong>Cursor, Amp, and any other agent-skills harness</strong></summary>

Works with any harness that reads agent skills. Swap `-a <agent>` for yours.

### Install

```bash
npx skills add ayghri/i-have-adhd                  # this workspace
npx skills add ayghri/i-have-adhd -g               # all projects
npx skills add ayghri/i-have-adhd -a cursor -y     # one agent only
npx skills add ayghri/i-have-adhd -a opencode -y
```

New agent chat, type `/i-have-adhd`.

Without the CLI, copy the skill folder into whatever path your agent scans:

```bash
git clone https://github.com/ayghri/i-have-adhd
mkdir -p ~/.cursor/skills     # Cursor. Use .agents/skills for OpenCode, or your agent's own path
cp -R i-have-adhd/skills/i-have-adhd ~/.cursor/skills/
```

### Verify

```bash
npx skills list
npx skills ls -g    # if installed globally
```

### Update

```bash
npx skills update i-have-adhd
npx skills update -g    # if installed globally
```

### Uninstall

```bash
npx skills remove i-have-adhd
npx skills remove i-have-adhd -g    # if installed globally
```

### Always-on (optional)

Paste this into your agent's persistent rules file. Cursor: **Settings → Rules → User Rules**, or a project rule under `.cursor/rules/` with `alwaysApply: true`. OpenCode: `~/.config/opencode/AGENTS.md`.

```markdown
## Output style

The reader has ADHD. Shape every response so it can be acted on:

1. Lead with the answer or next action: command, path, or snippet first.
2. Number multi-step work; one bounded action per step.
3. End with one next action doable in under two minutes.
4. Finish the current issue before raising a new one.
5. Restate progress each turn ("step 3 of 5 done").
6. Give time estimates in concrete units, never "a bit".
7. After a change, show what now works.
8. Errors: state location, cause, and fix. No drama.
9. Cap lists to 5 items per group, most relevant first. This shapes presentation only: never drop relevant items when completeness matters.
10. No preamble, no recaps, no closers.

Exceptions: explain fully when asked to explain. Confirm before destructive actions. After three failed fixes, stop and name the doubtful assumption. If the request is ambiguous, ask one short question. If a rule would delete the answer itself (e.g. the reader asks for options), the task wins. If the harness's system prompt requires something these rules ban, the harness wins.

If the reader says "stop adhd mode" or "normal mode", return to your default style for the rest of the session.
```
</details>


## How activation works

1. **Installed, not invoked.** In Claude Code, Qwen Code, Codex, and Grok, nothing happens until you invoke the skill explicitly. Claude Code, Qwen Code, and Grok honor `disable-model-invocation: true` in `SKILL.md`; Codex honors `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Other harnesses may load every skill's description at startup and activate the skill themselves.
2. **You invoke it explicitly.** Type `/i-have-adhd` in Claude Code, Qwen Code, or Grok, or `$i-have-adhd` in Codex. Rules stay on for that session. "stop adhd mode" or "normal mode" turns them off.
3. **You touch `~/.claude/.i-have-adhd-always`** (Claude Code). A `SessionStart` hook loads the full ruleset from message one, every session.
4. **You add the always-on snippet above** (Grok, Codex, and other harnesses). Grok reads `~/.grok/AGENTS.md` and `~/.grok/rules/*.md`. Keeps the core rules in your agent's persistent context.

In Claude Code, Qwen Code, Codex, and Grok, no middle ground: if you did not turn it on, it is off.

## Troubleshooting

**`/i-have-adhd` not in autocomplete.** Restart the agent. The plugin index is read at startup. On Grok, also run `grok plugin enable i-have-adhd` and confirm the install used `--trust`.

**Always-on flag has no effect.** Update the plugin (`claude plugin marketplace update i-have-adhd`, then `claude plugin update i-have-adhd@i-have-adhd`) and restart. Hooks are read at startup, and the flag needs the plugin version that ships `hooks/hooks.json`. Grok does not read `~/.claude/.i-have-adhd-always`; put the always-on block in `~/.grok/AGENTS.md` or `~/.grok/rules/i-have-adhd.md`.

**`claude plugin marketplace add` fails.** Use the `owner/repo` form. A local path must point at the repo root, not `.claude-plugin/`.

**`grok plugin install` does nothing visible.** Add `--trust`, then run `grok plugin enable i-have-adhd`, then start a new session. Grok plugins stay off and untrusted until those two steps.

**Installed but replies still preamble.** Open a new session. If it still drifts, tighten the wording in `skills/i-have-adhd/SKILL.md`.

**Want different rules.** Fork, edit `skills/i-have-adhd/SKILL.md`, then swap your copy in:

```bash
claude plugin uninstall i-have-adhd            # drop the upstream copy first:
claude plugin marketplace remove i-have-adhd   # fork and upstream share both names
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Restart, then re-invoke `/i-have-adhd`.

**Skill missing after `npx skills add`.** Start a new agent chat. Skills are indexed at session start. Confirm the folder landed where your agent scans (`~/.cursor/skills/` for Cursor, `.agents/skills/` for OpenCode) and that the frontmatter `name` matches the folder name.
