# Ntegrity

A personal setup for building software with coding agents, kept only where it
measurably helps.

> **Status: early.** Everything listed below works today and is still being
> measured in daily use.

## What is here

| Path | What it does |
| --- | --- |
| `plugins/ntegrity` | Claude Code plugin: the verification gate and five skills |
| `scripts/usage-report.py` | Totals your local Claude Code token usage, to compare one period with another |
| `scripts/statusline.sh` | Status line with context size and plan limits. Needs `jq` |
| `scripts/check-staged.sh` | Refuses a commit that contains a secret or a private file |

### Install the plugin

```text
/plugin install ntegrity --marketplace diegobarreramilla/ntegrity
```

It needs Git and Python 3, and has only been tested on Linux.

**Verification gate.** When a turn changes code and no passing test, type check,
lint or build ran afterwards, Claude is asked once to run one or to say why none
applies. It compares Git snapshots, so edits made from the shell count too. It
recognizes common commands and reads their output, so it is a reminder, not
proof that the change is correct. It never writes to your repository.

**Skills**, written in Spanish: `descubrir` (is this worth building?),
`especificar` (acceptance criteria), `iniciar` (project base), `construir`
(verified slices) and `lanzar` (release checklist).

**Project base.** `iniciar` picks a stack for each product and adds the same base
to all of them: [mise](https://mise.jdx.dev) tasks (`setup`, `dev`, `check`), a
secret scan before each commit, CI and a short agent guide.

### Measure

```sh
scripts/usage-report.py --since 2026-12-27
```

The report reads the transcripts in `~/.claude/projects` on your machine and
prints totals only.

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
