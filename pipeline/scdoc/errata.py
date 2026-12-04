"""errata: write docs/errata.md from the ledger (documentation revisions: which DOI supersedes which)."""
from __future__ import annotations

from .common import CATALOG, DOCS, lines, load_yaml


def link(doi: str) -> str:
    return f"[{doi}](https://doi.org/{doi})"


def run() -> int:
    ent: dict = {}
    for f in sorted((CATALOG / "ledger").glob("*/*.yaml")):
        e = load_yaml(f)
        ent.setdefault(e["line"], {})[int(e.get("doc_revision", 1))] = e
    rows2, rows3, rows4, rows5 = [], [], [], []
    for l in lines():
        d = ent.get(l["id"], {})
        if 1 in d and 2 in d:
            rows2.append(f"| {l['id']} | `{l['tag']}` | {link(d[1]['zenodo']['version_doi'])} | {link(d[2]['zenodo']['version_doi'])} | {link(d[max(d)]['zenodo']['concept_doi'])} |")
        if 3 in d and 4 in d and l["id"] != "gromacs-cpu":
            rows4.append(f"| {l['id']} | `{l['tag']}` | {link(d[3]['zenodo']['version_doi'])} | {link(d[4]['zenodo']['version_doi'])} |")
        if l["id"] == "gromacs-cpu" and 2 in d and 3 in d:
            rows5.append(f"| {l['id']} | `{l['tag']}` | {link(d[2]['zenodo']['version_doi'])} | {link(d[max(d)]['zenodo']['version_doi'])} |")
        elif 4 in d and 5 in d:
            rows5.append(f"| {l['id']} | `{l['tag']}` | {link(d[4]['zenodo']['version_doi'])} | {link(d[max(d)]['zenodo']['version_doi'])} |")
        if 2 in d and 3 in d and l["id"] != "gromacs-cpu":
            rows3.append(f"| {l['id']} | `{l['tag']}` | {link(d[2]['zenodo']['version_doi'])} | {link(d[3]['zenodo']['version_doi'])} |")
    text = """# Errata

On 28 November 2026 every image record was republished as a **documentation revision** (`<tag>+doc2`): a corrected New version of the same Zenodo record with the **same image and the same registry digest**. Zenodo files cannot be changed after publication, so corrected files need a new version.

## What was corrected

- **Primary and secondary references.** The record files now put the Zenodo record of the container image first (primary reference) and the original publications of the programs second. The author name is written as on the Zenodo page ("Noor, D. H."), and `MANUAL.pdf` was added to every record.
- **Concept DOI line (first three records only).** In the first versions of `foldseek`, `phylo` and `phylo-hmmer`, `README.md` and `CITATION.cff` showed the version DOI on the line "Concept DOI". It is correct in the revisions.

## Which DOI to use

Use the **newest version DOI** of a tag for new work (the corrected version DOI in the table below, or the one in the GPU table if the line has one). The earlier version DOIs stay valid and resolve; they identify the same image and are marked "superseded" in the release notes of this site. The concept DOI is the same for all versions of a line.

| Image line | Tag | Earlier version DOI (superseded) | Corrected version DOI (revision 2) | Concept DOI (all versions) |
| --- | --- | --- | --- | --- |
""" + "\n".join(rows2) + "\n\nThe registry digest of every tag is unchanged. The release notes of each tag list all records.\n"
    if rows3:
        text += """
## GPU environment records (documentation revision 3, 4 December 2026)

The five GPU images received a further documentation revision (`<tag>+doc3`; same image and digest) in reaction to a question about the CUDA and driver versions behind GPU results. Each now contains `gpu-environment.json` (GPU, driver, maximum CUDA of the driver, CUDA runtime and compiled architectures of the image, host system, CPU-vs-GPU comparison) and a GPU section in the manual; the matrix is on the [GPU validation page](gpu-validation.md). Use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Version DOI with GPU environment record |
| --- | --- | --- | --- |
""" + "\n".join(rows3) + "\n"
    if rows4:
        text += """
## GPU environment records for six GPUs (documentation revision 4, 4 December 2026)

The `gpu-environment.json` of the five GPU images was extended from one tested GPU to **six** (Tesla T4, NVIDIA L4, A100 40 GB, RTX 3060, H100 and B200, compute capability 7.5 to 10.0; the Modal runs used driver 620.70.06, the local RTX 3060 driver 621.24), and the GPU section of each manual lists all hosts. The note on Blackwell GPUs in the free-energy manual was corrected: the data-centre B200 passed, consumer Blackwell (RTX 50 series) was not tested. Use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Newest version DOI (six GPUs) |
| --- | --- | --- | --- |
""" + "\n".join(rows4) + "\n"
    if rows5:
        text += """
## GROMACS speed benchmark and extended validation (documentation revision 5, 4 December 2026)

`gromacs-cuda` received ns/day benchmarks on six GPUs, `gromacs-cpu` a CPU baseline, and `esm` the SHA-256 checksums of the ESM-2 weights used (see the [GPU validation page](gpu-validation.md)). Same images and digests. `gromacs-cuda` (revision 6) and `gromacs-cpu` (revision 4) were re-measured on an idle local GPU the same day, and `gromacs-cuda` (revision 7) also received the benchmark of several simultaneous runs on one GPU. **Revision 7 contained wrong multi-run claims** (gains of up to 1.8x on Modal and 3.2x locally: the baseline was a 2-thread run and the local GPU was shared with another job). `gromacs-cuda` revision 8 (4 December 2026) corrects them (the baseline is one run with 8 threads), adds NVIDIA MPS, the thread sweep, and eight GPU models; do not use the revision 7 multi-run numbers; use the newest version DOI:

| Image line | Tag | Previous version DOI (superseded) | Newest version DOI |
| --- | --- | --- | --- |
""" + "\n".join(rows5) + "\n"
    (DOCS / "errata.md").write_text(text, encoding="utf-8")
    print(f"errata: {len(rows2)} revision-2 rows, {len(rows3)} revision-3 rows, {len(rows4)} revision-4 rows, {len(rows5)} revision-5 rows")
    return 0
