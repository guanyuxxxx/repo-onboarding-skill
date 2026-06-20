# Repository Onboarding Report Format

Write the report in this order. Omit sections only when they are truly irrelevant.

## Snapshot

- Project type:
- Main languages:
- Frameworks:
- Package manager:
- Entrypoints:
- Run command:
- Test command:
- Build command:
- CI:

## How To Run

List the shortest credible local setup path. Separate confirmed commands from likely commands.

## Architecture Map

Describe the main runtime components and how they relate. Prefer a compact bullet list over a diagram unless the codebase is complex enough to need one.

## Important Files

List only high-signal files and directories. For each item, explain why it matters in one phrase.

## Request, Data, Or Execution Flow

Explain the primary flow for the project type:

- Web app: route -> handler/component -> service/store -> data/API
- API service: request -> router/controller -> service -> persistence/external services
- CLI: command -> parser -> action -> output
- Library: public API -> core modules -> adapters/utilities
- Batch/data project: input -> transform -> output/storage

## Development Workflow

Include testing, linting, formatting, code generation, migrations, fixtures, and release/deploy hints when discovered.

## Risks And Unknowns

Name missing docs, ambiguous commands, stale dependencies, absent tests, hidden services, generated code, environment variables, or deployment assumptions.

## First Useful Tasks

Suggest 3 to 5 concrete starter tasks. Make them actionable and proportional to the repository maturity.

## Writing Rules

- Be brief, concrete, and path-specific.
- Mark uncertain claims with `Likely` or `Unknown`.
- Use exact file paths for evidence.
- Do not copy large file contents.
- Do not include every directory or every dependency.
- Prefer developer-useful observations over generic praise.
