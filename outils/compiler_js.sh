#!/bin/sh
# Rend le JavaScript compatible avec les vieux navigateurs Windows.
# On modifie toujours static/src/*.js, puis on lance : sh outils/compiler_js.sh
cd "$(dirname "$0")/.." || exit 1
for f in devoir scratch ui installer; do
  npx -y esbuild "static/src/$f.js" --target=es2017 --log-level=warning --outfile="static/$f.js" || exit 1
done
echo "JavaScript compilé (compatible vieux navigateurs)."
