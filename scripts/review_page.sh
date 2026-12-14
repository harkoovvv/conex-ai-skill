#!/usr/bin/env bash
# Build or extend the review-page folder for a rendered reel (see references/review.md).
# Usage: bash review_page.sh <full-mix.mp4> <project> <version e.g. v1> [outdir] ["what changed"]
# Adds <outdir>/<id>.mp4 (small proxy, under 30 MB) and puts the version in meta.json, which feeds the
# page's Project and Version pickers. Earlier versions stay. Same outdir + another project name = a second
# project on the same page. Needs the page's current meta.json in <outdir> first (see review.md).
set -euo pipefail
IN="$1"; PROJECT="$2"; VER="$3"; OUT="${4:-out/$PROJECT/review}"; LABEL="${5:-}"
HERE="$(cd "$(dirname "$0")" && pwd)"
[[ "$VER" =~ ^[A-Za-z]+[0-9]+$ ]] || { echo "version must look like v1 or d1, got: $VER" >&2; exit 1; }
mkdir -p "$OUT"
META="$HERE/review_meta.mjs"
ID=$(node "$META" id "$OUT" "$PROJECT" "$VER")
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$IN" | awk -F/ '{printf "%d", ($2?$1/$2:$1)+0.5}')
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
enc() { ffmpeg -y -v error -i "$IN" -vf "scale=-2:1280" -c:v libx264 -preset medium "$@" -pix_fmt yuv420p -g "$FPS" -c:a aac -b:a 128k -movflags +faststart "$OUT/$ID.mp4"; }
enc -crf 24
SIZE=$(wc -c < "$OUT/$ID.mp4")
if [ "$SIZE" -gt 30000000 ]; then
  KBPS=$(awk -v d="$DUR" 'BEGIN{printf "%d", (28*8000/d)-128}')
  enc -b:v "${KBPS}k" -maxrate "${KBPS}k" -bufsize "$((KBPS*2))k"
fi
node "$META" add "$OUT" "$PROJECT" "$VER" "$ID" "$FPS" "$LABEL" "$HERE/../assets/review/index.html"
echo "review page ready: $OUT ($(wc -c < "$OUT/$ID.mp4") bytes, ${FPS} fps, ${DUR}s)"
echo "version id: $ID"
echo "publish: index.html meta.json $ID.mp4"
