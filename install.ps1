# Data Path Doctor installer (Windows PowerShell).
# Copies the skill into $HOME\.claude\skills\ (global) or .\.claude\skills\
# (project-local). Never overwrites without asking. Never installs deps.
param(
  [ValidateSet("global", "project")]
  [string]$Mode = "global"
)

$ErrorActionPreference = "Stop"
$SkillSrc = Join-Path $PSScriptRoot "skills\data-path-doctor"

if ($Mode -eq "global") {
  $Dest = Join-Path $HOME ".claude\skills\data-path-doctor"
} else {
  $Dest = Join-Path (Get-Location) ".claude\skills\data-path-doctor"
}

if (-not (Test-Path (Join-Path $SkillSrc "SKILL.md"))) {
  Write-Error "SKILL.md not found at $SkillSrc"
  exit 1
}

if (Test-Path $Dest) {
  throw "Existing installation at $Dest; not overwritten. Back it up manually first."
}

New-Item -ItemType Directory -Force -Path (Split-Path $Dest) | Out-Null
Copy-Item -Recurse $SkillSrc $Dest
Write-Host "Installed Data Path Doctor to: $Dest"
Write-Host "Invoke it in Claude Code with: /data-path-doctor"
