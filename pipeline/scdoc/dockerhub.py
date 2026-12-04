"""Docker Hub overview text: render per repository, show a diff, and (only with --apply) update the description."""
from __future__ import annotations

import difflib
import re
import sys

import requests

from .common import CATALOG, load_yaml, lines
from .doctor import load_env
from .package import jenv, repo_name

HUB = "https://hub.docker.com"
LIMIT_FULL, LIMIT_SHORT = 25000, 100


def ledger_entries() -> dict[str, dict]:
    from .ledger import latest_entries
    raw = [load_yaml(f) for f in sorted((CATALOG / "ledger").glob("*/*.yaml"))]
    raw = [e for e in raw if e["status"] in ("published", "superseded") and e["zenodo"]["env"] == "prod"]
    return {f"{e['repository']}:{e['tag']}": e for e in latest_entries(raw).values()}


def render(repo: str, *, include_pending: bool) -> tuple[str, str, int]:
    """Rows come from the ledger (every published tag of every line in this repository), so older tags stay listed after a newer revision."""
    project = load_yaml(CATALOG / "project.yaml")
    meta = load_yaml(CATALOG / "repositories.yaml")["repositories"][repo_name(repo)]
    site = project["site_url"]
    ls = lines()
    by_id = {l["id"]: l for l in ls}
    order = {l["id"]: i for i, l in enumerate(ls)}
    entries = [e for e in ledger_entries().values() if e["repository"] == repo]
    entries.sort(key=lambda e: (order.get(e["line"], 99), str(e["verified"]["date"]), e["tag"]))
    bib = __import__("scdoc.cite", fromlist=["bibtex"]).bibtex
    apa = project["authors"][0]["name_apa"]
    rows = []
    for e in entries:
        l = by_id[e["line"]]
        year = str(e["verified"]["date"])[:4]
        doi = e["zenodo"]["version_doi"]
        rows.append({
            "tag": e["tag"], "title": l["title"], "manual_url": f"{site}images/{l['id']}/manual/",
            "doi_cell": f"[{doi}](https://doi.org/{doi})", "digest_cell": f"`{e['platforms'].get('linux/amd64', e['digest_index'])}`",
            "gpu": l["gpu"], "full": e.get("licence_policy", l["archive_policy"]) == "full", "note": l.get("policy_note"),
            "bibtex": bib({**l, "tag": e["tag"], "version_label": e.get("version_label", e["tag"])}, project, doi, int(year)),
            "cite": f"{apa} ({year}). {l['title']} (Version {e.get('version_label', e['tag'])}) [Computer software]. Zenodo. https://doi.org/{doi}",
        })
    from .gpudocs import LINES as GPU_LINES, results as gpu_results
    for r in rows:
        r["gpu_info"] = None
    for e in entries:
        if e["line"] in GPU_LINES:
            gr = gpu_results(e["line"])
            if gr:
                m = re.search(r"cuda(\d+(?:\.\d+)*)", e["tag"])
                gpus = ", ".join(f"{x['host']['gpu_name'].replace('NVIDIA ', '').replace('GeForce ', '')} ({x['host']['compute_capability']})" for x in gr)
                drivers = sorted({x["host"]["driver_version"] for x in gr})
                for r in rows:
                    if r["tag"] == e["tag"]:
                        r["gpu_info"] = f"CUDA runtime {m.group(1) if m else 'see manual'} in the image; CPU-vs-GPU comparison run on {gpus}; drivers {', '.join(drivers)}"
                        if e["line"] == "gromacs-cuda":
                            r["gpu_info"] += "; GROMACS speed (ns/day) on the same GPUs is on the GPU validation page"
    if include_pending:
        have = {(e["line"], e["tag"]) for e in entries}
        for l in ls:
            if l["repository"] == repo and (l["id"], l["tag"]) not in have:
                rows.append({"tag": l["tag"], "title": l["title"], "manual_url": f"{site}images/{l['id']}/manual/", "doi_cell": "pending", "digest_cell": "pending",
                             "gpu": l["gpu"], "full": l["archive_policy"] == "full", "note": l.get("policy_note"), "bibtex": None, "cite": None})
    if not rows:
        return "", meta["summary"], 0
    text = jenv().get_template("dockerhub-overview.md.j2").render(
        repository=repo, intro=meta["intro"], site=site, author_apa=project["authors"][0]["name_full"], logo=meta.get("logo"), rows=rows, example_tag=rows[-1]["tag"],
        archive_note=any(r["full"] for r in rows), archive_name=f"{repo_name(repo)}_{rows[-1]['tag']}", gpu_note=any(r["gpu"] for r in rows), notes=[r for r in rows if r["note"]], gpu_infos=[r for r in rows if r.get("gpu_info")], gpu_page=site + "gpu-validation/")
    return text, meta["summary"], len(rows)


def current(repo: str) -> str:
    r = requests.get(f"{HUB}/v2/repositories/{repo}/", timeout=30)
    return r.json().get("full_description") or "" if r.status_code == 200 else ""


def jwt(env: dict) -> str:
    r = requests.post(f"{HUB}/v2/users/login", json={"username": env["DOCKERHUB_USER"], "password": env["DOCKERHUB_TOKEN"]}, timeout=30)
    if r.status_code != 200:
        raise RuntimeError(f"Docker Hub login failed: HTTP {r.status_code}")
    return r.json()["token"]


def run(repo_filter: str | None, *, apply: bool, include_pending: bool) -> int:
    env = load_env()
    repos = sorted({l["repository"] for l in lines()})
    if repo_filter:
        repos = [r for r in repos if r.endswith("/" + repo_filter)]
    token = jwt(env) if apply else None
    bad = 0
    for repo in repos:
        text, short, n = render(repo, include_pending=include_pending)
        if n == 0:
            print(f"{repo}: no published tags yet, skipped")
            continue
        if len(text) > LIMIT_FULL or len(short) > LIMIT_SHORT:
            print(f"{repo}: TOO LONG (full {len(text)}/{LIMIT_FULL}, short {len(short)}/{LIMIT_SHORT})")
            bad += 1
            continue
        old = current(repo)
        if old.strip() == text.strip():
            print(f"{repo}: unchanged")
            continue
        print(f"{repo}: {n} tag(s), {len(text)} characters; {'APPLY' if apply else 'dry run'}")
        if not apply:
            diff = list(difflib.unified_diff(old.splitlines(), text.splitlines(), "current", "new", lineterm="", n=1))
            print("\n".join(diff[:80]) if old else text)
            continue
        r = requests.patch(f"{HUB}/v2/repositories/{repo}/", headers={"Authorization": f"JWT {token}"}, json={"full_description": text, "description": short}, timeout=30)
        if r.status_code != 200:
            print(f"   FAILED: HTTP {r.status_code} {r.text[:200]}")
            bad += 1
        else:
            print("   updated")
    return 1 if bad else 0
