#!/usr/bin/env sh
# SessionStart hook: injects the full i-have-adhd ruleset when the user has
# opted in by creating $CLAUDE_CONFIG_DIR/.i-have-adhd-always (default ~/.claude).
# When CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1 strips CLAUDE_CONFIG_DIR, checks the
# parent of /plugins/cache/ before falling back to ~/.claude.
# Never blocks session start: any failure exits 0.
#
# POSIX fallback for environments where the default Node hook cannot run. It
# works with sh on macOS/Linux and Git Bash on Windows without a Node install.

# Resolve the script directory cleanly so SKILL.md and cache-parent lookup work
# even if $0 is a relative path.
script_dir=$(cd -- "$(dirname -- "$0")" 2>/dev/null && pwd) || exit 0

if [ -n "$CLAUDE_CONFIG_DIR" ]; then
  flag_path="$CLAUDE_CONFIG_DIR/.i-have-adhd-always"
else
  flag_path="$HOME/.claude/.i-have-adhd-always"
  if [ -z "$PLUGIN_ROOT" ] || [ -n "$CLAUDE_PLUGIN_ROOT" ]; then
    case "$script_dir" in
      */plugins/cache/*)
        cache_root="${script_dir%%/plugins/cache/*}"
        if [ -n "$cache_root" ] && [ -f "$cache_root/.i-have-adhd-always" ]; then
          flag_path="$cache_root/.i-have-adhd-always"
        fi
        ;;
    esac
  fi
fi

# Only fire when the user has opted in.
[ -f "$flag_path" ] || exit 0

skill_path="$script_dir/../skills/i-have-adhd/SKILL.md"
[ -f "$skill_path" ] || exit 0

# Strip a leading YAML frontmatter block (--- ... --- at the very top of file).
# An unterminated fence is not frontmatter, so the whole file is kept unless the
# closing delimiter exists (two passes; matches the Node and PowerShell hooks).
# A leading UTF-8 byte order mark is dropped first; LC_ALL=C matches it as bytes.
body=$(LC_ALL=C awk '
  FNR == 1 { sub(/^\357\273\277/, "") }
  NR == FNR {
    if (NR == 1 && $0 ~ /^---[[:space:]]*$/) { in_fm = 1; next }
    if (in_fm && $0 ~ /^---[[:space:]]*$/)   { in_fm = 0; closed = 1 }
    next
  }
  FNR == 1 { strip = closed }
  strip && FNR == 1 && $0 ~ /^---[[:space:]]*$/ { skipping = 1; next }
  skipping && $0 ~ /^---[[:space:]]*$/          { skipping = 0; next }
  !skipping { print }
' "$skill_path" "$skill_path") || exit 0

printf 'ADHD MODE ACTIVE (always-on). The ruleset below applies to every response. "stop adhd mode" turns it off for this session; delete %s to turn always-on off for good.\n\n%s\n' \
  "$flag_path" "$body"
