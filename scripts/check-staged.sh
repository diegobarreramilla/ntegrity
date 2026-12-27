#!/usr/bin/env bash
# Refuses a commit that stages a secret or a private file.
# Extra words to refuse, one per line, go in <git dir>/info/private-terms,
# which Git never uploads.
set -euo pipefail

fail=0
files=$(git diff --cached --name-only --diff-filter=ACMR)
[ -z "$files" ] && exit 0

bad_paths=$(grep -iE '(^|/)(\.env(\..+)?|private|privado)(/|$)|\.(pem|key|p12)$|\.local\.' <<<"$files" | grep -vE '(^|/)\.env\.example$' || true)
if [ -n "$bad_paths" ]; then
  echo "Private files are staged:" >&2
  echo "$bad_paths" >&2
  fail=1
fi

added=$(git diff --cached --no-color --no-ext-diff --text -U0 --diff-filter=ACMR | grep -aE '^\+' | grep -avE '^\+\+\+ ' || true)
secrets='-----BEGIN [A-Z ]*PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9_-]{24,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|(postgres(ql)?|mysql)://[^:/[:space:]]+:[^@[:space:]]+@'
# The content itself is never printed, so a secret does not reach a log.
if grep -aqE -e "$secrets" <<<"$added"; then
  echo "Something that looks like a secret is staged." >&2
  fail=1
fi

terms="$(git rev-parse --git-common-dir)/info/private-terms"
if [ -s "$terms" ] && printf '%s\n%s\n' "$files" "$added" | grep -aqiF -f <(grep -v '^[[:space:]]*$' "$terms"); then
  echo "A term from your local private list is staged." >&2
  fail=1
fi

exit "$fail"
