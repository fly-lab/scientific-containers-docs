"""verify-published: every production ledger entry still resolves (DOI, Docker Hub digest, website pages). Exit 1 on any problem."""
from __future__ import annotations

import requests

from .common import CATALOG, load_yaml


def run() -> int:
    problems = []
    n = 0
    for f in sorted((CATALOG / "ledger").glob("*/*.yaml")):
        e = load_yaml(f)
        if e["zenodo"]["env"] != "prod" or e["status"] not in ("published", "superseded"):
            continue
        n += 1
        doi = e["zenodo"]["version_doi"]
        r = requests.get(f"https://doi.org/{doi}", allow_redirects=True, timeout=60)
        if r.status_code != 200:
            problems.append(f"{e['line']}:{e['tag']}: DOI {doi} -> HTTP {r.status_code}")
        repo, digest = e["repository"], e["digest_index"]
        tok = requests.get("https://auth.docker.io/token", params={"service": "registry.docker.io", "scope": f"repository:{repo}:pull"}, timeout=30).json().get("token", "")
        m = requests.head(f"https://registry-1.docker.io/v2/{repo}/manifests/{digest}", headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"}, timeout=30)
        if m.status_code != 200:
            problems.append(f"{e['line']}:{e['tag']}: digest {digest} not found on Docker Hub (HTTP {m.status_code})")
        site = load_yaml(CATALOG / "project.yaml")["site_url"]
        for path in (e["manual"], e["release_note"]):
            p = requests.get(site + path, timeout=30)
            if p.status_code != 200:
                problems.append(f"{e['line']}:{e['tag']}: {site + path} -> HTTP {p.status_code}")
    for p in problems:
        print("PROBLEM", p)
    print(f"verify-published: {n} release(s) checked, {len(problems)} problem(s)")
    return 1 if problems else 0
