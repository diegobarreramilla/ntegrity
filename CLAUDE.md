# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

This repository holds a personal setup for building software with coding agents. It was first created for a different product idea, which was dropped. The README lists what works.

## This repository is public

It is open source (MIT) from day one. Names, code, plans and usage numbers of private projects are never committed or mentioned here, including in commit messages, which the guard below does not check.

## Commands

```sh
git config core.hooksPath .githooks   # once per clone: turns the commit guard on
scripts/check-staged.sh               # run the guard by hand on what is staged
scripts/usage-report.py --since DATE  # total local Claude Code usage
python3 -m unittest discover -s tests # test the gate and the project base
ruff check .                          # lint
claude plugin validate .              # check the plugin manifests
```

`.githooks/pre-commit` only calls `scripts/check-staged.sh`. The script reads the staged changes and refuses:

- private paths, such as `.env`, `*.pem`, `*.local.*`, `private/` and `privado/` (`.env.example` is allowed);
- added lines that match known secret formats;
- any term listed in `.git/info/private-terms`, one per line. That file is local to each clone, so the terms themselves are never published.

It never prints the matched secret or term, so that it does not end up in a log. Keep it that way. If it refuses a commit, fix the content instead of using `--no-verify`.

`scripts/usage-report.py` prints totals only. Keep prompts, file names and project names out of its output.

`plugins/ntegrity/hooks/verify_gate.py` runs in every session, so it must stay fast, never write to the user's repository, and let the turn end on any internal error. The skills are in Spanish; the rest of the repository is in English.

`plugins/ntegrity/skills/iniciar/template/` is copied into new projects by `init.sh`. Files that start with a dot there are stored without it. Keep it independent of any language; the stack is chosen for each product.

## Constraints

- Something stays only if it improves cost, time or rework when measured.
- Every rule, skill and tool costs context in each session, so prefer removing to adding.
- Rules without exceptions go in a hook, not in instructions.
