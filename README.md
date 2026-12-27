# Ntegrity

A personal setup for building software with coding agents, kept only where it
measurably helps.

> **Status: early.** The usage report and the commit guard work today. The rest
> is planned.

## What is here

| Path | What it does |
| --- | --- |
| `scripts/usage-report.py` | Totals your local Claude Code token usage, to compare one period with another |
| `scripts/check-staged.sh` | Refuses a commit that contains a secret or a private file |

```sh
scripts/usage-report.py --since 2026-12-27
```

The report reads the transcripts in `~/.claude/projects` on your machine and
prints totals only. It needs Python 3 and nothing else.

## Planned

- Hooks that format, lint and test what an agent changes.
- Skills to discover, specify, build and launch a product.
- A project template with tests and CI already working.

## Principles

- **Measure, then keep.** What does not improve cost, time or rework is removed.
- **Evidence over claims.** Finished means the checks ran and passed.
- **Small on purpose.** Every instruction and tool costs context.

## Contributing

Run this once after cloning. It stops a commit that contains a secret:

```sh
git config core.hooksPath .githooks
```

## License

[MIT](LICENSE)
