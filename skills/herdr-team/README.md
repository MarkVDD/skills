# Herdr Team

Start one lead agent plus up to four Claude Code workers in the Herdr Windows app.
Each worker gets its own git worktree (a "lane"), and the Workers tab is laid out
as a 2x2 grid. All agents share a generated `TEAM.md` protocol: report format,
TDD, no `git stash`, and a per-team lock so only one heavy job (build, full test
suite, e2e) runs at a time.

## Install

```sh
npx skills add MarkVDD/skills --skill herdr-team
```

Then, from an agent running inside a Herdr terminal, ask it to start a team for
your repo. See [SKILL.md](SKILL.md) for the agent workflow.

## Requirements

- Windows with the Herdr app; its `hc` CLI is found at
  `%LOCALAPPDATA%/Programs/herdr-core/hc.exe`, on PATH, or via `HC_EXE`.
- Node 18 or newer, git, and the `claude` CLI on PATH.
- A repo with an `origin` remote (or pass `--base`).

## Run the helper directly

```sh
node skills/herdr-team/scripts/team.mjs up --name MyApp --repo C:/code/my-app --lanes api,web,data,tests
node skills/herdr-team/scripts/team.mjs status --wt-root C:/code/my-app-wt
node skills/herdr-team/scripts/team.mjs down --wt-root C:/code/my-app-wt
node skills/herdr-team/scripts/team.mjs lock run --owner api -- npm test
```

`up` is safe to rerun: it keeps live agents, resumes dead ones from their saved
session IDs, and rebuilds the tab layout. `down` kills the team's terminals and
removes its tabs; worktrees and sessions stay.

## Limits

Checked on one Windows machine with the Herdr app. The tab layout is written
through Herdr's internal `herdr-app` document over `hc connect`, which is not a
documented API and may change between Herdr releases. The `lock` subcommand
works anywhere Node runs; `up`, `status` and `down` need Herdr.
