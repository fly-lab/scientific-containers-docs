"""Stage 3 package (files that do not need the DOI) and stage 5 render (files that do), plus checksums."""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
from pathlib import Path

import jinja2

from .common import DOCS, ROOT, load_yaml, sha256_file
from .sh import run

TEMPLATES = ROOT / "templates"


def jenv() -> jinja2.Environment:
    return jinja2.Environment(loader=jinja2.FileSystemLoader(TEMPLATES), autoescape=False, keep_trailing_newline=True, undefined=jinja2.StrictUndefined)


def repo_name(repository: str) -> str:
    return repository.split("/", 1)[1]


def release_dir(base: Path, env: str, line: dict) -> Path:
    return base / "dist" / env / f"{repo_name(line['repository'])}_{line['tag']}"


def context(line: dict, resolved: dict, report: dict | None, project: dict, *, env: str, version_doi: str | None, concept_doi: str | None, archive: dict | None) -> dict:
    site = project["site_url"]
    smoke = (report or {}).get("smoke", {})
    return {
        "line": line, "repository": line["repository"], "tag": line["tag"], "title": line["title"],
        "digest_index": resolved["digest_index"], "platforms": resolved["platforms"],
        "amd64_digest": resolved["platforms"].get("linux/amd64", resolved["digest_index"]),
        "image_id": (report or {}).get("inspect", {}).get("image_id", ""),
        "version_doi": version_doi, "concept_doi": concept_doi, "archive": archive,
        "author": project["authors"][0], "authors": project["authors"], "project": project,
        "year": dt.date.today().year, "date": dt.date.today().isoformat(),
        "site": site, "manual_url": f"{site}images/{line['id']}/manual/",
        "release_url": f"{site}images/{line['id']}/releases/{line['tag']}/",
        "hub_url": f"https://hub.docker.com/r/{line['repository']}/tags?name={line['tag']}",
        "smoke_user": smoke.get("image_user", {}).get("result", "none"),
        "smoke_ro": smoke.get("uid4242_readonly", {}).get("result", "none"),
        "archive_included": line["archive_policy"] == "full", "env": env,
        "bib_key": re.sub(r"[^A-Za-z0-9]+", "_", f"scdoc_{line['id']}_{line.get('version_label', line['tag'])}"),
        "version_label": line.get("version_label", line["tag"]), "doc_revision": line.get("doc_revision"), "supersedes": line.get("supersedes"),
        "doc_revision_reason": line.get("doc_revision_reason", ""),
        "keywords": sorted(set(project.get("keywords_common", []) + line.get("keywords", []))),
    }


def make_archive(line: dict, resolved: dict, rdir: Path) -> dict:
    repo, tag = line["repository"], line["tag"]
    digest = resolved["platforms"].get("linux/amd64", resolved["digest_index"])
    pulled = f"{repo}@{digest}"
    have = run(["docker", "image", "inspect", f"{repo}:{tag}", "--format", "{{.Descriptor.digest}}"], check=False, quiet=True)
    ok_digests = {resolved["digest_index"], digest}
    if have.returncode == 0:
        if have.stdout.strip() not in ok_digests:
            raise RuntimeError(f"local tag {repo}:{tag} points to {have.stdout.strip()}, not to the registry digest; refusing to continue")
    else:
        run(["docker", "tag", pulled, f"{repo}:{tag}"])
    out = rdir / f"{repo_name(repo)}_{tag}.tar.gz"
    run(["bash", "-o", "pipefail", "-c", f"docker image save --platform linux/amd64 {repo}:{tag} | gzip -6 > '{out}'"])
    return {"file": out.name, "sha256": sha256_file(out), "bytes": out.stat().st_size}


