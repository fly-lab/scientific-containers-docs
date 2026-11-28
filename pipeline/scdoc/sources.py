"""Source companion record: the exact upstream source archives of the GPL/LGPL programs built into the GROMACS, CP2K and QM/MM images."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import tarfile
from pathlib import Path

import requests
import yaml

from .common import CATALOG, ROOT, load_yaml
from .doctor import load_env
from .zenodo import Zenodo

# (file name, url, sha256 or None = taken from the CP2K toolchain scripts, used in, licence)
SOURCES = [
    ("gromacs-2026.4.tar.gz", "https://ftp.gromacs.org/gromacs/gromacs-2026.4.tar.gz", "58eda60979b124fcf9dff8b1b63cedfbc72fdb36d99e921dc1bdc310571098b6", "gromacs-cpu, gromacs-cuda, gmxapi, gromacs-cp2k", "LGPL-2.1-or-later"),
    ("fftw-3.3.11.tar.gz", "https://www.fftw.org/fftw-3.3.11.tar.gz", "5630c24cdeb33b131612f7eb4b1a9934234754f9f388ff8617458d0be6f239a1", "gromacs-cpu, gromacs-cuda", "GPL-2.0-or-later"),
    ("openmpi-5.0.11.tar.bz2", "https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-5.0.11.tar.bz2", "e668a3c4acd50c41dc204c8a6dd98a611e0f26af89cf677577fa9be8a2698003", "gromacs-cpu, gromacs-cuda", "BSD-3-Clause"),
    ("cp2k-2026.2.tar.bz2", "https://github.com/cp2k/cp2k/releases/download/v2026.2/cp2k-2026.2.tar.bz2", "f9bd86f580f57a53a0768c0045d1417f9f9a1d66d851ed7f662f496200043373", "cp2k, gromacs-cp2k", "GPL-2.0-or-later"),
    ("openmpi-5.0.10.tar.bz2", "https://download.open-mpi.org/release/open-mpi/v5.0/openmpi-5.0.10.tar.bz2", None, "cp2k, gromacs-cp2k (installed by the CP2K toolchain)", "BSD-3-Clause"),
]


def download(url: str, dest: Path) -> None:
    with requests.get(url, stream=True, timeout=600, allow_redirects=True) as r:
        r.raise_for_status()
        with open(dest, "wb") as fh:
            for chunk in r.iter_content(1 << 20):
                fh.write(chunk)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def toolchain_sha(cp2k_tar: Path, pattern: str) -> str | None:
    """Find the SHA-256 that CP2K's own toolchain script records for a dependency (e.g. openmpi-5.0.10)."""
    with tarfile.open(cp2k_tar) as t:
        for m in t.getmembers():
            if m.isfile() and m.name.endswith("install_openmpi.sh"):
                txt = t.extractfile(m).read().decode("utf-8", "replace")
                ver = re.search(r'openmpi_ver="([^"]+)"', txt)
                hit = re.search(r'openmpi_sha256="([0-9a-f]{64})"', txt)
                if ver and ver.group(1) == pattern and hit:
                    return hit.group(1)
    return None


def build(rdir: Path) -> list[dict]:
    rdir.mkdir(parents=True, exist_ok=True)
    rows = []
    cp2k = None
    for name, url, want, used, lic in SOURCES:
        dest = rdir / name
        if not dest.exists():
            print(f"   download {name}")
            download(url, dest)
        got = sha256(dest)
        if name.startswith("cp2k"):
            cp2k = dest
        rows.append({"file": name, "url": url, "sha256": got, "expected": want, "used_in": used, "licence": lic, "bytes": dest.stat().st_size})
    for r in rows:
        if r["expected"] is None:
            exp = toolchain_sha(cp2k, "5.0.10") if cp2k else None
            r["expected"] = exp
        if r["expected"] is None:
            raise RuntimeError(f"no reference checksum for {r['file']}")
        if r["expected"] != r["sha256"]:
            raise RuntimeError(f"checksum mismatch for {r['file']}: {r['sha256']} != {r['expected']}")
    return rows


