#!/usr/bin/env bash
set -euo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$KIT_ROOT/skills/atlas/SKILL.md"
SKILL_DEST="$HOME/.agents/skills/atlas"
BIN_DEST="$HOME/.local/bin"

echo "Installing Orca Consulting Firm v3 from: $KIT_ROOT"

chmod +x "$KIT_ROOT/bin/atlas"

# 1. Install CLI symlink
mkdir -p "$BIN_DEST"
ln -sf "$KIT_ROOT/bin/atlas" "$BIN_DEST/atlas"
echo "  Linked CLI:   $BIN_DEST/atlas -> $KIT_ROOT/bin/atlas"

# 2. Install Orca/agent skill
mkdir -p "$SKILL_DEST"
sed "s|__KIT_ROOT__|$KIT_ROOT|g" "$SKILL_SRC" > "$SKILL_DEST/SKILL.md"
echo "  Installed skill: $SKILL_DEST/SKILL.md"

# 3. Check PATH
if [[ ":$PATH:" != *":$BIN_DEST:"* ]]; then
  echo ""
  echo "NOTE: Add $BIN_DEST to your PATH if 'atlas' is not found:"
  echo "  export PATH=\"$BIN_DEST:\$PATH\""
fi

echo ""
echo "Running diagnostics (atlas doctor)..."
"$KIT_ROOT/bin/atlas" doctor || {
  echo ""
  echo "Setup files are installed, but 'orca status' could not connect yet."
  echo "Start Orca (or run 'orca open'), then re-run: atlas doctor"
  exit 0
}

echo ""
echo "Orca Consulting Firm v3 is installed and ready."
echo "Try: atlas \"Build me a small tool to compare hackathon ideas.\" --workspace /path/to/workspace"
