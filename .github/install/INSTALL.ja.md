# インストール方法

<details>
<summary><strong>Claude Code</strong></summary>

### インストール

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

`/i-have-adhd` と入力します。

### 確認

```bash
claude plugin list
```

### 更新

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### アンインストール

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

インストールしたまま無効化する場合：`claude plugin disable i-have-adhd`

### 常時有効（任意）

`SessionStart` フックが毎セッション開始時に完全なルールセットを読み込むため、`/i-have-adhd` の入力が不要になります：

```bash
touch ~/.claude/.i-have-adhd-always
```

カスタムの Claude 設定ディレクトリを使用している場合は、代わりにそこにフラグファイルを作成します：

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

手動呼び出し（オンデマンド）に戻す場合：

```bash
rm ~/.claude/.i-have-adhd-always
```

フックはフラグファイルが存在する場合にのみ動作するため、プラグインをインストールしただけでは動作に影響しません。現在のセッションでのみ無効化したい場合は `stop adhd mode` と入力してください。

</details>

<details>
<summary><strong>Codex</strong></summary>

### インストール

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

`$i-have-adhd` と明示的に入力してスキルを呼び出します。Codex が自動で有効化することはありません。

### 確認

```bash
codex plugin list
```

### 更新

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### アンインストール

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### 常時有効（任意）

`~/.codex/AGENTS.md` に追加：

```markdown
## 出力スタイル

読み手はADHDです。すぐ行動に移せるよう、すべての回答を以下のように構成してください：

1. 答えや次に取るべき行動から始める：コマンド、パス、コードスニペットを最優先で提示する。
2. 複数ステップの作業には番号を付ける（1ステップにつき明確な行動1つ）。
3. 2分以内に完了できる具体的な次の行動を1つ提示して終える。
4. 新しい論点を挙げる前に、現在の問題を解決して終わらせる。
5. ターンごとに進捗を明記する（例: 「5ステップ中3ステップ完了」）。
6. 所要時間は「少し」などの曖昧な表現を使わず、分単位などの具体的な数値で示す。
7. 変更後は、何が動作するようになったかを目に見える形で示す。
8. エラーは場所・原因・修正方法を淡々と伝える（大げさな表現は避ける）。
9. リストはグループごとに最大5項目とし、関連性の高い順に並べる。これは表示方法のルールであり、網羅性が必要な場合に関連する項目を削ってはならない。
10. 前置き、要約、締めの挨拶は入れない。

例外規定：解説を求められた場合は十分に説明する。破壊的な操作を行う前には必ず確認を取る。修正に3回失敗した場合は一度停止し、前提条件のどこに誤りがあるかを指摘する。指示が曖昧な場合は短い質問を1つだけ行う。ルールに従うと答えそのものが消えてしまう場合（例：選択肢を求められた場合）は、タスクを優先する。ハーネスのシステムプロンプトがこのルールで禁じていることを求める場合は、ハーネスを優先する。

読み手が「stop adhd mode」または「normal mode」と言ったら、そのセッションの残りは通常のスタイルに戻す。
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

プラグインは OpenCode V1 **1.18.29以降**と V2 に対応しています。スキルと `/i-have-adhd` コマンドを登録し、任意の常時有効モードを提供します。古い V1 はアップグレードするか、以前のスキルリリースのプラグインを使用してください。

### インストール

すべてのプロジェクトで使用する場合：

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

既存の V1 インストールでは、`opencode.json` の `plugin` エントリーを保持してください。上記のローダーに切り替える場合は、そのエントリーを削除してください。

新しいセッションで `/i-have-adhd` と入力します。`stop adhd mode` または `normal mode` と入力するまでルールが維持されます。

#### スキルとコマンドのみ（常時有効なし）

別の方法として、チェックアウト先からスキルとコマンドをグローバルディレクトリにコピーできます：

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### 確認

OpenCode を起動し、`/` と入力して、コマンド一覧に `i-have-adhd` があることを確認します。

### 更新

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

コピー方式では、チェックアウトを更新した後に2つのファイルを再度コピーしてください。

### アンインストール

`~/.config/opencode/plugins/i-have-adhd.js` を削除します。コピー方式では `~/.config/opencode/skills/i-have-adhd/` と `~/.config/opencode/commands/i-have-adhd.md` を削除します。既存の V1 設定方式では、該当する `plugin` エントリーを削除します。

### 常時有効（任意）

プラグインが必要です。フラグを作成すると、毎ターン完全なルールセットがシステムプロンプトに追加されます：

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` または `normal mode` は、現在のセッションで通常の出力に戻るようエージェントに指示します。自動注入を停止するにはフラグを削除してください：

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

`XDG_CONFIG_HOME` を設定している場合は、これらのパスの `~/.config` をそのディレクトリに置き換えてください。

</details>

## 有効化の仕組み

1. **インストール済み・未呼び出しの状態**：Claude Code、Qwen Code、Codex では、スキルを明示的に呼び出すまで何も起こりません。Claude Code と Qwen Code は `SKILL.md` 内の設定項目である `disable-model-invocation: true` に従い、Codex は `agents/openai.yaml` 内の `policy.allow_implicit_invocation: false` に従います。その他の環境では、起動時にすべてのスキルの説明文を読み込み、自動で有効化する場合があります。
2. **明示的に呼び出す**：Claude Code や Qwen Code では `/i-have-adhd`、Codex では `$i-have-adhd` と入力します。そのセッション中はルールが有効になります。`stop adhd mode` または `normal mode` でオフにできます。
3. **`~/.claude/.i-have-adhd-always` を作成する**（Claude Code）：`SessionStart` フックにより、すべてのセッションで最初のメッセージから完全なルールセットが読み込まれます。
4. **上記の常時有効スニペットを追加する**（その他の環境）：エージェントの永続コンテキスト内に中核ルールを保持します。

Claude Code、Qwen Code、Codex には中間状態がありません。有効化していなければオフのままです。

## トラブルシューティング

**`/i-have-adhd` が自動補完に表示されない →** エージェントを再起動してください。プラグインのインデックスは起動時に読み込まれます。

**常時有効フラグが効かない →** プラグインを更新（`claude plugin marketplace update i-have-adhd` の後に `claude plugin update i-have-adhd@i-have-adhd`）して再起動してください。フックは起動時に読み込まれるほか、フラグの認識には `hooks/hooks.json` が含まれるバージョンが必要です。

**`claude plugin marketplace add` が失敗する →** `owner/repo` 形式を使用してください。ローカルパスを指定する場合は `.claude-plugin/` ではなくリポジトリのルートを指す必要があります。

**インストールしたのに回答に前置きが入る →** 新しいセッションを開いてください。それでも指示から逸脱する場合は、`skills/i-have-adhd/SKILL.md` の文言をより厳格に調整してください。

**自分好みのルールに変更したい →** Fork して `skills/i-have-adhd/SKILL.md` を編集し、自分のコピーに差し替えます：

```bash
claude plugin uninstall i-have-adhd            # 先に本家のコピーを削除
claude plugin marketplace remove i-have-adhd   # Fork版と本家で名前が重複するため
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

再起動してから、`/i-have-adhd` をもう一度呼び出してください。