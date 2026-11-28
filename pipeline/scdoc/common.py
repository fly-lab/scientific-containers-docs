"""Paths and loaders shared by all commands."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "catalog"
DOCS = ROOT / "docs"
TAG_RE = re.compile(r"^([a-z][a-z0-9]*[a-z])?[0-9]+(\.[0-9]+)*(-[a-z][a-z0-9.]*)*-r[0-9]+$")


def load_yaml(path: Path):
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lines() -> list[dict]:
    return load_yaml(CATALOG / "images.yaml")["lines"]
