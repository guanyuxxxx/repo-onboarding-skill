# Repository Onboarding

## Snapshot

- Project type: React single-page app
- Main languages: TypeScript, CSS
- Frameworks: React, Vite, Vitest
- Package manager: pnpm
- Entrypoints: `src/main.tsx`, `src/App.tsx`
- Run command: `pnpm dev`
- Test command: `pnpm test`
- Build command: `pnpm build`
- CI: `.github/workflows/ci.yml`

## How To Run

Install dependencies with `pnpm install`, then start the dev server with `pnpm dev`. The build and test commands are defined in `package.json`.

## Architecture Map

- `src/main.tsx` mounts the React app.
- `src/App.tsx` owns the top-level application layout and route wiring.
- `src/components/` contains reusable UI.
- `src/lib/` contains shared client utilities.
- `src/__tests__/` contains Vitest coverage for core behavior.

## Important Files

- `package.json`: scripts, runtime dependencies, and test tooling.
- `vite.config.ts`: Vite and test configuration.
- `src/main.tsx`: browser entrypoint.
- `.github/workflows/ci.yml`: install, test, and build automation.

## Request, Data, Or Execution Flow

Browser startup flows from `src/main.tsx` to `src/App.tsx`, then into route-level components and shared utilities in `src/lib/`.

## Development Workflow

Use `pnpm dev` for local work, `pnpm test` before changes, and `pnpm build` before release. CI appears to run the same checks.

## Risks And Unknowns

- Unknown deployment target.
- No environment variable sample was found.
- API contracts are not obvious from the first-pass scan.

## First Useful Tasks

1. Add or verify `.env.example`.
2. Trace the API client calls under `src/lib/`.
3. Expand tests around the most stateful components.
4. Document deployment assumptions in the README.
