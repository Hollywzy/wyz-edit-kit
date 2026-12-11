#!/bin/bash
# wyz-edit-kit installer (Mac / Linux).
#   bash install.sh               install everything
#   bash install.sh --no-remotion skip the Remotion skills (downloaded from Remotion's own repo)
# Skills with the same name are backed up first to ~/.claude/skills-backup/<date>; nothing is lost.
# Your brand kits and any sounds you added to the SFX library are never overwritten.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="$HOME/.claude"
DST="$CLAUDE/skills"
BK="$CLAUDE/skills-backup/$(date +%Y%m%d-%H%M%S)"
KIT="$CLAUDE/motion-kit"
WITH_REMOTION=1
[ "$1" = "--no-remotion" ] && WITH_REMOTION=0

echo "== Skills"
mkdir -p "$DST"
for s in "$DIR"/skills/*/; do
  name=$(basename "$s")
  if [ -d "$DST/$name" ]; then mkdir -p "$BK"; mv "$DST/$name" "$BK/$name"; fi
  cp -R "$s" "$DST/$name"; echo "  installed /$name"
done
[ -d "$BK" ] && echo "  (your previous versions were saved in $BK)"

echo "== Brand kits"
mkdir -p "$KIT/brands"
[ -f "$KIT/brands/README.md" ] || cp "$DIR/motion-kit/brands/README.md" "$KIT/brands/"
[ -d "$KIT/brands/_template" ] || cp -R "$DIR/motion-kit/brands/_template" "$KIT/brands/"
echo "  $KIT/brands (copy _template to a new folder per brand)"

echo "== SFX library"
SFX="$KIT/sfx"
mkdir -p "$SFX/sfx_openverse/hits" "$SFX/sfx_openverse/raw" "$SFX/scripts"
cp -n "$DIR"/motion-kit/sfx/sfx_openverse/hits/* "$SFX/sfx_openverse/hits/" 2>/dev/null || true
cp -n "$DIR"/motion-kit/sfx/sfx_openverse/raw/* "$SFX/sfx_openverse/raw/" 2>/dev/null || true
cp "$DIR/motion-kit/sfx/scripts/sfx_tools.py" "$SFX/scripts/"
cp "$DIR/motion-kit/sfx/README.md" "$SFX/"
if [ -f "$SFX/sfx_openverse/licenses.json" ] && command -v python3 >/dev/null; then
  python3 - "$DIR/motion-kit/sfx/sfx_openverse/licenses.json" "$SFX/sfx_openverse/licenses.json" <<'PY'
import json, sys
new, mine = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
have = {x["name"] for x in mine}
json.dump(mine + [x for x in new if x["name"] not in have], open(sys.argv[2], "w", encoding="utf-8"), indent=1)
PY
else
  cp "$DIR/motion-kit/sfx/sfx_openverse/licenses.json" "$SFX/sfx_openverse/"
fi
echo "  $SFX ($(ls "$SFX/sfx_openverse/hits" | wc -l | tr -d ' ') sounds)"

if [ $WITH_REMOTION = 1 ]; then
  echo "== Remotion skills (from github.com/remotion-dev/skills)"
  if command -v npx >/dev/null; then
    npx --yes skills add remotion-dev/skills -g -a claude-code -y >/dev/null 2>&1 \
      && echo "  installed the Remotion skills" \
      || echo "  could not install them now; later run:  npx skills add remotion-dev/skills -g -a claude-code"
  else
    echo "  skipped: needs Node.js. After installing Node, run:  npx skills add remotion-dev/skills -g -a claude-code"
  fi
fi

echo ""
echo "== Checking your computer"
missing=0
command -v node >/dev/null || { echo "  Missing: Node.js 22+  ->  nodejs.org (LTS), or: brew install node"; missing=1; }
command -v ffmpeg >/dev/null || ls /opt/homebrew/opt/ffmpeg-full/bin/ffmpeg >/dev/null 2>&1 \
  || { echo "  Missing: FFmpeg  ->  Mac: brew install ffmpeg-full   Linux: sudo apt install ffmpeg"; missing=1; }
python3 -c "import PIL, numpy" 2>/dev/null || { echo "  Missing: Python packages  ->  python3 -m pip install pillow numpy"; missing=1; }
python3 -c "import faster_whisper" 2>/dev/null || echo "  For /clip: python3 -m pip install faster-whisper"
command -v yt-dlp >/dev/null || echo "  For /clip with links or live streams: brew install yt-dlp  (or: python3 -m pip install yt-dlp)"
[ $missing = 0 ] && echo "  Everything needed for editing is here."
echo ""
echo "Done. Close and reopen Claude Code, then type:  /wyz"
echo "Check it all works: double-click '2. Self-test (Mac).command' (or run: python3 selftest.py)"
