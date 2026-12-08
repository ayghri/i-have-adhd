# Como instalar

<details>
<summary><strong>Claude Code</strong></summary>

### Instalar

```bash
claude plugin marketplace add ayghri/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Digite `/i-have-adhd`.

### Verificar

```bash
claude plugin list
```

### Atualizar

```bash
claude plugin marketplace update i-have-adhd
claude plugin update i-have-adhd@i-have-adhd
```

### Desinstalar

```bash
claude plugin uninstall i-have-adhd
claude plugin marketplace remove i-have-adhd
```

Ou mantenha instalado e desative: `claude plugin disable i-have-adhd`.

### Sempre ativo (opcional)

Um hook `SessionStart` carrega todas as regras no início de cada sessão; não é preciso usar `/i-have-adhd`:

```bash
touch ~/.claude/.i-have-adhd-always
```

Se você usa um diretório de configuração personalizado do Claude, crie o arquivo de sinalização nele:

```bash
touch "$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
```

Para voltar ao modo sob demanda:

```bash
rm ~/.claude/.i-have-adhd-always
```

O hook só é executado quando o arquivo de sinalização existe, portanto instalar o plugin não muda nada por si só. "stop adhd mode" ainda o desativa na sessão atual.

</details>

<details>
<summary><strong>Codex</strong></summary>

### Instalar

```bash
codex plugin marketplace add ayghri/i-have-adhd --ref main
codex plugin add i-have-adhd@i-have-adhd
```

Ative a skill explicitamente digitando `$i-have-adhd`. O Codex não a invoca automaticamente.

### Verificar

```bash
codex plugin list
```

### Atualizar

```bash
codex plugin marketplace upgrade i-have-adhd
codex plugin remove i-have-adhd
codex plugin add i-have-adhd@i-have-adhd
```

### Desinstalar

```bash
codex plugin remove i-have-adhd
codex plugin marketplace remove i-have-adhd
```

### Sempre ativo (opcional)

Adicione ao `~/.codex/AGENTS.md`:

```markdown
## Estilo de resposta

A pessoa que lê tem TDAH. Estruture cada resposta para que ela possa agir:

1. Comece pela resposta ou próxima ação: comando, caminho ou trecho de código primeiro.
2. Numere trabalhos com várias etapas; uma ação bem delimitada por etapa.
3. Termine com uma próxima ação que possa ser feita em menos de dois minutos.
4. Conclua o problema atual antes de levantar outro.
5. Reafirme o progresso a cada turno ("etapa 3 de 5 concluída").
6. Dê estimativas de tempo em unidades concretas, nunca "um pouco".
7. Após uma alteração, mostre o que agora funciona.
8. Erros: informe local, causa e correção, sem drama.
9. Limite listas a 5 itens por grupo, os mais relevantes primeiro. Isso afeta só a apresentação: nunca omita itens relevantes quando a completude importar.
10. Sem preâmbulo, recapitulação ou despedida.

Exceções: explique por completo quando pedirem. Confirme antes de ações destrutivas. Após três tentativas de correção sem sucesso, pare e identifique a suposição duvidosa. Se o pedido for ambíguo, faça uma pergunta curta. Se uma regra eliminar a própria resposta (por exemplo, quando pedem opções), a tarefa vence. Se o prompt de sistema do harness exigir algo que estas regras proíbem, o harness vence.

