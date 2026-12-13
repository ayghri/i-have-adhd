# SessionStart hook fallback for Windows PowerShell. Injects the full
# i-have-adhd ruleset when the user has opted in by creating
# $CLAUDE_CONFIG_DIR/.i-have-adhd-always (default ~/.claude).
# When CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1 strips CLAUDE_CONFIG_DIR, checks the
# parent of \plugins\cache\ before falling back to ~/.claude.
# Never blocks session start: any failure exits 0.

try {
  $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
  if ($env:CLAUDE_CONFIG_DIR) {
    $flagPath = Join-Path $env:CLAUDE_CONFIG_DIR ".i-have-adhd-always"
  } else {
    $flagPath = Join-Path (Join-Path ([Environment]::GetFolderPath("UserProfile")) ".claude") ".i-have-adhd-always"
    if (-not $env:PLUGIN_ROOT -or $env:CLAUDE_PLUGIN_ROOT) {
      $sep = [System.IO.Path]::DirectorySeparatorChar
      $marker = "${sep}plugins${sep}cache${sep}"
      $index = $scriptDir.IndexOf($marker, [System.StringComparison]::OrdinalIgnoreCase)
      if ($index -gt 0) {
        $cacheFlag = Join-Path $scriptDir.Substring(0, $index) ".i-have-adhd-always"
        if (Test-Path -LiteralPath $cacheFlag -PathType Leaf) {
          $flagPath = $cacheFlag
        }
      }
    }
  }

  if (-not (Test-Path -LiteralPath $flagPath -PathType Leaf)) {
    exit 0
  }

  $skillPath = Join-Path $scriptDir "../skills/i-have-adhd/SKILL.md"
  if (-not (Test-Path -LiteralPath $skillPath -PathType Leaf)) {
    exit 0
  }

  $lines = [System.IO.File]::ReadAllLines($skillPath)
  $bodyStart = 0

  if ($lines.Length -gt 0 -and $lines[0] -match '^---\s*$') {
    # Only treat the block as frontmatter when the closing delimiter exists;
    # an unterminated fence is not frontmatter, so keep the whole file.
    for ($i = 1; $i -lt $lines.Length; $i++) {
      if ($lines[$i] -match '^---\s*$') {
        $bodyStart = $i + 1
        break
      }
    }
  }

  $body = if ($bodyStart -lt $lines.Length) {
    [string]::Join([Environment]::NewLine, $lines[$bodyStart..($lines.Length - 1)])
  } else {
    ""
  }

  # Drop trailing newlines so a skill file ending in blank lines produces the
  # same banner as the Node and sh hooks, which both already trim them.
  $body = $body.TrimEnd([char]13, [char]10)

  $banner = 'ADHD MODE ACTIVE (always-on). The ruleset below applies to every response. ' +
    '"stop adhd mode" turns it off for this session; delete '
  $text = $banner + $flagPath + " to turn always-on off for good.`n`n" + $body + "`n"

  # Write UTF-8 bytes straight to stdout. [Console]::Out encodes through the
  # console code page -- IBM437 on a default en-US Windows PowerShell -- which
  # replaces every non-ASCII character in the ruleset with "?" before the
  # agent sees it. The Node and sh hooks both emit UTF-8.
  $bytes = (New-Object System.Text.UTF8Encoding $false).GetBytes($text)
  $stdout = [Console]::OpenStandardOutput()
  $stdout.Write($bytes, 0, $bytes.Length)
  $stdout.Flush()
} catch {
  # Never block session start.
  exit 0
}
