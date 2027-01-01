# bash syn.sh sceneN.html : catches name clashes and typos in a second, before opening the browser
sed -n '/<script type="module">/,/<\/script>/p' "$(dirname "$0")/$1" | sed '1s/.*<script type="module">//;$s/<\/script>.*//' > /tmp/_syn.mjs; node --check /tmp/_syn.mjs 2>&1 | grep -E "Error" || echo "syntax ok"
