#!/usr/bin/env bash
# Claude Code status line: folder, branch, model, context and plan limits.
input=$(cat)
IFS=$'\x1f' read -r dir model tokens five week < <(jq -r '[
  .workspace.current_dir // .cwd // "",
  .model.display_name // "",
  (.context_window.total_input_tokens // 0),
  (.rate_limits.five_hour.used_percentage // "" | if . == "" then . else floor end),
  (.rate_limits.seven_day.used_percentage // "" | if . == "" then . else floor end)
] | map(tostring) | join("\u001f")' <<<"$input")

branch=$(git -C "$dir" branch --show-current 2>/dev/null)
k=$((tokens / 1000))
color=32 hint=
[ "$k" -ge 80 ] && color=33
[ "$k" -ge 150 ] && color=31 hint=" /clear?"

printf '%s' "${dir##*/}"
[ -n "$branch" ] && printf ' (%s)' "$branch"
printf ' | %s | \033[%sm%sk ctx%s\033[0m' "$model" "$color" "$k" "$hint"
[ -n "$five" ] && printf ' | 5h %s%%' "$five"
[ -n "$week" ] && printf ' | 7d %s%%' "$week"
echo