Se a pessoa disser "stop adhd mode" ou "normal mode", volte ao seu estilo padrão pelo resto da sessão.
```

</details>

<details>
<summary><strong>OpenCode</strong></summary>

O plugin suporta OpenCode V1 **1.18.29 ou superior** e V2. Registra a skill e o comando `/i-have-adhd` e oferece o modo sempre ativo opcional. Versões anteriores do V1 precisam ser atualizadas ou usar o plugin da versão anterior da skill.

### Instalação

Para usar em todos os projetos:

```bash
git clone https://github.com/ayghri/i-have-adhd ~/.config/opencode/vendor/i-have-adhd
mkdir -p ~/.config/opencode/plugins
cat > ~/.config/opencode/plugins/i-have-adhd.js <<'EOF'
export { default } from '../vendor/i-have-adhd/.opencode/plugins/i-have-adhd.mjs';
EOF
```

Para uma instalação V1 existente, mantenha a entrada `plugin` em `opencode.json`. Se mudar para o carregador acima, remova essa entrada.

Inicie uma nova sessão e digite `/i-have-adhd`. As regras permanecem até você dizer `stop adhd mode` ou `normal mode`.

#### Apenas skill e comando (sem modo sempre ativo)

Como alternativa, copie a skill e o comando do repositório para os diretórios globais do OpenCode:

```bash
mkdir -p ~/.config/opencode/skills/i-have-adhd ~/.config/opencode/commands
cp skills/i-have-adhd/SKILL.md ~/.config/opencode/skills/i-have-adhd/SKILL.md
cp .opencode/command/i-have-adhd.md ~/.config/opencode/commands/i-have-adhd.md
```

### Verificação

Inicie o OpenCode, digite `/` e confirme que `i-have-adhd` aparece na lista de comandos.

### Atualização

```bash
git -C ~/.config/opencode/vendor/i-have-adhd pull
```

Na instalação por cópia, atualize o repositório e copie novamente os dois arquivos.

### Desinstalação

Remova `~/.config/opencode/plugins/i-have-adhd.js`. Na instalação por cópia, remova `~/.config/opencode/skills/i-have-adhd/` e `~/.config/opencode/commands/i-have-adhd.md`. Para uma instalação V1 já configurada, remova a entrada `plugin` correspondente.

### Sempre ativo (opcional)

Requer o plugin. Criar o arquivo de sinalização adiciona todas as regras ao prompt do sistema em cada turno:

```bash
touch ~/.config/opencode/.i-have-adhd-always
```

`stop adhd mode` ou `normal mode` pede ao agente que volte ao estilo padrão na sessão atual. Remova o arquivo para interromper a inclusão automática:

```bash
rm ~/.config/opencode/.i-have-adhd-always
```

Se `XDG_CONFIG_HOME` estiver definido, substitua `~/.config` nesses caminhos por esse diretório.

</details>

## Como a ativação funciona

1. **Instalada, mas não invocada.** No Claude Code, Qwen Code e Codex, nada acontece até que você invoque a skill explicitamente. Claude Code e Qwen Code respeitam `disable-model-invocation: true` em `SKILL.md`; o Codex respeita `policy.allow_implicit_invocation: false` em `agents/openai.yaml`. Outros ambientes podem carregar a descrição de cada skill na inicialização e ativá-la por conta própria.
2. **Você a invoca explicitamente.** Digite `/i-have-adhd` no Claude Code ou Qwen Code, ou `$i-have-adhd` no Codex. As regras ficam ativas nessa sessão. "stop adhd mode" ou "normal mode" as desativa.
3. **Você cria `~/.claude/.i-have-adhd-always`** (Claude Code). Um hook `SessionStart` carrega todas as regras desde a primeira mensagem, em toda sessão.
4. **Você adiciona o trecho sempre ativo acima** (outros ambientes). Isso mantém as regras principais no contexto persistente do agente.

No Claude Code, Qwen Code e Codex não há meio-termo: se você não ativou, está desativado.

## Solução de problemas

**`/i-have-adhd` não aparece no preenchimento automático.** Reinicie o agente. O índice de plugins é lido na inicialização.

**A flag de sempre ativo não funciona.** Atualize o plugin (`claude plugin marketplace update i-have-adhd` e depois `claude plugin update i-have-adhd@i-have-adhd`) e reinicie. Hooks são lidos na inicialização, e a flag exige a versão que inclui `hooks/hooks.json`.

**`claude plugin marketplace add` falha.** Use o formato `owner/repo`. Um caminho local deve apontar para a raiz do repositório, não para `.claude-plugin/`.

**Instalada, mas as respostas ainda têm preâmbulo.** Abra uma nova sessão. Se continuar desviando, torne mais rigoroso o texto em `skills/i-have-adhd/SKILL.md`.

**Quer regras diferentes.** Faça um fork, edite `skills/i-have-adhd/SKILL.md` e troque pela sua cópia:

```bash
claude plugin uninstall i-have-adhd            # remova primeiro a cópia upstream:
claude plugin marketplace remove i-have-adhd   # o fork e o upstream usam o mesmo nome
claude plugin marketplace add <your-username>/i-have-adhd
claude plugin install i-have-adhd@i-have-adhd
```

Reinicie e invoque `/i-have-adhd` novamente.