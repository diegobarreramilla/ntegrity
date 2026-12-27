#!/usr/bin/env bash
# Copies the shared project base into a folder. Never overwrites a file.
set -euo pipefail

target=${1:?usage: init.sh <folder>}
template=$(cd "$(dirname "${BASH_SOURCE[0]}")/template" && pwd)
mkdir -p "$target"
target=$(cd "$target" && pwd)

while IFS= read -r -d '' file; do
  path=${file#"$template"/}
  # Stored without the dot, so that they do not act on this repository.
  case $path in git*) path=.$path ;; esac
  if [ -e "$target/$path" ] || [ -L "$target/$path" ]; then
    echo "exists   $path"
  else
    mkdir -p "$(dirname "$target/$path")"
    cp -p "$file" "$target/$path"
    echo "created  $path"
  fi
done < <(find "$template" -type f -print0 | sort -z)

if [ "$(git -C "$target" rev-parse --show-toplevel 2>/dev/null)" != "$target" ]; then
  if git -C "$target" rev-parse --git-dir >/dev/null 2>&1; then
    echo "skipped  Git hooks: this folder is inside another repository"
    exit 0
  fi
  git -C "$target" init -q -b main
  echo "created  Git repository"
fi
hooks=$(git -C "$target" config core.hooksPath || true)
default_hook=$(git -C "$target" rev-parse --path-format=absolute --git-path hooks/pre-commit)
if [ "$hooks" = .githooks ]; then
  echo "exists   Git hooks"
elif [ -n "$hooks" ] || [ -e "$default_hook" ]; then
  echo "skipped  Git hooks: this repository already has its own"
else
  git -C "$target" config core.hooksPath .githooks
  echo "enabled  Git hooks"
fi
