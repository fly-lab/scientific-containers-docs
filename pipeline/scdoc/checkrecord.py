"""Stage 9 check: the published Zenodo record matches the ledger (files, md5, DOIs); optionally download and re-hash the archive."""
from __future__ import annotations

import hashlib
import sys

import requests

from .common import ROOT
from .doctor import load_env
from .zenodo import HOSTS


def check(env: str, entry: dict, rdir, *, download_archive: bool = True, max_download: int = 600 * 2**20) -> list[str]:
    problems: list[str] = []
    host = HOSTS[env]
    rid = entry["zenodo"]["record_id"]
    r = requests.get(f"{host}/api/records/{rid}", timeout=60)
    if r.status_code != 200:
        return [f"record {rid} not readable: HTTP {r.status_code}"]
    rec = r.json()
    if rec["doi"] != entry["zenodo"]["version_doi"]:
        problems.append(f"DOI in record {rec['doi']} != ledger {entry['zenodo']['version_doi']}")
    if rec.get("conceptdoi") != entry["zenodo"]["concept_doi"]:
        problems.append("concept DOI differs from ledger")
    remote = {f["key"]: f for f in rec["files"]}
    for p in sorted(rdir.iterdir()):
        if not p.is_file():
            continue
        f = remote.get(p.name)
        if f is None:
            problems.append(f"{p.name}: missing in the record")
            continue
        import hashlib as h
        md5 = h.md5()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                md5.update(chunk)
        if f["checksum"].replace("md5:", "") != md5.hexdigest():
            problems.append(f"{p.name}: checksum differs from the local file")
    arch = entry.get("archive")
    if download_archive and arch:
        f = remote.get(arch["file"])
        if f and f["size"] <= max_download:
            h = hashlib.sha256()
            with requests.get(f["links"]["self"], stream=True, timeout=600) as resp:
                resp.raise_for_status()
                for chunk in resp.iter_content(1 << 20):
                    h.update(chunk)
            if h.hexdigest() != arch["sha256"]:
                problems.append("downloaded archive sha256 differs from the ledger")
        elif f:
            print(f"   (archive {f['size'] >> 20} MB not re-downloaded; use --download-archive to force)")
    return problems
