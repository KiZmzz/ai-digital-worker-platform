from __future__ import annotations

import ast
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
REQUIRED = [
    "backend/app/main.py",
    "backend/app/services/workflow.py",
    "backend/app/services/ai_provider.py",
    "backend/alembic/versions/0001_initial.py",
    "frontend/src/main.ts",
    "frontend/src/views/Requirements.vue",
    "docker-compose.yml",
    ".env.example",
]


def check_required_files() -> list[str]:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    return [f"missing required file: {path}" for path in missing]


def check_python_syntax() -> list[str]:
    errors: list[str] = []
    for path in (ROOT / "backend").rglob("*.py"):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append(f"syntax error in {path.relative_to(ROOT)}: {exc}")
    for path in (ROOT / "scripts").rglob("*.py"):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            errors.append(f"syntax error in {path.relative_to(ROOT)}: {exc}")
    return errors


def check_frontend_markers() -> list[str]:
    errors: list[str] = []
    package_json = ROOT / "frontend/package.json"
    text = package_json.read_text(encoding="utf-8")
    for marker in ["vue", "element-plus", "pinia", "vite"]:
        if marker not in text:
            errors.append(f"frontend/package.json missing {marker}")
    return errors


def main() -> int:
    errors = []
    errors.extend(check_required_files())
    errors.extend(check_python_syntax())
    errors.extend(check_frontend_markers())
    if errors:
        print("Static validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Static validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

