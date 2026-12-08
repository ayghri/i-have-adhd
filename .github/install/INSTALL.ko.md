# 설치 방법

<details>
<summary><strong>Claude Code</strong></summary>

### 설치

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

`/i-have-adhd`를 입력하세요.

### 확인

```bash
claude plugin list
```

### 업데이트

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### 제거

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

설치된 상태로 비활성화하려면 `claude plugin disable i-have-adhd`를 실행하세요.

### 항상 활성화(선택 사항)

`SessionStart` 훅이 매 세션 시작 시 전체 규칙을 불러오므로 `/i-have-adhd`를 입력할 필요가 없습니다:

```bash
touch ~/.claude/.i-have-adhd-always
```

사용자 지정 Claude 설정 디렉터리를 사용한다면, 대신 그곳에 플래그 파일을 만드세요:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

필요할 때만 켜는 방식으로 돌아가려면:

```bash
rm ~/.claude/.i-have-adhd-always
```

훅은 플래그 파일이 있을 때만 실행되므로 플러그인 설치만으로는 아무것도 바뀌지 않습니다. "stop adhd mode"는 현재 세션에서 계속 비활성화합니다.

</details>

<details>
<summary><strong>Codex</strong></summary>

### 설치

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

`$i-have-adhd`를 명시적으로 입력해 활성화하세요. Codex는 이 스킬을 자동으로 호출하지 않습니다.

### 확인

```bash
codex plugin list
```

### 업데이트

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### 제거

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### 항상 활성화(선택 사항)

`~/.codex/AGENTS.md`에 추가하세요:

```markdown
## 출력 스타일

읽는 사람은 ADHD가 있습니다. 모든 답변을 바로 실행할 수 있도록 구성하세요:

1. 답이나 다음 행동부터 제시하세요. 명령어, 경로 또는 코드 조각을 먼저 보여 주세요.
2. 여러 단계의 작업에는 번호를 붙이고, 단계마다 범위가 명확한 행동 하나만 두세요.
3. 2분 안에 할 수 있는 다음 행동 하나로 끝내세요.
4. 새 문제를 꺼내기 전에 현재 문제를 마무리하세요.
5. 매 턴마다 진행 상황을 다시 알려 주세요("5단계 중 3단계 완료").
6. 시간은 구체적인 단위로 예상하고 "조금"이라고 하지 마세요.
7. 변경 후에는 이제 무엇이 작동하는지 보여 주세요.
8. 오류는 위치, 원인, 해결 방법을 담담하게 알려 주세요.
9. 목록은 그룹당 최대 5개 항목으로, 관련성이 높은 순서로 보여 주세요. 이는 표시 방식에만 적용됩니다. 완전성이 필요할 때 관련 항목을 빼지 마세요.
10. 서론, 요약, 마무리 인사를 넣지 마세요.

예외: 설명을 요청받으면 충분히 설명하세요. 파괴적인 작업 전에는 확인하세요. 세 번의 수정이 실패하면 멈추고 의심되는 가정을 밝히세요. 요청이 모호하면 짧은 질문 하나를 하세요. 규칙 때문에 답 자체가 사라진다면(예: 선택지를 물어볼 때) 작업을 우선하세요. 하네스의 시스템 프롬프트가 이 규칙이 금지하는 것을 요구하면 하네스를 우선하세요.

읽는 사람이 "stop adhd mode" 또는 "normal mode"라고 하면 남은 세션 동안 기본 스타일로 돌아가세요.
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

플러그인은 OpenCode V1 **1.18.29 이상**과 V2를 지원합니다. 스킬과 `/i-have-adhd` 명령을 등록하고 선택 사항인 항상 활성화 모드를 제공합니다. 이전 V1 버전은 업그레이드하거나 이전 스킬 릴리스의 플러그인을 사용하세요.

### 설치

모든 프로젝트에서 사용하려면:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

기존 V1 설치에서는 `opencode.json`의 `plugin` 항목을 유지하세요. 위 로더로 전환한다면 해당 항목을 제거하세요.

새 세션에서 `/i-have-adhd`를 입력하세요. `stop adhd mode` 또는 `normal mode`를 입력할 때까지 규칙이 유지됩니다.

#### 스킬과 명령만 설치(항상 활성화 없음)

대신 저장소에서 스킬과 명령을 OpenCode의 전역 디렉터리에 복사할 수 있습니다:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### 확인

OpenCode를 시작하고 `/`를 입력해 명령 목록에 `i-have-adhd`가 있는지 확인하세요.

### 업데이트

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

복사 방식으로 설치했다면 저장소를 업데이트한 후 두 파일을 다시 복사하세요.

### 제거

`~/.config/opencode/plugins/i-have-adhd.js`를 삭제하세요. 복사 방식으로 설치했다면 `~/.config/opencode/skills/i-have-adhd/`와 `~/.config/opencode/commands/i-have-adhd.md`를 삭제하세요. 기존 V1 설정 방식에서는 해당 `plugin` 항목을 제거하세요.

### 항상 활성화(선택 사항)

플러그인이 필요합니다. 플래그를 만들면 매 턴마다 전체 규칙이 시스템 프롬프트에 추가됩니다:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` 또는 `normal mode`는 현재 세션에서 기본 응답 스타일로 돌아가도록 에이전트에 요청합니다. 자동 주입을 멈추려면 플래그를 삭제하세요:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

