# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

Research stage: there is no product code, build, linter or test suite yet. The repository holds the README, the license and a commit guard. Update this file when the first code lands.

## This repository is public

It is open source (MIT) from day one. Company plans, pricing, paid features and results measured on private code are never committed or mentioned here, including in commit messages, which the guard below does not check.

## Commands

```sh
git config core.hooksPath .githooks   # once per clone: turns the commit guard on
scripts/check-staged.sh               # run the guard by hand on what is staged
```

`.githooks/pre-commit` only calls `scripts/check-staged.sh`. The script reads the staged changes and refuses:

- private paths, such as `.env`, `*.pem`, `*.local.*`, `private/` and `privado/` (`.env.example` is allowed);
- added lines that match known secret formats;
- any term listed in `.git/info/private-terms`, one per line. That file is local to each clone, so the terms themselves are never published.

It never prints the matched secret or term, so that it does not end up in a log. Keep it that way. If it refuses a commit, fix the content instead of using `--no-verify`.

## Intended design

Ntegrity detects when the work of two coding agents passes separately, merges cleanly in Git, and is broken together. None of this is implemented yet:

1. Snapshot each worktree, uncommitted changes included, without touching its files, branch or index.
2. Combine the snapshots in a temporary copy.
3. Run the project's own compiler and tests on A, on B, and on A + B.
4. Report only what fails in A + B and passes in each one alone.

Constraints that shape every decision:

- The verdict comes from running the code, never from a model's opinion.
- Local first: the user's code does not leave their machine.
- What was not checked is reported as "not verified", never as "safe".
- It works beside IDEs, orchestrators and code reviewers, and does not become one.
