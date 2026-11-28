#!/usr/bin/env bash
# Data Path Doctor installer (macOS/Linux).
# Copies the skill into ~/.claude/skills/ (global) or ./.claude/skills/
# (project-local). Never overwrites without asking. Never installs deps.
set -euo pipefail

SKILL_SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills/data-path-doctor"
MODE="${1:-global}"

case "$MODE" in
  global) DEST="$HOME/.claude/skills/data-path-doctor" ;;
  project) DEST="./.claude/skills/data-path-doctor" ;;
  *) echo "Usage: ./install.sh [global|project]" >&2; exit 2 ;;
esac

if [ ! -f "$SKILL_SRC/SKILL.md" ]; then
  echo "ERROR: SKILL.md not found at $SKILL_SRC" >&2
  exit 1
fi

if [ -e "$DEST" ] || [ -L "$DEST" ]; then
  echo "Existing installation at $DEST; not overwritten. Back it up manually first." >&2
  exit 1
fi

mkdir -p "$(dirname "$DEST")"
cp -R "$SKILL_SRC" "$DEST"
echo "Installed Data Path Doctor to: $DEST"
echo "Invoke it in Claude Code with: /data-path-doctor"
