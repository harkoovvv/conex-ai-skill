#!/usr/bin/env bash
# Fetch only OpenMontage's editing + prompting guides (AGPL-3.0, text only, nothing is installed or run).
# Kept outside the skill so they are never uploaded with it. Pinned to the commit that was reviewed.
set -euo pipefail
COMMIT=816c0f8aa4ab23ca1b0363282592a6441a1efd28
OUT="${HOME}/.conex-ai/tools/openmontage-editing"
if [ -f "$OUT/SOURCE.txt" ] && grep -q "$COMMIT" "$OUT/SOURCE.txt"; then echo "already installed: $OUT"; exit 0; fi
TMP="$(mktemp -d)"
cd "$TMP"
git init -q
git remote add origin https://github.com/OpenMontageInc/OpenMontage.git
# paths go through stdin: Git Bash on Windows rewrites arguments that start with /
git sparse-checkout set --no-cone --stdin <<'PATHS'
/LICENSE
/PROMPT_GALLERY.md
/skills/creative/
/skills/core/
/skills/meta/video-reference-analyst.md
/.agents/skills/seedance-2-0/
/.agents/skills/seedance-2-5/
/.agents/skills/gemini-omni/
/.agents/skills/ffmpeg/
/.agents/skills/video-edit/
PATHS
GIT_LFS_SKIP_SMUDGE=1 git fetch -q --depth 1 --filter=blob:none origin "$COMMIT"
GIT_LFS_SKIP_SMUDGE=1 git checkout -q FETCH_HEAD
mkdir -p "$OUT/creative" "$OUT/core" "$OUT/models"
cp LICENSE PROMPT_GALLERY.md skills/meta/video-reference-analyst.md "$OUT/"
cp -r skills/creative/prompting "$OUT/creative/"
for f in video-gen-prompting video-editing video-stitching short-form broll-planning commercial-product-video storytelling typography sound-design cinematic enhancement-strategy scene-detect-usage; do cp "skills/creative/$f.md" "$OUT/creative/"; done
for f in color-grading ffmpeg subtitle-sync; do cp "skills/core/$f.md" "$OUT/core/"; done
for s in seedance-2-0 seedance-2-5 gemini-omni ffmpeg video-edit; do cp -r ".agents/skills/$s" "$OUT/models/"; done
printf 'https://github.com/OpenMontageInc/OpenMontage\nCommit: %s\nLicence: AGPL-3.0 (see LICENSE). Unmodified copies.\n' "$COMMIT" > "$OUT/SOURCE.txt"
echo "installed: $OUT (temp clone left in $TMP)"
