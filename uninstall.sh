#!/usr/bin/env bash
set -euo pipefail

BIN_LINK="$HOME/.local/bin/atlas"
SKILL_DEST="$HOME/.agents/skills/atlas"

removed=0
if [[ -L "$BIN_LINK" || -e "$BIN_LINK" ]]; then
  rm -f "$BIN_LINK"
  echo "Removed CLI link: $BIN_LINK"
  removed=1
fi

if [[ -d "$SKILL_DEST" ]]; then
  rm -rf "$SKILL_DEST"
  echo "Removed skill dir: $SKILL_DEST"
  removed=1
fi

if [[ "$removed" -eq 0 ]]; then
  echo "Orca Consulting Firm was not installed in $BIN_LINK or $SKILL_DEST."
else
  echo "Orca Consulting Firm uninstalled."
fi
