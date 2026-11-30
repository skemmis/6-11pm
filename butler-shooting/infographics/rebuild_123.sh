#!/bin/sh
# Rebuild pieces 1-3 from the 3D thread's results and the video thread's track, in dependency order.
# Usage: sh rebuild_123.sh [STAGE_DIR]. With STAGE_DIR, also copies each page's files into STAGE_DIR/pub1..pub3
# (the folders the Artifact tool publishes from); the speech videos and .glb.txt models must already be there.
set -e
cd "$(dirname "$0")"
(cd 02-speech && python3 prep.py)
(cd 03-fire-while-turning && python3 prep.py)
(cd 01-ear-shot && python3 build.py)
if [ -n "$1" ]; then
  cp 01-ear-shot/index.html "$1/pub1/"
  cp 02-speech/index.html 02-speech/data.json "$1/pub2/"
  cp 03-fire-while-turning/index.html 03-fire-while-turning/data.json "$1/pub3/"
  rm -rf "$1/pub3/maps" && cp -r 03-fire-while-turning/maps "$1/pub3/maps"
  echo "staged in $1"
fi
