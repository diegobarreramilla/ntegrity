# Ntegrity

Two coding agents finish their work. Both pass their tests, Git merges them
without a conflict, and the result is broken.

Ntegrity aims to catch that while the agents are still working, and to speak
only when it can prove the breakage.

> **Status: research.** There is nothing to install yet. We are first measuring
> how often this happens in real repositories.

## The idea

```text
Agent A: getUser() now returns null when there is no user
Agent B: adds an endpoint that expects getUser() to throw

A alone: passes    B alone: passes    Git merge: clean    A + B: broken
```

1. Take a snapshot of each worktree without touching its files, branch or index.
2. Combine the snapshots in a temporary copy.
3. Run the project's own compiler and tests on A, on B, and on A + B.
4. Report only what fails in A + B and passes in each one alone.

The verdict comes from running the code, not from a model's opinion.

## Principles

- **Local first.** Your code does not leave your machine.
- **Evidence or silence.** Every warning can be reproduced.
- **Honest limits.** What was not checked is reported as not verified, never as safe.
- **Works with your tools.** It is not an IDE, an orchestrator or a code reviewer.

## Contributing

Run this once after cloning. It stops a commit that contains a secret:

```sh
git config core.hooksPath .githooks
```

## License

[MIT](LICENSE)
