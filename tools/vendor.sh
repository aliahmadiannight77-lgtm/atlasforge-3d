#!/bin/sh
# Run at repository root. Rebuild the lazy browser modules in an isolated folder.
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp tools/lib.js tools/zip.js "$tmp/"
npm install --prefix "$tmp" --no-audit --no-fund three@0.180.0 fflate@0.8.4 esbuild@0.28.2
out=dist/assets/vendor
"$tmp/node_modules/.bin/esbuild" "$tmp/lib.js" --format=esm --bundle --minify --outfile="$out/studio.min.js"
"$tmp/node_modules/.bin/esbuild" "$tmp/zip.js" --format=esm --bundle --minify --outfile="$out/zip.min.js"
for name in three fflate; do
 cp "$tmp/node_modules/$name/LICENSE" "$out/$name-LICENSE.txt"
done
sed -i 's/[[:blank:]]*$//' "$out/studio.min.js"
