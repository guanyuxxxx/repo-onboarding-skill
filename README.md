# repo-onboarding skill

A Codex skill that turns an unfamiliar repository into a practical architecture map, setup guide, and first-task checklist.

## What it does

- Detects languages, frameworks, package managers, manifests, commands, entrypoints, CI, containers, docs, and key directories.
- Guides Codex to read high-signal files before broad exploration.
- Produces a concise onboarding report for developers taking over a codebase.
- Separates confirmed facts from likely inferences and unknowns.

## Example prompts

```text
Use $repo-onboarding to analyze this repository and produce an onboarding report.
```

```text
Use $repo-onboarding to help me understand how this codebase runs, tests, and deploys.
```

```text
Use $repo-onboarding to map the architecture and suggest my first useful tasks.
```

## Structure

```text
repo-onboarding/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── scripts/
│   └── detect_project.py
└── references/
    └── report-format.md
```

## Install

Copy the `repo-onboarding/` directory into your Codex skills directory:

```bash
cp -R repo-onboarding ~/.codex/skills/
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse .\repo-onboarding $HOME\.codex\skills\
```

## Run the detector directly

```bash
python repo-onboarding/scripts/detect_project.py /path/to/repo
```

The detector prints JSON for Codex to use as a first-pass map. It is intentionally conservative and should be paired with source reading.

## Validate the skill

From this repository, run:

```bash
python /path/to/skill-creator/scripts/quick_validate.py repo-onboarding
```

## Example output

See `examples/sample-output.md`.
