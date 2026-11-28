"""Stage 8/9 for production: write the release note, the releases index, the INDEX.json freeze record, then commit and tag the docs repo."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from . import package as pk
from .common import ROOT, load_json, load_yaml, sha256_file
from .ledger import frozen_digest
from .sh import run


def write_docs(root: Path, line: dict, entry: dict, ctx: dict) -> list[Path]:
    """Render files for one published release into `root` (the docs repo). Returns the changed paths."""
    changed: list[Path] = []
    key = entry.get("version_label", entry["tag"])
    ledger_path = root / "catalog" / "ledger" / line["id"] / f"{key}.yaml"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(yaml.safe_dump(entry, sort_keys=False))
    changed.append(ledger_path)
    note = root / "docs" / "images" / line["id"] / "releases" / f"{key.replace('+', '-')}.md"
    note.write_text(pk.jenv().get_template("release-note.md.j2").render(**ctx))
    changed.append(note)
    # releases index from all ledger entries of the line
    rows = []
    for f in sorted((root / "catalog" / "ledger" / line["id"]).glob("*.yaml")):
        e = load_yaml(f)
        k = e.get("version_label", e["tag"])
        rows.append(f"| [`{k}`]({k.replace('+', '-')}.md) | [{e['zenodo']['version_doi']}](https://doi.org/{e['zenodo']['version_doi']}) | `{e['platforms'].get('linux/amd64', e['digest_index'])[:19]}…` | {e['status']} |")
    idx = root / "docs" / "images" / line["id"] / "releases" / "index.md"
    idx.write_text(f"# Releases of {line['title']}\n\nConcept DOI (all versions): [{entry['zenodo']['concept_doi']}](https://doi.org/{entry['zenodo']['concept_doi']})\n\n| Tag | Version DOI | Digest (linux/amd64) | Status |\n| --- | --- | --- | --- |\n" + "\n".join(rows) + "\n")
    changed.append(idx)
    # the earlier record of this tag becomes "superseded" (only status and superseded_by may change after publication)
    if entry.get("supersedes"):
        for f in sorted((root / "catalog" / "ledger" / line["id"]).glob("*.yaml")):
            old = load_yaml(f)
            if f != ledger_path and old["zenodo"]["version_doi"] == entry["supersedes"] and old["status"] == "published":
                old["status"], old["superseded_by"] = "superseded", entry["zenodo"]["version_doi"]
                f.write_text(yaml.safe_dump(old, sort_keys=False))
                changed.append(f)
    # freeze record
    index_path = root / "catalog" / "INDEX.json"
    index = load_json(index_path)
    rel = ledger_path.relative_to(root).as_posix()
    index["published"][rel] = {"frozen_sha256": frozen_digest(entry), "release_note_sha256": sha256_file(note)}
    index_path.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
    changed.append(index_path)
    changed.append(root / "docs" / "images" / line["id"] / "manual.md")   # carries the primary reference written at render time
    return changed


def commit_and_tag(root: Path, line_id: str, tag: str, doi: str, paths: list[Path], *, push: bool) -> None:
    rels = [p.relative_to(root).as_posix() for p in paths]
    run(["git", "-C", str(root), "add", "--"] + rels)
    run(["git", "-C", str(root), "commit", "-m", f"release({line_id}): {tag} DOI {doi}"])
    run(["git", "-C", str(root), "tag", f"{line_id}/{tag}"])
    if push:
        run(["git", "-C", str(root), "push", "origin", "main", f"refs/tags/{line_id}/{tag}"])