def render(rdir: Path, rows: list[dict], project: dict, doi: str, concept: str) -> None:
    a = project["authors"][0]
    table = "\n".join(f"| `{r['file']}` | {r['used_in']} | {r['licence']} | `{r['sha256']}` | {r['url']} |" for r in rows)
    (rdir / "SOURCES.md").write_text(
        "# Upstream source archives\n\nThese are the unmodified upstream source archives used to build the GPL/LGPL programs inside the GROMACS, CP2K and GROMACS+CP2K (QM/MM) container images of `firesimulations/gromacs`. "
        "Each file was downloaded from the URL shown and compared with the SHA-256 recorded in the image recipe (GROMACS, FFTW, Open MPI 5.0.11, CP2K) or with the checksum that CP2K's own toolchain script records (Open MPI 5.0.10). No patches were applied.\n\n"
        "| File | Used in image lines | Licence | SHA-256 | Upstream URL |\n| --- | --- | --- | --- | --- |\n" + table + "\n\n"
        "**CP2K dependencies.** CP2K's toolchain scripts (`tools/toolchain` inside `cp2k-2026.2.tar.bz2`) download the other libraries (OpenBLAS, ELPA, Libint, Libxc, DBCSR, tblite, DFT-D4 and others) from their upstream locations and verify each with the SHA-256 recorded in those scripts. Their versions are listed in the manuals and in `software-versions.txt` of each image record; the scripts in the included CP2K archive give the exact URLs and checksums.\n\n"
        "Written offer: on request to the maintainer, the corresponding source of any GPL/LGPL component of these images will be provided for three years from the release date.\n")
    (rdir / "README.md").write_text(
        f"# Upstream source archives for the GROMACS, CP2K and QM/MM container images\n\nVersion DOI: https://doi.org/{doi}\nConcept DOI: https://doi.org/{concept}\n\n"
        "This record preserves the unmodified upstream source archives of the GPL/LGPL programs inside the `firesimulations/gromacs` images (GROMACS, FFTW, Open MPI, CP2K), so that the corresponding source stays available independently of the upstream servers. See `SOURCES.md` for the list, checksums and the image lines each archive belongs to, and `SHA256SUMS.txt` to verify the files.\n\n"
        "These archives are third-party software under their own licences (see SOURCES.md); this record does not change those licences.\n")
    (rdir / "CITATION.cff").write_text(
        "cff-version: 1.2.0\nmessage: \"This record preserves third-party source archives; cite the original programs as well.\"\ntype: dataset\n"
        "title: \"Upstream source archives for the GROMACS, CP2K and QM/MM container images\"\n"
        f"version: \"2026-11\"\ndoi: \"{doi}\"\ndate-released: {dt.date.today().isoformat()}\nauthors:\n  - family-names: \"{a['family_name']}\"\n    given-names: \"{a['given_names']}\"\n")
    sums = [f"{sha256(p)}  {p.name}" for p in sorted(rdir.iterdir()) if p.is_file() and p.name != "SHA256SUMS.txt"]
    (rdir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")


def run(env: str, *, yes_publish: bool) -> int:
    project = load_yaml(CATALOG / "project.yaml")
    zen = Zenodo(env, load_env()["ZENODO_SANDBOX_TOKEN" if env == "sandbox" else "ZENODO_TOKEN"])
    rdir = ROOT / "dist" / env / "sources"
    statef = ROOT / "state" / env / "sources.json"
    statef.parent.mkdir(parents=True, exist_ok=True)
    st = json.loads(statef.read_text()) if statef.exists() else {}
    print("==> download and verify the source archives")
    rows = build(rdir)
    a = project["authors"][0]
    creator = {"name": a.get("name_zenodo"), "affiliation": a.get("affiliation"), "orcid": a.get("orcid")}
    desc = ("<p>Unmodified upstream source archives (GROMACS 2026.4, FFTW 3.3.11, Open MPI 5.0.11 and 5.0.10, CP2K 2026.2) of the GPL/LGPL programs built into the firesimulations GROMACS, CP2K and GROMACS+CP2K container images. "
            "Each archive is listed with its upstream URL, SHA-256 and licence in SOURCES.md. The container images are documented at " + project["site_url"] + ".</p>")
    md = {"upload_type": "software", "title": "Upstream source archives for the GROMACS, CP2K and QM/MM container images", "creators": [{k: v for k, v in creator.items() if v}],
          "description": desc, "version": "2026-11", "keywords": ["GROMACS", "CP2K", "source code", "GPL", "container images", "reproducibility"], "access_right": "open", "license": "other-open",
          "language": "eng", "publication_date": dt.date.today().isoformat(),
          "related_identifiers": [{"relation": "isDocumentedBy", "identifier": project["site_url"] + "concepts/licences-and-source/", "scheme": "url", "resource_type": "other"}],
          "notes": "Third-party source archives under their own licences; see SOURCES.md."}
    if not st.get("dep_id"):
        dep = zen.create(md)
        st.update(dep_id=dep["id"], doi=dep["metadata"]["prereserve_doi"]["doi"], draft_url=dep["links"].get("html"))
        statef.write_text(json.dumps(st, indent=2))
    dep = zen.get(st["dep_id"])
    render(rdir, rows, project, st["doi"], st["doi"])
    have = {f["filename"]: f for f in zen.files(st["dep_id"])}
    for p in sorted(rdir.iterdir()):
        if p.is_file():
            if p.name in have and have[p.name].get("checksum") == Zenodo.md5(p):
                continue
            print(f"   upload {p.name} ({p.stat().st_size} bytes)")
            zen.upload(dep, p)
    print(f"==> draft {st['dep_id']}  reserved DOI {st['doi']}\n   {st['draft_url']}")
    if not yes_publish:
        print("   Review the draft, then run again with --yes-publish. Publishing is permanent.")
        return 0
    if env == "prod" and input(f"   Type the DOI {st['doi']} to publish: ").strip() != st["doi"]:
        print("   not published")
        return 1
    rec = zen.publish(st["dep_id"])
    if rec["doi"] != st["doi"] and not (env == "sandbox" and rec["doi"].split("/", 1)[1] == st["doi"].split("/", 1)[1]):
        print(f"   ERROR: published DOI {rec['doi']} differs from the DOI in the files ({st['doi']})")
        return 1
    st.update(record_id=rec["id"], version_doi=rec["doi"], concept_doi=rec["conceptdoi"])
    statef.write_text(json.dumps(st, indent=2))
    out = (CATALOG / "sources.yaml") if env == "prod" else (ROOT / "state" / env / "sources.yaml")
    out.write_text(yaml.safe_dump({"title": md["title"], "env": env, "record_id": rec["id"], "version_doi": rec["doi"], "concept_doi": rec["conceptdoi"], "files": rows}, sort_keys=False))
    print(f"   published {rec['links']['html']}  DOI {rec['doi']}")
    return 0