def package_static(line: dict, resolved: dict, report: dict, project: dict, rdir: Path, workdir: Path, *, env: str, reuse_archive: dict | None = None) -> dict:
    """Everything that does not mention the DOI."""
    rdir.mkdir(parents=True, exist_ok=True)
    archive = reuse_archive if reuse_archive else (make_archive(line, resolved, rdir) if line["archive_policy"] == "full" else None)
    (rdir / "registry-manifest.json").write_text(resolved["raw"])
    for name in ("software-versions.txt", "THIRD_PARTY_LICENSES.txt", "sbom.spdx.json"):
        if (workdir / name).is_file():
            shutil.copy(workdir / name, rdir / name)
    gpu_files = []
    gdir = ROOT / "catalog" / "gpu-validation" / line["id"]
    if gdir.is_dir():
        for f in sorted(gdir.glob("*.json")):
            r = json.loads(f.read_text())
            if r["registry_digest_linux_amd64"] == resolved["platforms"].get("linux/amd64", resolved["digest_index"]):
                gpu_files.append(r)
    if gpu_files:
        (rdir / "gpu-environment.json").write_text(json.dumps({"schema": "gpu-environment/1", "image": f"{line['repository']}:{line['tag']}", "registry_digest_linux_amd64": gpu_files[0]["registry_digest_linux_amd64"],
                                                                "note": "CUDA runtime is inside the image; NVIDIA driver, GPU and host are listed per tested host. Results on CPU and GPU agree within the stated differences; they are not bitwise identical.",
                                                                "tested_hosts": gpu_files}, indent=2) + "\n")
    bdir = ROOT / "catalog" / "gpu-benchmark" / line["id"]
    if bdir.is_dir() and list(bdir.glob("*.json")):
        bres = [json.loads(f.read_text()) for f in sorted(bdir.glob("*.json"))]
        (rdir / "gpu-benchmark.json").write_text(json.dumps({"schema": "gpu-benchmark/1", "image": f"{line['repository']}:{line['tag']}",
                                                              "note": "Short GROMACS runs for orientation (ns/day, median of 3). Not a ranking; see the GPU validation page for conditions.",
                                                              "hosts": bres,
                                                              "simultaneous_runs": [json.loads(f.read_text()) for f in sorted((ROOT / "catalog" / "gpu-benchmark" / (line["id"] + "-parallel")).glob("*.json"))] if (ROOT / "catalog" / "gpu-benchmark" / (line["id"] + "-parallel")).is_dir() else [],
                                                              "other_series": {d.name[len(line["id"]) + 1:]: [json.loads(f.read_text()) for f in sorted(d.glob("*.json"))] for d in sorted((ROOT / "catalog" / "gpu-benchmark").glob(line["id"] + "-*")) if d.name != line["id"] + "-parallel"},
                                                              "mps_validation": [json.loads(f.read_text()) for f in sorted((ROOT / "catalog" / "gpu-validation" / (line["id"] + "-mps")).glob("*.json"))] if (ROOT / "catalog" / "gpu-validation" / (line["id"] + "-mps")).is_dir() else []}, indent=2) + "\n")
    sm = report["smoke"]
    lines = [f"Smoke test report for {line['repository']}:{line['tag']}", f"date: {dt.date.today().isoformat()}", f"gpu used: {sm['gpu_used']}", ""]
    for k in ("image_user", "uid4242_readonly"):
        lines += [f"== {k}: {sm[k]['result']}", sm[k].get("command", ""), sm[k]["log"], ""]
    lines += [f"vulnerability scan (fixable CRITICAL/HIGH): {report['scan'].get('fixable_critical_high', 'n/a')}  secrets: {report['scan'].get('secrets', 'n/a')}"]
    (rdir / "smoke-test-report.txt").write_text("\n".join(lines))
    ctx = context(line, resolved, report, project, env=env, version_doi=None, concept_doi=None, archive=archive)
    manifest = {
        "title": line["title"], "tag": line["tag"], "repository": line["repository"], "resource_type": "software", "distribution_type": "docker-container",
        "registry_digest_index": resolved["digest_index"], "platform_digests": resolved["platforms"], "image_id_in_archive": ctx["image_id"],
        "immutable_reference": f"{line['repository']}@{ctx['amd64_digest']}", "platform": "linux/amd64", "gpu_required": line["gpu"],
        "programs": line["programs"], "labels": report["inspect"]["labels"], "archive": archive,
        "source_availability": {"build_recipe": "not distributed", "documentation": "public", "executable_image": "public"},
    }
    (rdir / "image-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return {"archive": archive}


def render_doi_files(line: dict, resolved: dict, report: dict, project: dict, rdir: Path, archive: dict | None, *, env: str, version_doi: str, concept_doi: str) -> dict:
    ctx = context(line, resolved, report, project, env=env, version_doi=version_doi, concept_doi=concept_doi, archive=archive)
    e = jenv()
    for tpl, out in (("README-zenodo.md.j2", "README.md"), ("CITATION.cff.j2", "CITATION.cff"), ("CITATION.bib.j2", "CITATION.bib")):
        (rdir / out).write_text(e.get_template(tpl).render(**ctx))
    from . import cite
    # production: the reference block is written into the manual of this repository (committed at publish); sandbox rehearsals never touch the repository
    text = cite.manual_text(line, project, version_doi, concept_doi, int(ctx["year"]))
    if env == "prod":
        cite.update_manual(line, project, version_doi, concept_doi, int(ctx["year"]))
    (rdir / "MANUAL.md").write_text(text, encoding="utf-8")
    from . import pdf
    pdf.render(line, project, rdir, version_doi=version_doi, concept_doi=concept_doi, digest=ctx["amd64_digest"], date=ctx["date"], source_text=text)
    return ctx


def write_sums(rdir: Path, extra: dict | None = None) -> None:
    """SHA256SUMS of every file; `extra` adds files that are not local (the archive inherited from the previous version)."""
    local = {p.name for p in rdir.iterdir() if p.is_file()}
    lines = [f"{sha}  {name}" for name, sha in (extra or {}).items() if name not in local]
    for p in sorted(rdir.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            lines.append(f"{sha256_file(p)}  {p.name}")
    lines.sort(key=lambda l: l.split("  ", 1)[1])
    (rdir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")
