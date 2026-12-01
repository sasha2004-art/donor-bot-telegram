"""Единая проверка проекта: линтер, формат, безопасность и тесты.

Запуск:  python verify.py
Требования: pip install -r requirements-dev.txt
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

CHECKS = [
    ("ruff check (линтер)", [sys.executable, "-m", "ruff", "check", "."]),
    ("ruff format (формат)", [sys.executable, "-m", "ruff", "format", "--check", "."]),
    (
        "bandit (безопасность)",
        [sys.executable, "-m", "bandit", "-q", "-r", "bot", "main.py", "-ll"],
    ),
    ("pytest (тесты)", [sys.executable, "-m", "pytest", "-q"]),
]


def main() -> int:
    failed: list[str] = []

    for title, command in CHECKS:
        if (
            shutil.which(command[0].replace(sys.executable, "python")) is None
            and command[0] != sys.executable
        ):
            print(f"⊘ {title}: инструмент не установлен, пропуск")
            continue

        print(f"\n▶ {title}")
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode != 0:
            failed.append(title)

    print("\n" + "=" * 60)
    if failed:
        print("❌ Провалены проверки: " + ", ".join(failed))
        return 1

    print("✅ Все проверки пройдены")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
