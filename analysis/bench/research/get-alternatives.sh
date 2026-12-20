#!/usr/bin/env bash
# Run only in an empty scratch directory. No skill installation.
set -euo pipefail
for f in alt1 alt2; do mkdir "$f"; done
grab_skill() {
    local repo=$1 sha=$2 skill=$3 dest=$4
    git init -q "$dest-src"
    git -C "$dest-src" fetch -q --no-tags --depth=1 "https://github.com/$repo.git" "$sha"
    test "$(git -C "$dest-src" rev-parse FETCH_HEAD)" = "$sha"
    git -C "$dest-src" archive "$sha:skills/$skill" | tar -x -C "$dest"
}
grab_skill blader/humanizer 772ddef05eaca885ea74a24eb3ff56c96a200a3b humanizer alt1
grab_skill obra/the-elements-of-style 05fc4f0d2b97b7c042dd9949ad658568e4a1324e writing-clearly-and-concisely alt2
sha256sum --check - <<'SUMS'
c9eeeb780531b412312b4649be974920306daa8676568e1be7ba7fddf33cb5d5  alt1/SKILL.md
1448ea19147b339ce37ae70551b233bb329d6bdfa46f0bf627b43b6133372233  alt2/SKILL.md
d0edf854b5d39e22da68793603830e5bbdddb9266d272007993bcb821ba2799d  alt2/elements-of-style.md
SUMS
