"""docs-check: schemas, forbidden strings, freeze rules, manual/ledger consistency. Exit code 1 on any problem."""
from __future__ import annotations

import fnmatch
import re
import sys

import jsonschema

from .common import CATALOG, DOCS, ROOT, TAG_RE, lines, load_json, load_yaml, sha256_file

# (regex, human name, path globs where it is allowed)
FORBIDDEN = [
    (r"Dockerfile", "recipe file name", ["docs/concepts/licences-and-source.md", "docs/images/*/manual.md", "templates/*", "README.md", "docs/index.md"]),
    (r"docker-bake", "build file name", []),
    (r"fly_md_gromacs|Lablab|lablab", "private project name", []),
    (r"/home/[a-z]", "local path", []),
    (r"\.docs/", "private notes folder", []),
    (r"phase0|PHASE0|artifact_registry", "private registry", []),
    (r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}", "GitHub token", []),
    (r"Bearer\s+[A-Za-z0-9._-]{20,}", "bearer token", []),
    (r"(?i)(zenodo|dockerhub)_?token\s*[:=]\s*\S{12,}", "token assignment", []),
]
SCAN_DIRS = ["docs", "catalog", "templates"]
SCAN_FILES = ["README.md", "mkdocs.yml", "CITATION.cff", "NOTICE.md"]


def _validate(data, schema_name: str, label: str, errors: list[str]):
    schema = load_json(CATALOG / "schema" / schema_name)
    for err in jsonschema.Draft202012Validator(schema).iter_errors(data):
        errors.append(f"{label}: {'/'.join(map(str, err.absolute_path))}: {err.message}")


def check_catalog(errors: list[str]):
    images = load_yaml(CATALOG / "images.yaml")
    _validate(images, "images.schema.json", "catalog/images.yaml", errors)
    _validate(load_yaml(CATALOG / "project.yaml"), "project.schema.json", "catalog/project.yaml", errors)
    ids = [l["id"] for l in images["lines"]]
    if len(ids) != len(set(ids)):
        errors.append("catalog/images.yaml: duplicate line id")
    pairs = [(l["repository"], l["tag"]) for l in images["lines"]]
    if len(pairs) != len(set(pairs)):
        errors.append("catalog/images.yaml: duplicate repository:tag")
    for l in images["lines"]:
        if not TAG_RE.match(l["tag"]):
            errors.append(f"{l['id']}: tag {l['tag']} does not follow the tag grammar")
        if not (DOCS / "images" / l["id"] / "manual.md").is_file():
            errors.append(f"{l['id']}: docs/images/{l['id']}/manual.md is missing")
    for f in sorted((CATALOG / "collections").glob("*.yaml")):
        _validate(load_yaml(f), "collection.schema.json", f"collections/{f.name}", errors)


def check_ledger(errors: list[str]):
    index = load_json(CATALOG / "INDEX.json")
    published = index.get("published", {})
    known = {l["id"] for l in lines()}
    seen = set()
    for f in sorted((CATALOG / "ledger").glob("*/*.yaml")):
        rel = f.relative_to(ROOT).as_posix()
        entry = load_yaml(f)
        _validate(entry, "ledger.schema.json", rel, errors)
        if entry.get("line") not in known:
            errors.append(f"{rel}: unknown line {entry.get('line')}")
        if f"{entry.get('tag')}.yaml" != f.name or entry.get("line") != f.parent.name:
            errors.append(f"{rel}: path does not match line/tag inside the file")
        if entry.get("status") in ("published", "superseded"):
            seen.add(rel)
            rec = published.get(rel)
            if rec is None:
                errors.append(f"{rel}: published but not in catalog/INDEX.json")
                continue
            # freeze rule: only `status` and `superseded_by` may change after publication
            frozen = {k: v for k, v in entry.items() if k not in ("status", "superseded_by")}
            import hashlib, json
            digest = hashlib.sha256(json.dumps(frozen, sort_keys=True, default=str).encode()).hexdigest()
            if rec.get("frozen_sha256") != digest:
                errors.append(f"{rel}: a published ledger entry was changed (frozen fields differ from INDEX.json)")
            note = DOCS / "images" / entry["line"] / "releases" / f"{entry['tag']}.md"
            if not note.is_file():
                errors.append(f"{rel}: release note {note.relative_to(ROOT)} is missing")
            elif rec.get("release_note_sha256") != sha256_file(note):
                errors.append(f"{rel}: release note changed after publication")
    for rel in published:
        if rel not in seen:
            errors.append(f"INDEX.json lists {rel} but the ledger file is missing or not published")


def check_forbidden(errors: list[str]):
    files = [ROOT / f for f in SCAN_FILES if (ROOT / f).is_file()]
    for d in SCAN_DIRS:
        files += [p for p in (ROOT / d).rglob("*") if p.is_file() and p.suffix in {".md", ".yaml", ".yml", ".json", ".j2", ".cff", ".html", ".txt", ".css"}]
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        text = p.read_text(encoding="utf-8", errors="replace")
        for pattern, name, allowed in FORBIDDEN:
            if any(fnmatch.fnmatch(rel, g) for g in allowed):
                continue
            for m in re.finditer(pattern, text):
                line_no = text.count("\n", 0, m.start()) + 1
                errors.append(f"{rel}:{line_no}: forbidden {name}: {m.group(0)[:40]!r}")
                break


def run() -> int:
    errors: list[str] = []
    check_catalog(errors)
    check_ledger(errors)
    check_forbidden(errors)
    for e in errors:
        print("ERROR", e)
    print(f"docs-check: {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(run())
