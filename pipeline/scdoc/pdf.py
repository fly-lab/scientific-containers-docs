"""MANUAL.pdf: the manual of one image line rendered as a print-ready PDF (same Markdown source as the website)."""
from __future__ import annotations

import posixpath
import re
from pathlib import Path

import markdown

from .common import DOCS

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; @bottom-center { content: counter(page) " / " counter(pages); font-size: 8pt; color: #666; } }
body { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.5pt; line-height: 1.38; color: #111; }
h1 { font-size: 20pt; margin: 0 0 4mm 0; } h2 { font-size: 13pt; margin: 7mm 0 2mm 0; border-bottom: 0.4pt solid #999; padding-bottom: 1mm; }
h3 { font-size: 11pt; }
code { font-family: "DejaVu Sans Mono", "Liberation Mono", monospace; font-size: 8.3pt; background: #f2f2f2; padding: 0 1pt; }
pre { background: #f5f5f5; border: 0.4pt solid #ccc; padding: 2mm; white-space: pre-wrap; word-break: break-all; page-break-inside: auto; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 2mm 0; font-size: 8.6pt; }
th, td { border: 0.4pt solid #aaa; padding: 1.2mm 1.8mm; vertical-align: top; word-break: break-word; } th { background: #e8e8e8; text-align: left; }
.admonition { border-left: 2pt solid #c80; background: #fff7e6; padding: 1.5mm 3mm; margin: 3mm 0; } .admonition-title { font-weight: bold; margin: 0; }
.cover { border: 0.6pt solid #888; padding: 4mm; margin-bottom: 6mm; font-size: 9pt; } .cover td { border: none; padding: 0.6mm 2mm 0.6mm 0; }
a { color: #0645ad; text-decoration: none; }
"""


def _site_url(site: str, line_id: str, target: str) -> str | None:
    """Turn a relative Markdown link of a manual into a website URL."""
    if re.match(r"^[a-z]+://|^#|^mailto:", target):
        return None
    path, _, frag = target.partition("#")
    if not path.endswith(".md"):
        return None
    full = posixpath.normpath(posixpath.join("images", line_id, path))
    full = full[:-3]
    if full.endswith("/index"):
        full = full[: -len("index")]
    else:
        full += "/"
    return site + full + (("#" + frag) if frag else "")


def _preprocess(md: str, site: str, line_id: str) -> str:
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        m = re.match(r'^=== "(.*)"$', lines[i])
        if m:
            out += [f"**{m.group(1)}**", ""]
            i += 1
            while i < len(lines) and (lines[i].startswith("    ") or lines[i] == ""):
                out.append(lines[i][4:] if lines[i].startswith("    ") else "")
                i += 1
            continue
        out.append(lines[i])
        i += 1
    text = "\n".join(out)

    def fix(mo):
        url = _site_url(site, line_id, mo.group(2))
        return f"[{mo.group(1)}]({url or mo.group(2)})"

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", fix, text)


def render(line: dict, project: dict, rdir: Path, *, version_doi: str, concept_doi: str, digest: str, date: str, source_text: str | None = None) -> Path:
    from weasyprint import HTML
    site = project["site_url"]
    src = source_text if source_text is not None else (DOCS / "images" / line["id"] / "manual.md").read_text(encoding="utf-8")
    body = markdown.markdown(_preprocess(src, site, line["id"]), extensions=["tables", "fenced_code", "admonition", "attr_list", "sane_lists"])
    a = project["authors"][0]
    cover = (f"<table class='cover'><tr><td><b>Image</b></td><td><code>{line['repository']}:{line['tag']}</code></td></tr>"
             f"<tr><td><b>Version DOI</b></td><td>https://doi.org/{version_doi}</td></tr>"
             f"<tr><td><b>Concept DOI</b></td><td>https://doi.org/{concept_doi}</td></tr>"
             f"<tr><td><b>Registry digest (linux/amd64)</b></td><td><code>{digest}</code></td></tr>"
             f"<tr><td><b>Manual (web)</b></td><td>{site}images/{line['id']}/manual/</td></tr>"
             f"<tr><td><b>Author</b></td><td>{a.get('name_full', a['given_names'] + ' ' + a['family_name'])}</td></tr>"
             f"<tr><td><b>Date</b></td><td>{date}</td></tr>"
             f"<tr><td><b>Licence of this text</b></td><td>CC BY 4.0</td></tr></table>")
    # put the cover after the first heading
    body = re.sub(r"(</h1>)", r"\1" + cover.replace("\\", "\\\\"), body, count=1)
    html = f"<html><head><meta charset='utf-8'><title>{line['title']}</title><style>{CSS}</style></head><body>{body}</body></html>"
    out = rdir / "MANUAL.pdf"
    HTML(string=html, base_url=str(DOCS)).write_pdf(str(out))
    return out
