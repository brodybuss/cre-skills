# Contributing

Ideas, corrections and new skills are welcome.

## Reporting a problem

Open an issue and include:

- which skill, and what you asked it to do
- what you expected and what happened instead
- the property type and deal size, if it matters (never post a real OM, rent roll or anything confidential)

## Proposing a change

1. Fork the repository and create a branch.
2. Edit the skill in `skills/<skill-name>/SKILL.md`. Keep the frontmatter `name` equal to the folder name.
3. If you change a scoring threshold or a formula, say why in the pull request and update `examples/` if the sample numbers move.
4. Add a line to `CHANGELOG.md`.
5. Open a pull request. The check that runs on it confirms the JSON files parse and every skill has a name and description.

## Ground rules

- Use made-up properties in examples. No real deals, clients, tenants or people.
- A skill must never invent market data. If a number cannot be sourced, the skill should say so.
- Plain language over jargon, and the standard CRE terms (NOI, cap rate, DSCR, WALT) written the standard way.
