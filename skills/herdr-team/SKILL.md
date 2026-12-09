---
name: herdr-team
description: Start or recover an orchestrator + 2x2 Claude worker team in the Herdr Windows app (hc CLI) for a repo, with worktrees per lane, a machine-wide heavy-job lock, and a shared team protocol. Use when the user asks to start/spin up/boot a team, orchestrator, workers, or a worker grid, or to recover a Herdr space whose agents are gone.
---

# Herdr team

Sets up one lead plus up to 4 worker agents, each in its own git worktree, in a Herdr space with a 2x2 Workers tab. All the mechanics live in `scripts/team.mjs`; the working rules every agent follows live in the generated `TEAM.md`.

## Start a team

1. **Pick the inputs.** Don't ask the user for anything you can derive.
   - `--name`: shown in Herdr, e.g. `MyApp`.
   - `--repo`: the main checkout.
   - `--lanes`: up to 4, split by **file area** so parallel work doesn't conflict (e.g. `api,web,data,tests`, or `perf,bugs,ui,simplify` when the work is cross-cutting). Read the repo first to choose.
   - `--lead self` (default): you are the lead, and the Workers tab joins your current space.
   - `--lead new`: a fresh orchestrator in its own new space, for a second project running alongside. Pass `--brief <file>` with its goal.
   - Optional: `--wt-root` (default `<repo>-wt`), `--base` (default `origin/HEAD`), `--prefix` (terminal name prefix, default from the name), `--model`, `--effort`.
2. **Run it:**
   ```bash
   node <this-skill-dir>/scripts/team.mjs up --name <Name> --repo <path> --lanes a,b,c,d
   ```
   Use this skill's own folder for `<this-skill-dir>`. Set `HC_EXE` if `hc.exe` is not in the Herdr app's default install folder or on PATH.
   It creates missing worktrees (never touches existing ones), writes `<wt-root>/TEAM.md` if absent, spawns the agents and lays out the tab. Every agent gets a fixed session ID, so a later `up` resumes them with their context. Workers get the team protocol path in their system prompt, so it survives compaction.
3. **Fill in TEAM.md's "Project rules"** from CLAUDE.md, AGENTS.md and memory. Keep it to the lines a worker needs: test, typecheck and e2e commands, per-lane ports or DBs, what needs the user.
4. **Write the queue and the first briefs** (`tasks/QUEUE.md`, `tasks/<lane>-<slug>.md`). Send each worker its first task once `team status` shows it idle.
5. **Run the loop** in TEAM.md's Lead section.

## Recover

If a space was deleted or the agents died, run the same `up` command again. Live agents are kept, dead ones are resumed from their sessions, and the layout is rebuilt. When resumed, the workers don't know what happened. Send each one a line saying where it was and what to do next.

## Other commands

- `team.mjs status --wt-root <dir>`: each agent's state, plus who holds the lock.
- `team.mjs down --wt-root <dir>`: kills the team's terminals and removes its tabs. Worktrees and sessions stay. Only run it when the user asks.
- `team.mjs lock run --owner <lane> -- <cmd>`: the heavy-job lock (also `lock status`, and `lock break` after checking that no holder is still running).

## Limits

- **4 workers at most.** The Workers tab is a 2x2 grid, and a fifth agent running builds strains a 32 GB machine. Each team has its own heavy-job lock (`.team.json` "lock", set by `up --lock`), so teams never wait on each other: at most one heavy job per team.
- **Auto mode may block commits by workers.** Workers leave changes uncommitted; the lead commits, if the user's and project's instructions allow it, or hands the user the commands.
- Herdr's tab layout lives in the core doc `herdr-app`, read and written via `hc connect` JSON-RPC (`doc.get` / `doc.set` with `version`). `hc` has no tab commands.
