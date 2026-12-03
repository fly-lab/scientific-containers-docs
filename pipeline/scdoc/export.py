"""export: one self-contained JSON and one Markdown file with every image, tag, link, DOI and citation (for copying into other projects)."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from .common import CATALOG, ROOT, lines, load_yaml
from .cite import bibtex

HUB = "https://hub.docker.com"


def collect() -> dict:
    project = load_yaml(CATALOG / "project.yaml")
    repos = load_yaml(CATALOG / "repositories.yaml")["repositories"]
    site = project["site_url"]
    a = project["authors"][0]
    ls = lines()
    from .ledger import latest_entries
    allrec = [load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))]
    allrec = [e for e in allrec if e["zenodo"]["env"] == "prod" and e["status"] in ("published", "superseded")]
    entries = latest_entries(allrec)
    earlier = {}
    for e in allrec:
        earlier.setdefault((e["line"], e["tag"]), []).append(e)
    errata_tags = {"foldseek:10-avx2-r1", "phylo:1.0-r1", "phylo-hmmer:1.0-hmmer-r1"}
    images = []
    for l in ls:
        e = entries.get((l["id"], l["tag"]))
        if not e:
            continue
        repo, tag = l["repository"], l["tag"]
        doi, cdoi = e["zenodo"]["version_doi"], e["zenodo"]["concept_doi"]
        year = int(str(e["verified"]["date"])[:4])
        label = e.get("version_label", tag)
        prev = [{"version_doi": o["zenodo"]["version_doi"], "version_doi_url": "https://doi.org/" + o["zenodo"]["version_doi"], "record_url": f"https://zenodo.org/records/{o['zenodo']['record_id']}", "doc_revision": int(o.get("doc_revision", 1)), "status": o["status"]}
                for o in earlier[(l["id"], tag)] if o is not e]
        amd64 = e["platforms"].get("linux/amd64", e["digest_index"])
        arch = e.get("archive")
        images.append({
            "line_id": l["id"], "title": l["title"], "repository": repo, "tag": tag, "image": f"{repo}:{tag}", "platform": "linux/amd64",
            "gpu_required": l["gpu"], "programs": l["programs"], "licences": l["licences"],
            "licence_note": l.get("policy_note"),
            "docker_hub": {"repository_url": f"{HUB}/r/{repo}", "tag_url": f"{HUB}/r/{repo}/tags?name={tag}",
                           "pull_by_tag": f"docker pull {repo}:{tag}", "pull_by_digest": f"docker pull {repo}@{amd64}",
                           "digest_linux_amd64": amd64, "digest_image_index": e["digest_index"]},
            "zenodo": {"record_id": e["zenodo"]["record_id"], "record_url": f"https://zenodo.org/records/{e['zenodo']['record_id']}",
                       "version_doi": doi, "version_doi_url": f"https://doi.org/{doi}",
                       "concept_doi": cdoi, "concept_doi_url": f"https://doi.org/{cdoi}",
                       "contains_image_archive": bool(arch), "archive": arch, "archive_policy": e.get("licence_policy", l["archive_policy"])},
            "documentation": {"manual_url": f"{site}images/{l['id']}/manual/", "release_note_url": f"{site}images/{l['id']}/releases/{tag}/",
                              "release_note_source": f"docs/images/{l['id']}/releases/{tag}.md"},
            "citation": {"apa": f"{a['name_apa']} ({year}). {l['title']} (Version {label}) [Computer software]. Zenodo. https://doi.org/{doi}",
                         "bibtex": bibtex({**l, "version_label": label}, project, doi, year),
                         "note": "Primary reference = this Zenodo record; cite the original programs as secondary references (see the manual, section 11)."},
            "verification": {"date": str(e["verified"]["date"]), "smoke_test_image_user": e["verified"]["smoke"],
                             "smoke_test_uid4242_readonly": e["verified"].get("smoke_uid4242_readonly"), "scan": e["verified"].get("scan"),
                             "image_id": e.get("image_id")},
            "version_label": label, "documentation_revision": int(e.get("doc_revision", 1)), "earlier_records_of_this_tag": prev,
            "gpu_validation": ([{"gpu": r["host"]["gpu_name"], "compute_capability": r["host"]["compute_capability"], "driver_version": r["host"]["driver_version"], "driver_max_cuda": r["host"]["driver_max_cuda_version"],
                                 "runtime": r["provider"]["runtime"], "provider": r["provider"]["name"], "date": r["collected"][:10], "image_probe": r["image_probe"], "cpu_vs_gpu": r["validation"]}
                                for r in __import__("scdoc.gpudocs", fromlist=["results"]).results(l["id"])] if l["gpu"] else None),
            "ledger_status": e["status"], "known_issue": ("README.md and CITATION.cff inside this Zenodo record show the version DOI on the line 'Concept DOI'; see the errata page" if (f"{l['id']}:{tag}" in errata_tags and not e.get("doc_revision")) else None),
        })
    src = None
    sf = CATALOG / "sources.yaml"
    if sf.exists():
        s = load_yaml(sf)
        src = {"title": s["title"], "record_url": f"https://zenodo.org/records/{s['record_id']}", "version_doi": s["version_doi"],
               "version_doi_url": f"https://doi.org/{s['version_doi']}", "concept_doi": s["concept_doi"],
               "files": [{"file": f["file"], "url": f["url"], "sha256": f["sha256"], "used_in": f["used_in"], "licence": f["licence"]} for f in s["files"]]}
    return {
        "schema": "scientific-containers-registry/1", "generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "maintainer": {"name": a["name_full"], "name_zenodo": a["name_zenodo"], "orcid": f"https://orcid.org/{a['orcid']}", "affiliation": a["affiliation"]},
        "website": site, "docs_repository": f"https://github.com/{project['docs_repo']}", "errata": f"{site}errata/",
        "docker_hub_namespace": project["dockerhub_namespace"],
        "repositories": [{"name": f"{project['dockerhub_namespace']}/{n}", "url": f"{HUB}/r/{project['dockerhub_namespace']}/{n}", "summary": r["summary"], "description": r["intro"]} for n, r in repos.items()],
        "rules": {
            "tag_pattern": "<program version>[-<qualifier>]-r<N>; a published tag never changes; a changed image gets the next -rN",
            "citation": "Cite the version DOI of the tag used (primary). Also cite the original publications of the programs inside (secondary, listed in section 11 of each manual).",
            "reproducibility": "Record tag, registry digest (linux/amd64) and version DOI. Pull by digest for a byte-exact image.",
            "build_recipes": "not distributed; manuals state licences and a source offer",
            "licence_of_documentation": project.get("docs_licence", "CC-BY-4.0"),
        },
        "images": images, "source_companion_record": src,
    }


def markdown(d: dict) -> str:
    m = d["maintainer"]
    out = [f"# Scientific container images: registry of tags, DOIs and citations\n",
           f"Generated {d['generated']} from the release ledger. Maintainer: {m['name']} ({m['orcid']}), {m['affiliation']}.\n",
           f"Website: {d['website']} · Docs repository: {d['docs_repository']} · Errata: {d['errata']}\n",
           "## Rules\n"] + [f"- **{k.replace('_', ' ')}:** {v}" for k, v in d["rules"].items()] + ["", "## All images\n",
           "| Image line | Docker Hub tag | Version DOI | Zenodo record | Manual | Archive on Zenodo |", "| --- | --- | --- | --- | --- | --- |"]
    for i in d["images"]:
        z = i["zenodo"]
        out.append(f"| {i['line_id']} | [`{i['image']}`]({i['docker_hub']['tag_url']}) | [{z['version_doi']}]({z['version_doi_url']}) | [{z['record_id']}]({z['record_url']}) | [manual]({i['documentation']['manual_url']}) | {'yes' if z['contains_image_archive'] else 'no (docs-only)'} |")
    out += ["", "## Docker Hub repositories\n", "| Repository | Summary |", "| --- | --- |"] + [f"| [{r['name']}]({r['url']}) | {r['summary']} |" for r in d["repositories"]]
    out.append("\n## Details per image\n")
    for i in d["images"]:
        z, h, doc, v = i["zenodo"], i["docker_hub"], i["documentation"], i["verification"]
        out += [f"### {i['title']}\n", f"- **Image:** `{i['image']}` ({i['platform']}{', NVIDIA GPU required' if i['gpu_required'] else ', CPU'})",
                f"- **Docker Hub:** repository {h['repository_url']} · tag {h['tag_url']}",
                f"- **Pull:** `{h['pull_by_tag']}` · by digest `{h['pull_by_digest']}`",
                f"- **Digest (linux/amd64):** `{h['digest_linux_amd64']}`; image index `{h['digest_image_index']}`",
                f"- **Zenodo record:** {z['record_url']} · version DOI {z['version_doi_url']} · concept DOI (all versions) {z['concept_doi_url']}",
                f"- **Image archive on Zenodo:** " + (f"yes, `{z['archive']['file']}` ({z['archive']['bytes']} bytes, SHA-256 `{z['archive']['sha256']}`)" if z["archive"] else "no (docs-only record; pull from Docker Hub)"),
                f"- **Manual:** {doc['manual_url']} · **Release note:** {doc['release_note_url']}",
                f"- **Programs:** " + ", ".join(f"{p['name']} {p['version']}" for p in i["programs"]),
                f"- **Licences:** {i['licences']}"]
        if i["licence_note"]:
            out.append(f"- **Licence note:** {i['licence_note']}")
        out += [f"- **Verified:** {v['date']} (smoke test as image user: {v['smoke_test_image_user']}; as uid 4242 on read-only root: {v['smoke_test_uid4242_readonly']}; scan: {v['scan']})"]
        if i["known_issue"]:
            out.append(f"- **Known issue:** {i['known_issue']}")
        out += ["", "Cite (primary reference):", "", "```text", i["citation"]["apa"], "```", "", "```bibtex", i["citation"]["bibtex"], "```", ""]
    s = d["source_companion_record"]
    if s:
        out += ["## Source companion record (unmodified upstream source archives of the GPL/LGPL programs)\n", f"- {s['title']}: {s['record_url']} · DOI {s['version_doi_url']}", "", "| File | Used in | Licence | SHA-256 |", "| --- | --- | --- | --- |"]
        out += [f"| `{f['file']}` | {f['used_in']} | {f['licence']} | `{f['sha256']}` |" for f in s["files"]]
    return "\n".join(out) + "\n"


def run(outdir: str | None) -> int:
    d = collect()
    o = Path(outdir) if outdir else ROOT / "export"
    o.mkdir(parents=True, exist_ok=True)
    (o / "containers.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (o / "containers.md").write_text(markdown(d), encoding="utf-8")
    print(f"export: {len(d['images'])} image(s) written to {o}/containers.json and containers.md")
    return 0
