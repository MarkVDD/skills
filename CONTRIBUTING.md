# Contributing

Keep each skill useful on its own and focused on a clear task. Its description
should explain when an agent should select it. Put detailed, conditional guidance
in references rather than loading it for every request.

## Layout

```text
skills/<skill-name>/
  SKILL.md          Agent instructions with name and description frontmatter
  README.md         Usage and requirements for people installing the skill
  scripts/          Optional reusable helpers
  references/       Optional supporting instructions
  agents/           Optional agent-specific metadata
```

Create optional directories only when needed. Add the skill to the root README's
index; keep setup instructions and examples in the skill's own documentation.

## Public content

Contribute reusable instructions, examples, and code you have permission to share.
Use generic examples and relative paths. Exclude private conversations, personal
plans, account configuration, credentials, unpublished client work, and generated
artifacts from unrelated tasks. Review the staged diff and file list before sharing.

## Validation

Check YAML frontmatter, relative links, and documented commands. Exercise new or
changed helpers on representative inputs, including relevant failure cases. Use
tests for behavior changes; prose edits need review and applicable format checks.
State the actual scope of validation rather than implying universal compatibility.

Each skill documents its dependencies. The current helper test suite runs from
the repository root:

```sh
python -m unittest discover -s tests -v
```

Do not require a maintainer's private files, installed profiles, or credentials
for automated tests. Keep optional external-tool integration checks separate from
the portable test suite.
