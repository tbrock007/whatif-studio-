#!/usr/bin/env bash
# pushes a finished file to the `videos` branch (videos/<name>) so it can be pulled with plain git
set -euo pipefail
FILE="$1"; NAME=$(basename "$FILE")
URL="https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git"
rm -rf /tmp/vids
if git clone -q --depth 1 --branch videos "$URL" /tmp/vids 2>/dev/null; then :; else
  mkdir /tmp/vids && cd /tmp/vids && git init -q -b videos && git remote add origin "$URL" && cd - >/dev/null
fi
mkdir -p /tmp/vids/videos && cp "$FILE" "/tmp/vids/videos/$NAME"
cd /tmp/vids
git config user.name "studio-bot"; git config user.email "studio-bot@users.noreply.github.com"
git add -A && git commit -qm "video: $NAME" && git push -q origin videos
echo "published videos/$NAME"
