"""The primary reference of every manual: the Zenodo record of the container image itself (the programs inside are cited second)."""
from __future__ import annotations

import re
from pathlib import Path

from .common import CATALOG, DOCS, ROOT, lines, load_yaml

BEGIN, END = "<!-- BEGIN cite -->", "<!-- END cite -->"


def bibtex(line: dict, project: dict, version_doi: str, year: int) -> str:
    a = project["authors"][0]
    ver = line.get("version_label", line["tag"])
    key = re.sub(r"[^A-Za-z0-9]+", "_", f"scdoc_{line['id']}_{ver}")
    return (f"@software{{{key},\n  author    = {{{a['name_zenodo']}}},\n  title     = {{{line['title']}}},\n  version   = {{{ver}}},\n"
            f"  year      = {{{year}}},\n  publisher = {{Zenodo}},\n  doi       = {{{version_doi}}},\n  url       = {{https://doi.org/{version_doi}}}\n}}")


def block(line: dict, project: dict, version_doi: str | None, concept_doi: str | None, year: int) -> str:
    a = project["authors"][0]
    if not version_doi:
        return ("**Primary reference: this container image.** Cite the Zenodo record of the exact tag you used; its DOI is in the [release notes](releases/index.md).")
    ver = line.get("version_label", line["tag"])
    key = re.sub(r"[^A-Za-z0-9]+", "_", f"scdoc_{line['id']}_{ver}")
    return (
        "**Primary reference: this container image.** If you use this image, cite its Zenodo record (the version DOI of the tag you used):\n\n"
        f"> {a['name_apa']} ({year}). *{line['title']}* (Version {ver}) [Computer software]. Zenodo. https://doi.org/{version_doi}\n\n"
        "```bibtex\n"
        f"@software{{{key},\n"
        f"  author    = {{{a['name_zenodo']}}},\n"
        f"  title     = {{{line['title']}}},\n"
        f"  version   = {{{ver}}},\n"
        f"  year      = {{{year}}},\n"
        "  publisher = {Zenodo},\n"
        f"  doi       = {{{version_doi}}},\n"
        f"  url       = {{https://doi.org/{version_doi}}}\n"
        "}\n```\n\n"
        f"All versions of this image line: concept DOI [{concept_doi}](https://doi.org/{concept_doi}). Each Zenodo record also contains `CITATION.cff` and `CITATION.bib`; the [release notes](releases/index.md) list every tag."
    )


def ensure_markers(text: str) -> str:
    """Make section 11 start with the marker block, followed by the secondary references."""
    if BEGIN in text:
        return text
    m = re.search(r"(## 11\. How to cite\n\n)(.*?)(\n\n)", text, re.S)
    if not m:
        raise ValueError("no section 11")
    sec = (m.group(1) + f"{BEGIN}\n{END}\n\n"
           "**Secondary references: the programs inside this image.** Please also cite the original publications of the programs you used" + (":" if not m.group(2).rstrip().endswith("example:") else ", for example:") + "\n\n")
    return text[:m.start()] + sec + text[m.end():]


def manual_text(line: dict, project: dict, version_doi: str | None, concept_doi: str | None, year: int, root: Path = ROOT) -> str:
    path = root / "docs" / "images" / line["id"] / "manual.md"
    text = ensure_markers(path.read_text(encoding="utf-8"))
    new = f"{BEGIN}\n{block(line, project, version_doi, concept_doi, year)}\n{END}"
    return re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda m: new, text, flags=re.S)


def update_manual(line: dict, project: dict, version_doi: str | None, concept_doi: str | None, year: int, root: Path = ROOT) -> Path:
    path = root / "docs" / "images" / line["id"] / "manual.md"
    path.write_text(manual_text(line, project, version_doi, concept_doi, year, root), encoding="utf-8")
    return path


def run() -> int:
    """Fill the reference block of every manual from the production ledger (newest documentation revision of the current tag)."""
    from .ledger import latest_entries
    project = load_yaml(CATALOG / "project.yaml")
    entries = latest_entries([load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))])
    n = 0
    for line in lines():
        e = entries.get((line["id"], line["tag"]))
        if e:
            l2 = {**line, "version_label": e.get("version_label", line["tag"])}
            update_manual(l2, project, e["zenodo"]["version_doi"], e["zenodo"]["concept_doi"], int(str(e["verified"]["date"])[:4]))
        else:
            update_manual(line, project, None, None, 0)
        n += 1
    print(f"cite: {n} manual(s) updated")
    return 0
