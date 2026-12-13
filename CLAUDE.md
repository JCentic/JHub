# JHub

A personal, local, Windows-only app with many small tools. The first is a to-do list.

## Read first

- `docs/architecture.md`: stack, module rules, quality standards
- `docs/design.md`: follow it for all UI work (not filled in yet)
- `docs/testing.md`: test, lint and format commands
- `docs/JHub-plan.md` and `docs/ranking-rule-plan.md`: what to build

## Rules

- Follow the docs. Ask before breaking a rule or adding a dependency.
- I run terminal commands. Write them for me to run.
- Commit messages have a summary and a description (two `-m` flags), with no authored-by or co-author line.
- A module never imports another module, and the core never imports a module.
- Tool API addresses start with `/api/v1/`. Only `/api/health` has no version.
- The server listens on `127.0.0.1` only.
