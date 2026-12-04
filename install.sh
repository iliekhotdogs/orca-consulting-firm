#!/usr/bin/env bash
set -euo pipefail

FORCE=0
for arg in "$@"; do
  case "$arg" in
    --force) FORCE=1 ;;
    -h|--help)
      echo "Usage: ./install.sh [--force]"
      exit 0
      ;;
    *)
      echo "ERROR: Unknown argument: $arg" >&2
      exit 2
      ;;
  esac
done

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$KIT_ROOT/skills/atlas/SKILL.md"
SKILL_DEST="$HOME/.agents/skills/atlas"
BIN_DEST="$HOME/.local/bin"
ATLAS_LINK="$BIN_DEST/atlas"

echo "Installing Orca Consulting Firm v6 from: $KIT_ROOT"

chmod +x "$KIT_ROOT/bin/atlas"

# 1. Install CLI symlink (refuse to overwrite existing file/symlink without --force)
mkdir -p "$BIN_DEST"
if [[ -e "$ATLAS_LINK" || -L "$ATLAS_LINK" ]]; then
  if [[ "$FORCE" -ne 1 ]]; then
    echo "ERROR: $ATLAS_LINK already exists. Re-run with --force to overwrite." >&2
    exit 1
  fi
  rm -f "$ATLAS_LINK"
fi
ln -s "$KIT_ROOT/bin/atlas" "$ATLAS_LINK"
echo "  Linked CLI:      $ATLAS_LINK -> $KIT_ROOT/bin/atlas"

# 2. Copy skill, rules, and bot profiles into ~/.agents/skills/atlas (no clone-path dependency)
rm -rf "$SKILL_DEST/bots" "$SKILL_DEST/templates"
mkdir -p "$SKILL_DEST/bots" "$SKILL_DEST/templates"
cp "$KIT_ROOT/templates/"* "$SKILL_DEST/templates/"
cp "$KIT_ROOT/RULES.md" "$SKILL_DEST/RULES.md"
cp "$KIT_ROOT/models.yaml" "$SKILL_DEST/models.yaml"
cp "$KIT_ROOT/atlas.toml" "$SKILL_DEST/atlas.toml"
cp "$KIT_ROOT/bots/"*.yaml "$SKILL_DEST/bots/"
if [[ -d "$KIT_ROOT/bots/optional" ]]; then
  mkdir -p "$SKILL_DEST/bots/optional"
  cp "$KIT_ROOT/bots/optional/"*.yaml "$SKILL_DEST/bots/optional/"
fi
if [[ -f "$KIT_ROOT/bots/INDEX.md" ]]; then
  cp "$KIT_ROOT/bots/INDEX.md" "$SKILL_DEST/bots/INDEX.md"
fi

# Safely substitute __SKILL_DIR__ without fragile sed delimiter escaping
python3 - "$SKILL_SRC" "$SKILL_DEST/SKILL.md" "$SKILL_DEST" <<'PY'
import sys
from pathlib import Path
src, dst, skill_dir = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
text = src.read_text(encoding="utf-8").replace("__SKILL_DIR__", skill_dir)
dst.write_text(text, encoding="utf-8")
PY
echo "  Installed skill: $SKILL_DEST/SKILL.md (with RULES.md, models.yaml, atlas.toml, bots/, templates/)"

# 3. Check PATH
if [[ ":$PATH:" != *":$BIN_DEST:"* ]]; then
  echo ""
  echo "NOTE: Add $BIN_DEST to your PATH if 'atlas' is not found:"
  echo "  export PATH=\"$BIN_DEST:\$PATH\""
fi

echo ""
echo "Running diagnostics (atlas doctor)..."
"$KIT_ROOT/bin/atlas" doctor

echo ""
echo "Orca Consulting Firm v6 is installed and ready."
