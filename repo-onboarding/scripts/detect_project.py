#!/usr/bin/env python3
"""Detect high-signal facts about a software repository.

This script is intentionally conservative. It reports evidence that helps an
agent decide what to read next; it does not try to fully understand a codebase.
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from pathlib import Path
from typing import Any


SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "bower_components",
    "dist",
    "build",
    "coverage",
    "target",
    "bin",
    "obj",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    ".parcel-cache",
    "vendor",
}

EXT_LANG = {
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".py": "Python",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".cs": "C#",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".c": "C",
    ".h": "C/C++",
    ".hpp": "C++",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "CSS",
    ".sass": "CSS",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".sql": "SQL",
    ".sh": "Shell",
    ".ps1": "PowerShell",
}

MANIFESTS = [
    "package.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "package-lock.json",
    "bun.lockb",
    "bun.lock",
    "pyproject.toml",
    "requirements.txt",
    "Pipfile",
    "poetry.lock",
    "uv.lock",
    "Cargo.toml",
    "Cargo.lock",
    "go.mod",
    "go.sum",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "gradlew",
    "Makefile",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    ".gitlab-ci.yml",
]

ENTRYPOINT_CANDIDATES = [
    "src/main.tsx",
    "src/main.jsx",
    "src/main.ts",
    "src/main.js",
    "src/index.tsx",
    "src/index.jsx",
    "src/index.ts",
    "src/index.js",
    "src/App.tsx",
    "src/App.jsx",
    "app/page.tsx",
    "app/layout.tsx",
    "pages/index.tsx",
    "pages/index.jsx",
    "main.py",
    "app.py",
    "wsgi.py",
    "asgi.py",
    "src/main.py",
    "cmd/main.go",
    "main.go",
    "src/main.rs",
    "src/lib.rs",
    "Program.cs",
]


def rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def walk_files(root: Path, max_files: int) -> list[Path]:
    files: list[Path] = []
    for current, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".cache")]
        current_path = Path(current)
        for name in names:
            path = current_path / name
            files.append(path)
            if len(files) >= max_files:
                return files
    return files


def read_json(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        return None


def read_text(path: Path, limit: int = 200_000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:limit]
    except OSError:
        return ""


def detect_package_manager(root: Path) -> list[str]:
    checks = [
        ("pnpm", "pnpm-lock.yaml"),
        ("yarn", "yarn.lock"),
        ("npm", "package-lock.json"),
        ("bun", "bun.lockb"),
        ("bun", "bun.lock"),
        ("poetry", "poetry.lock"),
        ("uv", "uv.lock"),
        ("pipenv", "Pipfile"),
        ("pip", "requirements.txt"),
        ("cargo", "Cargo.toml"),
        ("go", "go.mod"),
        ("maven", "pom.xml"),
        ("gradle", "build.gradle"),
        ("gradle", "build.gradle.kts"),
    ]
    found = []
    for manager, filename in checks:
        if (root / filename).exists() and manager not in found:
            found.append(manager)
    if (root / "package.json").exists() and not any(m in found for m in ["pnpm", "yarn", "npm", "bun"]):
        found.append("npm")
    if (root / "pyproject.toml").exists() and not any(m in found for m in ["poetry", "uv"]):
        found.append("python")
    return found


def detect_node(root: Path) -> tuple[list[str], dict[str, str], dict[str, list[str]]]:
    package_json = root / "package.json"
    data = read_json(package_json)
    if not data:
        return [], {}, {}

    scripts = data.get("scripts") if isinstance(data.get("scripts"), dict) else {}
    commands = {}
    manager = detect_package_manager(root)[0] if detect_package_manager(root) else "npm"
    runner = "npm run"
    if manager in {"pnpm", "yarn", "bun"}:
        runner = manager

    for key in ["dev", "start", "build", "test", "lint", "format", "typecheck", "preview"]:
        if key in scripts:
            commands[key] = f"{runner} {key}" if manager != "npm" else f"npm run {key}"
    if "start" in scripts and manager == "npm":
        commands["start"] = "npm start"
    if "test" in scripts and manager == "npm":
        commands["test"] = "npm test"

    deps = {}
    for section in ["dependencies", "devDependencies", "peerDependencies", "optionalDependencies"]:
        values = data.get(section)
        if isinstance(values, dict):
            deps.update(values)

    framework_checks = {
        "next": "Next.js",
        "react": "React",
        "vue": "Vue",
        "svelte": "Svelte",
        "@sveltejs/kit": "SvelteKit",
        "vite": "Vite",
        "astro": "Astro",
        "express": "Express",
        "fastify": "Fastify",
        "nestjs": "NestJS",
        "@nestjs/core": "NestJS",
        "remix": "Remix",
        "@remix-run/react": "Remix",
        "angular": "Angular",
        "@angular/core": "Angular",
        "electron": "Electron",
        "jest": "Jest",
        "vitest": "Vitest",
        "playwright": "Playwright",
        "cypress": "Cypress",
        "tailwindcss": "Tailwind CSS",
    }
    frameworks = []
    for package, framework in framework_checks.items():
        if package in deps and framework not in frameworks:
            frameworks.append(framework)

    details = {
        "package_name": data.get("name"),
        "package_type": data.get("type"),
        "package_scripts": sorted(scripts.keys()),
    }
    return frameworks, commands, {k: v for k, v in details.items() if v}


def detect_python(root: Path) -> tuple[list[str], dict[str, str]]:
    text = "\n".join(
        read_text(root / name)
        for name in ["pyproject.toml", "requirements.txt", "setup.py", "setup.cfg"]
        if (root / name).exists()
    ).lower()
    frameworks = []
    for token, name in [
        ("django", "Django"),
        ("fastapi", "FastAPI"),
        ("flask", "Flask"),
        ("pytest", "pytest"),
        ("sqlalchemy", "SQLAlchemy"),
        ("pydantic", "Pydantic"),
        ("streamlit", "Streamlit"),
        ("jupyter", "Jupyter"),
    ]:
        if token in text and name not in frameworks:
            frameworks.append(name)

    commands = {}
    if "pytest" in text or (root / "pytest.ini").exists():
        commands["test"] = "pytest"
    if (root / "manage.py").exists():
        commands["dev"] = "python manage.py runserver"
    elif "fastapi" in text:
        commands["dev"] = "uvicorn <module>:app --reload"
    elif "flask" in text:
        commands["dev"] = "flask run"
    return frameworks, commands


def detect_frameworks(root: Path) -> tuple[list[str], dict[str, str], dict[str, Any]]:
    frameworks = []
    commands = {}
    details: dict[str, Any] = {}

    node_frameworks, node_commands, node_details = detect_node(root)
    frameworks.extend(node_frameworks)
    commands.update(node_commands)
    details.update(node_details)

    python_frameworks, python_commands = detect_python(root)
    for item in python_frameworks:
        if item not in frameworks:
            frameworks.append(item)
    for key, value in python_commands.items():
        commands.setdefault(key, value)

    if (root / "go.mod").exists():
        commands.setdefault("test", "go test ./...")
        commands.setdefault("build", "go build ./...")
    if (root / "Cargo.toml").exists():
        commands.setdefault("test", "cargo test")
        commands.setdefault("build", "cargo build")
    if (root / "pom.xml").exists():
        commands.setdefault("test", "mvn test")
        commands.setdefault("build", "mvn package")
    if (root / "build.gradle").exists() or (root / "build.gradle.kts").exists():
        commands.setdefault("test", "./gradlew test")
        commands.setdefault("build", "./gradlew build")

    return frameworks, commands, details


def detect_entrypoints(root: Path, files: list[Path]) -> list[str]:
    found = [path for path in ENTRYPOINT_CANDIDATES if (root / path).exists()]

    for path in files:
        if len(found) >= 20:
            break
        name = path.name
        relative = rel(path, root)
        if name in {"main.go", "main.rs", "manage.py"} and relative not in found:
            found.append(relative)
        if relative.startswith("cmd/") and name.endswith(".go") and relative not in found:
            found.append(relative)
    return found


def detect_docs(root: Path, files: list[Path]) -> list[str]:
    docs = []
    for path in files:
        relative = rel(path, root)
        lower = path.name.lower()
        if lower.startswith("readme") or lower.startswith("contributing") or lower in {"architecture.md", "adr.md"}:
            docs.append(relative)
        elif relative.startswith("docs/") and path.suffix.lower() in {".md", ".rst", ".txt"}:
            docs.append(relative)
        if len(docs) >= 20:
            break
    return docs


def detect_ci(root: Path, files: list[Path]) -> list[str]:
    ci = []
    workflows = root / ".github" / "workflows"
    if workflows.exists():
        for path in sorted(workflows.glob("*")):
            if path.is_file():
                ci.append(rel(path, root))
    for name in [".gitlab-ci.yml", "azure-pipelines.yml", "Jenkinsfile", "circle.yml"]:
        if (root / name).exists():
            ci.append(name)
    return ci


def detect_containers(root: Path, files: list[Path]) -> list[str]:
    names = {"Dockerfile", "docker-compose.yml", "docker-compose.yaml", ".dockerignore"}
    return [rel(path, root) for path in files if path.name in names or path.name.startswith("Dockerfile.")]


def detect_key_dirs(root: Path) -> list[str]:
    candidates = [
        "src",
        "app",
        "pages",
        "components",
        "lib",
        "server",
        "api",
        "cmd",
        "internal",
        "pkg",
        "tests",
        "test",
        "__tests__",
        "docs",
        "scripts",
        "migrations",
        "prisma",
        "public",
        "config",
    ]
    return [name for name in candidates if (root / name).is_dir()]


def detect_manifests(root: Path, files: list[Path]) -> list[str]:
    manifest_names = set(MANIFESTS)
    found = [rel(path, root) for path in files if path.name in manifest_names]
    found.extend(rel(path, root) for path in files if path.suffix == ".csproj")
    return sorted(dict.fromkeys(found))


def main() -> int:
    parser = argparse.ArgumentParser(description="Detect repository onboarding facts.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root to inspect")
    parser.add_argument("--max-files", type=int, default=8000, help="Maximum files to scan")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists() or not root.is_dir():
        parser.error(f"not a directory: {root}")

    files = walk_files(root, args.max_files)
    language_counts = Counter(EXT_LANG[path.suffix.lower()] for path in files if path.suffix.lower() in EXT_LANG)
    frameworks, commands, details = detect_frameworks(root)

    result = {
        "root": str(root),
        "scanned_files": len(files),
        "languages": [name for name, _ in language_counts.most_common(10)],
        "language_file_counts": dict(language_counts.most_common(20)),
        "frameworks": frameworks,
        "package_managers": detect_package_manager(root),
        "commands": commands,
        "entrypoints": detect_entrypoints(root, files),
        "manifests": detect_manifests(root, files),
        "ci": detect_ci(root, files),
        "containers": detect_containers(root, files),
        "docs": detect_docs(root, files),
        "key_directories": detect_key_dirs(root),
        "details": details,
        "notes": [
            "Use this as a first-pass map only.",
            "Confirm architecture and commands by reading manifests, docs, CI, entrypoints, and tests.",
        ],
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
