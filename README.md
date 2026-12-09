# Skills

A collection of reusable skills for coding agents. Each skill contains focused
instructions and, where useful, supporting scripts and references.

## Available skills

| Skill | Description |
|---|---|
| [printable-design](skills/printable-design/README.md) | Create parametric 3D-printable models with geometry validation and verified slicer exports. |
| [makerworld-listing](skills/makerworld-listing/README.md) | Prepare concise listing copy and a compact download page for an existing 3MF. |
| [herdr-team](skills/herdr-team/README.md) | Run a lead plus up to four Claude Code workers in the Herdr Windows app, one git worktree per lane. |

## Install

Install an individual skill:

```sh
npx skills add MarkVDD/skills --skill printable-design
```

Choose your agent in the installer, or specify one with `--agent codex`.

Browse the skills available in this repository:

```sh
npx skills add MarkVDD/skills --list
```

Each skill's documentation explains its usage, requirements, and limitations.

## Contributing

New skills belong in `skills/<skill-name>/`. See [CONTRIBUTING.md](CONTRIBUTING.md)
for the layout and validation guidelines.

## License

[MIT](LICENSE).
