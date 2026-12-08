# 安装方法

<details>
<summary><strong>Claude Code</strong></summary>

### 安装

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

输入 `/i-have-adhd`。

### 验证

```bash
claude plugin list
```

### 更新

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### 卸载

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

也可以保留安装并将其关闭：`claude plugin disable i-have-adhd`。

### 始终启用（可选）

`SessionStart` 钩子会在每次会话开始时加载完整规则，无需输入 `/i-have-adhd`：

```bash
touch ~/.claude/.i-have-adhd-always
```

如果你使用自定义 Claude 配置目录，请改为在其中创建标志文件：

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

恢复为按需启用：

```bash
rm ~/.claude/.i-have-adhd-always
```

该钩子只在标志文件存在时触发，因此仅安装插件不会改变任何行为。“stop adhd mode”仍可在当前会话中将其关闭。

</details>

<details>
<summary><strong>Codex</strong></summary>

### 安装

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

明确输入 `$i-have-adhd` 来启用此技能。Codex 不会自动调用它。

### 验证

```bash
codex plugin list
```

### 更新

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### 卸载

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### 始终启用（可选）

添加到 `~/.codex/AGENTS.md`：

```markdown
## 输出风格

读者有 ADHD。请让每条回复都便于立即执行：

1. 先给出答案或下一步行动：命令、路径或代码片段优先。
2. 为多步骤工作编号；每一步只包含一个明确的行动。
3. 最后给出一个能在两分钟内完成的下一步行动。
4. 先解决当前问题，再提出新问题。
5. 每轮重述进度（“5 步中的第 3 步已完成”）。
6. 用具体单位估算时间，绝不说“一会儿”。
7. 修改后说明现在可以正常工作的内容。
8. 出错时说明位置、原因和修复方法，不夸大。
9. 列表每组最多 5 项，最相关的排在前面。此规则只影响呈现方式：需要完整时，不要省略相关项。
10. 不要前言、回顾或结束语。

例外：用户要求解释时应充分说明。执行破坏性操作前先确认。连续三次修复失败后停止，并指出可疑的假设。请求含糊时只问一个简短问题。如果某条规则会删掉答案本身（例如读者询问有哪些选项），以任务为准。如果运行环境（harness）的系统提示要求这些规则禁止的内容，以运行环境为准。

如果读者说“stop adhd mode”或“normal mode”，在本次会话剩余部分恢复默认风格。
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

插件支持 OpenCode V1 **1.18.29及以上**和 V2。它注册技能与 `/i-have-adhd` 命令，并提供可选的始终启用模式。较旧的 V1 需要升级，或继续使用上一个技能版本的插件。

### 安装

在所有项目中使用：

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

现有 V1 安装请保留 `opencode.json` 中的 `plugin` 条目。如果改用上述加载文件，请删除该条目。

开启新会话并输入 `/i-have-adhd`。规则持续生效，直到输入 `stop adhd mode` 或 `normal mode`。

#### 仅技能与命令（不含始终启用）

也可以从检出目录将技能与命令复制到 OpenCode 的全局目录：

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### 验证

启动 OpenCode，输入 `/`，确认命令列表中出现 `i-have-adhd`。

### 更新

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

使用复制方式安装时，更新检出目录后重新复制这两个文件。

### 卸载

删除 `~/.config/opencode/plugins/i-have-adhd.js`。使用复制方式安装时，删除 `~/.config/opencode/skills/i-have-adhd/` 和 `~/.config/opencode/commands/i-have-adhd.md`。现有 V1 配置方式则移除相应的 `plugin` 条目。

### 始终启用（可选）

需要插件。创建标志后，每一轮都会将完整规则集追加到系统提示：

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` 或 `normal mode` 会要求代理在当前会话中恢复通常的输出风格。删除标志可停止自动注入：

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

如果设置了 `XDG_CONFIG_HOME`，请将这些路径中的 `~/.config` 替换为该目录。

</details>

## 启用机制

1. **已安装但未调用。** 在 Claude Code、Qwen Code 和 Codex 中，只有明确调用技能后才会发生变化。Claude Code 和 Qwen Code 遵循 `SKILL.md` 中的 `disable-model-invocation: true`；Codex 遵循 `agents/openai.yaml` 中的 `policy.allow_implicit_invocation: false`。其他运行环境可能会在启动时加载每个技能的描述，并自行启用技能。
2. **明确调用技能。** 在 Claude Code 或 Qwen Code 中输入 `/i-have-adhd`，在 Codex 中输入 `$i-have-adhd`。规则将在该会话中启用。输入“stop adhd mode”或“normal mode”可将其关闭。
3. **创建 `~/.claude/.i-have-adhd-always`**（Claude Code）。`SessionStart` 钩子会在每次会话中从第一条消息起加载完整规则。
4. **添加上面的始终启用片段**（其他运行环境）。这样会将核心规则保留在智能体的持久上下文中。

在 Claude Code、Qwen Code 和 Codex 中没有中间状态：未启用就是关闭。

## 故障排除

**自动补全中没有 `/i-have-adhd`。** 重启智能体。插件索引在启动时读取。

**始终启用标志无效。** 更新插件（先运行 `claude plugin marketplace update i-have-adhd`，再运行 `claude plugin update i-have-adhd@i-have-adhd`）并重启。钩子在启动时读取，且该标志需要包含 `hooks/hooks.json` 的插件版本。

**`claude plugin marketplace add` 失败。** 使用 `owner/repo` 格式。本地路径必须指向仓库根目录，而不是 `.claude-plugin/`。

**已安装，但回复仍有开场白。** 开启新会话。如果仍然偏离，请收紧 `skills/i-have-adhd/SKILL.md` 中的措辞。

**想使用不同规则。** Fork 仓库，编辑 `skills/i-have-adhd/SKILL.md`，然后换成你的副本：

```bash
claude plugin uninstall i-have-adhd            # 先移除上游副本：
claude plugin marketplace remove i-have-adhd   # fork 与上游使用相同名称
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

重启，然后再次调用 `/i-have-adhd`。