`XDG_CONFIG_HOME`이 설정되어 있다면 이 경로들의 `~/.config`를 해당 디렉터리로 바꾸세요.

</details>

## 활성화 방식

1. **설치했지만 호출하지 않은 상태.** Claude Code, Qwen Code, Codex에서는 명시적으로 호출하기 전까지 아무 일도 일어나지 않습니다. Claude Code와 Qwen Code는 `SKILL.md`의 `disable-model-invocation: true`를 따르고, Codex는 `agents/openai.yaml`의 `policy.allow_implicit_invocation: false`를 따릅니다. 다른 실행 환경은 시작 시 각 스킬 설명을 불러와 스스로 활성화할 수 있습니다.
2. **명시적으로 호출합니다.** Claude Code와 Qwen Code에서는 `/i-have-adhd`를, Codex에서는 `$i-have-adhd`를 입력합니다. 해당 세션에서 규칙이 활성화됩니다. "stop adhd mode" 또는 "normal mode"로 끌 수 있습니다.
3. **`~/.claude/.i-have-adhd-always`를 만듭니다**(Claude Code). `SessionStart` 훅이 매 세션의 첫 메시지부터 전체 규칙을 불러옵니다.
4. **위의 항상 활성화 코드 조각을 추가합니다**(기타 실행 환경). 핵심 규칙이 에이전트의 영구 컨텍스트에 유지됩니다.

Claude Code, Qwen Code, Codex에는 중간 상태가 없습니다. 켜지 않았다면 꺼져 있습니다.

## 문제 해결

**자동 완성에 `/i-have-adhd`가 없습니다.** 에이전트를 다시 시작하세요. 플러그인 인덱스는 시작 시 읽힙니다.

**항상 활성화 플래그가 작동하지 않습니다.** 플러그인을 업데이트하고(`claude plugin marketplace update i-have-adhd` 실행 후 `claude plugin update i-have-adhd@i-have-adhd`) 다시 시작하세요. 훅은 시작 시 읽히며 플래그에는 `hooks/hooks.json`이 포함된 플러그인 버전이 필요합니다.

**`claude plugin marketplace add`가 실패합니다.** `owner/repo` 형식을 사용하세요. 로컬 경로는 `.claude-plugin/`이 아니라 저장소 루트를 가리켜야 합니다.

**설치했지만 답변에 여전히 서론이 있습니다.** 새 세션을 여세요. 계속 어긋난다면 `skills/i-have-adhd/SKILL.md`의 표현을 더 엄격하게 바꾸세요.

**다른 규칙을 원합니다.** 저장소를 포크하고 `skills/i-have-adhd/SKILL.md`를 수정한 뒤 자신의 복사본으로 교체하세요:

```bash
claude plugin uninstall i-have-adhd            # 먼저 업스트림 복사본 제거:
claude plugin marketplace remove i-have-adhd   # 포크와 업스트림은 같은 이름 사용
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

다시 시작한 뒤 `/i-have-adhd`를 다시 호출하세요.