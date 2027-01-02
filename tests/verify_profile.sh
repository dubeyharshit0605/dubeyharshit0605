#!/usr/bin/env bash
# Checks that README.md and its generated artwork are complete and consistent.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

fail() { printf 'FAIL: %s\n' "$1" >&2; exit 1; }

[[ -f README.md ]] || fail "README.md is missing"
for fact in 'Harshit Dubey' 'Software Engineer Intern at Venu AI (YC W21)' 'TaskFlow' 'Open source'; do
  grep -Fq "$fact" README.md || fail "README does not mention: $fact"
done

assets="$(grep -Eo 'assets/[A-Za-z0-9._/-]+' README.md | sort -u)"
[[ -n "$assets" ]] || fail "README uses no local artwork"
while IFS= read -r asset; do
  [[ -f "$asset" ]] || fail "missing asset: $asset"
  xmllint --noout "$asset" 2>/dev/null || fail "invalid XML: $asset"
  case "$asset" in
    *-light.svg) grep -Fq "${asset%-light.svg}-dark.svg" README.md || fail "no dark version of $asset" ;;
  esac
done <<< "$assets"

printf 'PASS: profile README and artwork are complete\n'
