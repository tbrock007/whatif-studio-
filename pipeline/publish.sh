#!/usr/bin/env bash
# adds a finished file to the `videos` branch (videos/<name>) so it can be pulled with plain git.
# Dec 31 2026: no longer downloads the old videos first (the branch is ~6 GB). it only fetches the file list and writes the new entry
set -euo pipefail
FILE=$(realpath "$1"); NAME=$(basename "$FILE")
URL="${PUBLISH_URL:-https://x-access-token:${GITHUB_TOKEN:-}@github.com/${GITHUB_REPOSITORY:-}.git}"
V=/tmp/vids_lite
if [ ! -d $V ]; then git clone -q --bare --filter=blob:none --depth 1 --branch videos "$URL" $V 2>/dev/null || git init -q --bare $V; git -C $V remote get-url origin >/dev/null 2>&1 || git -C $V remote add origin "$URL"; fi
cd $V; export GIT_INDEX_FILE=$V/idx GIT_AUTHOR_NAME=studio-bot GIT_AUTHOR_EMAIL=studio-bot@users.noreply.github.com GIT_COMMITTER_NAME=studio-bot GIT_COMMITTER_EMAIL=studio-bot@users.noreply.github.com
B=$(git hash-object -w "$FILE")
for i in 1 2 3 4 5 6; do
  P=""; git fetch -q --filter=blob:none --depth 1 origin videos 2>/dev/null && P=$(git rev-parse FETCH_HEAD) || true
  rm -f idx; [ -n "$P" ] && git read-tree "$P"; git update-index --add --cacheinfo "100644,$B,videos/$NAME"
  C=$(git commit-tree "$(git write-tree --missing-ok)" ${P:+-p "$P"} -m "video: $NAME")
  git push -q ${DRY:+--dry-run} origin "$C:refs/heads/videos" && { echo "published videos/$NAME"; exit 0; }; sleep $((i*3))
done
exit 1
