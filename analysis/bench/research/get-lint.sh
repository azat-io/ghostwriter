#!/usr/bin/env bash
# Linux x86_64. Run in an empty scratch directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
test "$(uname -sm)" = "Linux x86_64"
mkdir styles
curl -fsSL https://github.com/vale-cli/vale/releases/download/v3.32.0/vale_3.32.0_Linux_64-bit.tar.gz -o vale.tgz
echo '2ef171fe912ba94b3d0c41460920140484704c78d5fcb21207b7279938124252  vale.tgz' | sha256sum --check -
tar xzf vale.tgz vale
./vale --version
grab_style() {
    local style=$1 sha=$2
    git init -q "$style-src"
    git -C "$style-src" fetch -q --no-tags --depth=1 "https://github.com/vale-cli/$style.git" "$sha"
    test "$(git -C "$style-src" rev-parse FETCH_HEAD)" = "$sha"
    git -C "$style-src" archive "$sha" "$style" | tar -x -C styles
}
grab_style write-good a3c1d6bed09b051960073bccb0c822270a8393ed
grab_style Microsoft 85090e8e628b4a9a4f74bab07303837af52cd155
cp "$here/npm-lock.json" package-lock.json
cp "$here/npm-deps.json" package.json
npm ci --cache .npm --ignore-scripts --no-audit --no-fund
node_modules/.bin/textlint --version
