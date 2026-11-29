"""Provision the small set of pinned application requirements when needed."""

import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def installed():
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, version = line.split("==")
        package = name.split("[", 1)[0]
        names = [package]
        if name == "psycopg[binary]":
            names.append("psycopg-binary")
        try:
            if any(metadata.version(n) != version for n in names):
                return False
        except metadata.PackageNotFoundError:
            return False
    return True


if __name__ == "__main__" and not installed():
    subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
