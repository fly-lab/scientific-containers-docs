"""Create manual stubs, release indexes, the images overview and the nav block from catalog/images.yaml. Never overwrites a hand-written manual."""
from __future__ import annotations

import re

from .common import DOCS, ROOT, lines, load_yaml

HEADINGS = [
    "1. What this image is",
    "2. Tags and versions",
    "3. Get the image",
    "4. Quick start",
    "5. What is inside",
    "6. Usage guide",
    "7. Input and output conventions",
    "8. Performance and resources",
    "9. Verification",
    "10. Reproducibility checklist for a paper",
    "11. How to cite",
    "12. Licences and source offer",
    "13. Known limits and troubleshooting",
    "14. Changelog",
]


def manual_stub(line: dict) -> str:
    gpu = "Needs an NVIDIA GPU (`--gpus all`)." if line["gpu"] else "CPU only."
    body = [f"# {line['title']}", "", f"!!! warning \"Draft\"\n    This manual is a stub. Status: not yet written. Repository: `{line['repository']}`; current tag: `{line['tag']}`.", ""]
    for h in HEADINGS:
        body += [f"## {h}", ""]
        if h.startswith("1."):
            body += [f"Programs: {', '.join(p['name'] + ' ' + p['version'] for p in line['programs'])}. {gpu}", ""]
        elif h.startswith("2."):
            body += ["See [release notes](releases/index.md).", ""]
        elif h.startswith("12."):
            body += [f"Components and licences: {line['licences']}.", "", "The build recipe of this image is not distributed. Upstream source locations and checksums are listed here when this manual is completed.", ""]
        else:
            body += ["_To be written._", ""]
    return "\n".join(body)


def releases_index(line: dict) -> str:
    return (f"# Releases of {line['title']}\n\n"
            f"| Tag | Version DOI | Digest | Status |\n| --- | --- | --- | --- |\n"
            f"| `{line['tag']}` | not yet issued | not yet recorded | pending |\n")


def run() -> int:
    ls = lines()
    created = 0
    for line in ls:
        d = DOCS / "images" / line["id"]
        (d / "releases").mkdir(parents=True, exist_ok=True)
        for path, text in ((d / "manual.md", manual_stub(line)), (d / "releases" / "index.md", releases_index(line))):
            if not path.exists():
                path.write_text(text, encoding="utf-8")
                created += 1
    # overview
    rows = ["| Line | Repository : tag | GPU | Manual |", "| --- | --- | --- | --- |"]
    for l in ls:
        rows.append(f"| {l['title']} | `{l['repository']}:{l['tag']}` | {'yes' if l['gpu'] else 'no'} | [manual]({l['id']}/manual.md) |")
    (DOCS / "images" / "README.md").write_text("# Images\n\nOne manual per image line. Release tags are immutable; see [tags and revisions](../concepts/tags-and-revisions.md).\n\n" + "\n".join(rows) + "\n", encoding="utf-8")
    # logos and attribution page
    repos = load_yaml(ROOT / "catalog" / "repositories.yaml")["repositories"]
    rows = ["| Docker Hub repository | Logo | Project | Licence basis | Source |", "| --- | --- | --- | --- | --- |"]
    for name, r in repos.items():
        lg = r.get("logo")
        if lg:
            rows.append(f"| `firesimulations/{name}` | ![{lg['project']}](assets/logos/{lg['file']}){{ width=90 }} | {lg['project']} | {lg['licence']} | <{lg['source']}> |")
    none = [n for n, r in repos.items() if not r.get("logo")]
    (DOCS / "logos.md").write_text(
        "# Logos and attribution\n\nThe logos on the Docker Hub pages of some repositories are the logos of the **upstream programs** inside the images. They are shown only to identify the program; they belong to their projects, and showing them does not imply endorsement by or affiliation with those projects. Names and logos are trademarks or property of their owners. Files were downloaded from the project repositories named below and resized (placed on a white background); no other change was made. The licence stated for each is the licence of the repository that contains the file, unless a separate logo licence is mentioned.\n\n"
        + "\n".join(rows) + "\n\nNo logo is shown for: " + ", ".join(f"`{n}`" for n in none) + " (the project's logo is not available under an open licence that permits this use, or none exists).\n", encoding="utf-8")
    # nav block in mkdocs.yml
    nav = ["  - Images:", "      - Overview: images/README.md"]
    for l in ls:
        nav += [f"      - {l['id']}:", f"          - Manual: images/{l['id']}/manual.md", f"          - Releases: images/{l['id']}/releases/index.md"]
    mk = ROOT / "mkdocs.yml"
    text = mk.read_text(encoding="utf-8")
    block = "  # BEGIN images-nav\n" + "\n".join(nav) + "\n  # END images-nav"
    if "# BEGIN images-nav" in text:
        text = re.sub(r"  # BEGIN images-nav.*?# END images-nav", lambda m: block, text, flags=re.S)
    else:
        text = re.sub(r"  - Images:\n      - Overview: images/README.md", lambda m: block, text)
    mk.write_text(text, encoding="utf-8")
    # catalog table in the root README
    rd = ROOT / "README.md"
    t = rd.read_text(encoding="utf-8")
    tab = ["| Line | Repository : tag | Manual |", "| --- | --- | --- |"]
    for l in ls:
        tab.append(f"| {l['title']} | `{l['repository']}:{l['tag']}` | [manual](docs/images/{l['id']}/manual.md) |")
    t = re.sub(r"<!-- BEGIN catalog -->.*?<!-- END catalog -->", lambda m: "<!-- BEGIN catalog -->\n" + "\n".join(tab) + "\n<!-- END catalog -->", t, flags=re.S)
    rd.write_text(t, encoding="utf-8")
    print(f"stubs: {created} file(s) created")
    return 0
