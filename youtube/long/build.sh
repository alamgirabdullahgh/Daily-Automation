#!/bin/sh
# চালানো (রিপোর মূল থেকে): sh youtube/long/build.sh <kokoro model dir> [--sheet]
set -e
R=$(pwd); W=${WORK:-/tmp/film}
[ -d "$W/node_modules" ] || { cp -r .claude/skills/stick-figure-film/assets/template "$W"; (cd "$W" && npm install --silent); }
cp youtube/long/part1.js "$W/src/scenes/"; cp youtube/long/make.mjs "$W/"; mkdir -p "$W/out"
cd "$W"
python3 "$R/youtube/long/voice.py" "$R/youtube/long/001-brothers/script.md" 2 "$1"; cp out/lines.json lines.json
node make.mjs --sheet
[ "$2" = "--sheet" ] && exit 0
python3 "$R/youtube/long/mix.py" "$R/youtube"
node make.mjs
