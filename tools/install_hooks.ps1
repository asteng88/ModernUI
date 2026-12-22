<#
.SYNOPSIS
    Installs the ModernUI git pre-commit hook to keep spec/, ModernTtk, and ModernRust in sync.
#>

$ErrorActionPreference = "Stop"
$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$HooksDir = Join-Path $RepoRoot ".git\hooks"
$HookPath = Join-Path $HooksDir "pre-commit"

New-Item -ItemType Directory -Path $HooksDir -Force | Out-Null

$HookScript = @'
#!/bin/sh
# ModernUI pre-commit hook — auto-syncs spec/ & shared docs into both packages.
set -e

PY=""
for cand in python python3; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "import sys" >/dev/null 2>&1; then
        PY="$cand"
        break
    fi
done

if [ -z "$PY" ]; then
    echo "ModernUI pre-commit: working Python not found, skipping sync hook." >&2
    exit 0
fi

# Check if any spec/ or shared docs files are staged
if git diff --cached --name-only | grep -qE '^(spec/|docs/HOW_TO_ICONS\.md$)'; then
    echo "ModernUI pre-commit: spec/ or docs/ changed — running tools/sync.py..."
    "$PY" tools/sync.py
    git add \
        packages/modernttk/modernttk/_themes_gen.py \
        packages/modernttk/modernttk/_icon_atlas.bin \
        packages/modernttk/modernttk/_icon_atlas.sha256 \
        packages/modernttk/HOW_TO_ICONS.md \
        packages/modernrust/src/themes_gen.rs \
        packages/modernrust/assets/icons \
        packages/modernrust/HOW_TO_ICONS.md
fi

"$PY" tools/check_parity.py
'@

# Always write LF line endings so Git Bash / WSL2 execute the hook cleanly
$LfContent = ($HookScript -replace "`r`n", "`n").TrimEnd("`n") + "`n"
[System.IO.File]::WriteAllText($HookPath, $LfContent, (New-Object System.Text.UTF8Encoding($false)))

Write-Host "Installed pre-commit hook at $HookPath (LF line endings)." -ForegroundColor Green
