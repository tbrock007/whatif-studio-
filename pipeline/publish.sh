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
git add -A && git commit -qm "video: $NAME"
for i in 1 2 3 4 5 6; do git push -q origin videos && break; [ $i = 6 ] && exit 1; sleep $((i*4)); git fetch -q origin videos; git rebase -q origin/videos || { git rebase --abort; git reset -q --soft origin/videos; git commit -qm "video: $NAME"; }; done
echo "published videos/$NAME"
