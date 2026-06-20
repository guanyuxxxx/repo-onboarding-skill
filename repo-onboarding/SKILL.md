---
name: repo-onboarding
description: Analyze unfamiliar software repositories and produce concise onboarding reports. Use when Codex needs to understand a codebase, identify languages, frameworks, package managers, entrypoints, tests, build commands, architecture, important files, development workflow, risks, or first useful tasks for a repository.
---

# Repo Onboarding

Use this skill to turn an unfamiliar repository into a practical engineering onboarding report.

## Workflow

1. Inspect the repository shape with `rg --files` when available. Ignore generated, vendored, dependency, cache, and build output directories.
2. Run `scripts/detect_project.py <repo-root>` when a deterministic first pass would help. Treat its JSON as evidence, not as a substitute for reading high-signal files.
3. Read high-signal files before broad exploration:
   - Package and build manifests: `package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle`, `.csproj`, `Dockerfile`, `docker-compose.yml`
   - Repository docs: `README*`, `CONTRIBUTING*`, `docs/**`
   - CI and automation: `.github/workflows/**`, `.gitlab-ci.yml`, `Makefile`, task runner config
   - App entrypoints, routing, dependency injection, server startup, CLI startup, and representative tests
4. Identify confirmed facts first: languages, frameworks, package manager, run/build/test commands, entrypoints, core directories, CI, and deployment hints.
5. Infer architecture only after reading enough source. Label uncertain claims as `Likely` or `Unknown`.
6. Produce the report using `references/report-format.md`. Keep it concise and oriented toward a developer starting useful work today.

## Evidence Rules

- Cite concrete files and paths for important claims.
- Prefer exact commands from manifests, README, Makefile, or CI over guessed commands.
- Do not paste a full file tree. List only files and directories that explain how the project works.
- Do not run install, build, test, migration, deployment, or network-touching commands unless the user asked for execution or the command is clearly safe and useful.
- If local context conflicts, trust executable configuration and CI over prose docs, but mention the discrepancy.

## Resources

- `scripts/detect_project.py`: scan a repository and print JSON with detected manifests, languages, package managers, commands, entrypoints, CI, containers, docs, and key directories.
- `references/report-format.md`: canonical onboarding report structure and writing rules.
