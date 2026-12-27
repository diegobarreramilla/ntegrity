#!/usr/bin/env python3
"""Summarize local Claude Code token usage, to compare one period with another.

Reads the transcripts in ~/.claude/projects. Prints totals only: never prompts,
file names or project names.

    scripts/usage-report.py [--since YYYY-MM-DD] [--until YYYY-MM-DD]

Dates are UTC; --until is exclusive.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

LARGE = 200_000


def read_calls(root, since, until):
    """Return one record per model call; a call spans several transcript lines."""
    calls = {}
    for path in root.rglob("*.jsonl"):
        with path.open(errors="ignore") as lines:
            for line in lines:
                if '"usage"' not in line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                message = entry.get("message") if isinstance(entry, dict) else None
                if not isinstance(message, dict) or not message.get("usage"):
                    continue
                if message.get("model") == "<synthetic>" or not message.get("id"):
                    continue
                day = (entry.get("timestamp") or "")[:10]
                if (since and day < since) or (until and day >= until):
                    continue
                usage = message["usage"]
                context = sum(
                    usage.get(key) or 0
                    for key in (
                        "input_tokens",
                        "cache_read_input_tokens",
                        "cache_creation_input_tokens",
                    )
                )
                output = usage.get("output_tokens") or 0
                old = calls.get(message["id"])
                if old is None or output >= old["output"]:
                    calls[message["id"]] = {
                        "context": context,
                        "output": output,
                        "model": message.get("model") or "unknown",
                        "session": entry.get("sessionId"),
                        "day": day,
                    }
    return list(calls.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--since")
    parser.add_argument("--until")
    parser.add_argument("--root", type=Path, default=Path.home() / ".claude/projects")
    args = parser.parse_args()

    calls = read_calls(args.root, args.since, args.until)
    if not calls:
        print("No calls in this period.")
        return
    total = sum(call["context"] for call in calls)
    large = [call for call in calls if call["context"] >= LARGE]
    sessions = {call["session"] for call in calls}
    days = sorted(call["day"] for call in calls)

    print(f"Period:                {days[0]} to {days[-1]}")
    print(f"Sessions:              {len(sessions)}")
    print(f"Model calls:           {len(calls):,}")
    print(f"Calls per session:     {len(calls) / len(sessions):,.0f}")
    print(f"Context per call:      {total / len(calls):,.0f} tokens")
    print(f"Calls over {LARGE // 1000}k:       {len(large) / len(calls):.0%}")
    print(f"Tokens in those calls: {sum(c['context'] for c in large) / max(total, 1):.0%}")
    print(f"Context tokens:        {total:,}")
    print(f"Output tokens:         {sum(call['output'] for call in calls):,}")
    for model, count in Counter(call["model"] for call in calls).most_common():
        print(f"  {model}: {count / len(calls):.0%} of calls")


if __name__ == "__main__":
    main()
