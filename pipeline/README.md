# Release pipeline (`scdoc`)

How the container images of this collection get a Zenodo DOI, a manual on the website and a description on Docker Hub, and how to publish the next version. Everything runs from the `pipeline/` folder of this repository through one command, `scdoc`. The container build recipes are private and are not used by this pipeline: it works only from the **published image** on Docker Hub.

```bash
uv run --project pipeline scdoc <command>      # from the repository root
```

## 1. What was done for the current releases (28 Nov 2026)

1. **Decisions** (recorded in `catalog/images.yaml`): one Zenodo record per image *line* (20 lines); each new tag of a line is a *New version* of that record. `archive_policy` per line: `full` (image archive in the record), `docs-only` (manifest, SBOM, licences, manual, no archive) or `hold`.
2. **Skeleton**: this repository (catalog, templates, MkDocs site, CI), the 20 manuals, one smoke-test script per line in `catalog/smoke/` for images that carry no built-in test.
3. **Rehearsal** in the Zenodo sandbox (draft with reserved DOI, upload, publish, New version, record check).
4. **Production, per line**: `scdoc release <line> --env prod` created an unpublished **draft** with a reserved DOI; I reviewed it on Zenodo; `scdoc release <line> --env prod --yes-publish` published it (typing the DOI to confirm). The pipeline then wrote the ledger entry, the release note, the freeze record and committed and tagged this repository.
5. **Source companion record**: `scdoc source-record --env prod` deposited the unmodified upstream source archives of the GPL/LGPL programs (GROMACS, FFTW, Open MPI, CP2K).
6. **Docker Hub**: `scdoc dockerhub --apply` wrote the overview text of every repository from the ledger.
7. **Checks**: `scdoc verify-published` (DOIs resolve, digests exist, pages answer), run weekly by CI.

## 2. One-time setup

| What | How |
| --- | --- |
| Tools | Docker, `gh` (logged in), `uv`, Python 3.12+; `scdoc doctor` checks all of it |
| Secrets | file outside every repository, mode 600: `~/.config/scdoc/env` with `ZENODO_TOKEN`, `ZENODO_SANDBOX_TOKEN`, `DOCKERHUB_USER`, `DOCKERHUB_TOKEN` (Zenodo token scopes `deposit:write` and `deposit:actions`; Docker Hub token with Read, Write, Delete) |
| GitHub | repository secret `DOCKERHUB_TOKEN` and variable `DOCKERHUB_USER` (only for the automatic description sync); Pages source "GitHub Actions" |
| Docker Hub | immutable tags switched on for release tags |
| Author data | `catalog/project.yaml` (name forms, ORCID, affiliation) |

## 3. Publish the next version of an existing line (for example `-r2`)

1. **Build and push the new tag** to Docker Hub from the private recipe repository (tag rules: a changed image never reuses a tag; `-r1` becomes `-r2`). Do not touch the old tag.
2. **Edit `catalog/images.yaml`**: set `tag:` of the line to the new tag (and `programs`/`licences` if they changed). The old release stays in the ledger and on Docker Hub and Zenodo.
3. **Update the manual** `docs/images/<line>/manual.md`: tag tables (sections 2 and 3), what is inside (section 5), tests and changelog (sections 9 and 14). Keep section 11's block `<!-- BEGIN cite -->...<!-- END cite -->`: the pipeline rewrites it.
4. **Check the plan**: `scdoc plan` lists every line as `published`, `draft` or `pending`; a published tag whose digest changed is reported as an error.
5. **Optional rehearsal** in the sandbox: `scdoc release <line> --env sandbox --label-suffix rehearsal`.
6. **Create the draft**: `scdoc release <line> --env prod`. It resolves the digest from Docker Hub, pulls it, runs the smoke test as the image user and as uid 4242 on a read-only root, scans for secrets and vulnerabilities, builds the archive (for `full` lines), creates the Zenodo draft as a **New version of the line's record** (the concept DOI stays), reserves the DOI, writes README, citation files, the manual snapshot, `MANUAL.pdf` and checksums, and uploads. It stops at the human gate.
7. **Review the draft** on Zenodo (printed URL): title, version, author, files.
8. **Publish**: `scdoc release <line> --env prod --yes-publish --push-docs` (type the version DOI when asked). It publishes, writes `catalog/ledger/<line>/<tag>.yaml`, the release note and `catalog/INDEX.json`, updates the manual's reference block and the releases index, commits, tags `<line>/<tag>` and pushes.
9. **Docker Hub text**: `scdoc dockerhub --apply` (all tags of every line stay listed, from the ledger). CI also does this when the ledger changes.
10. **Check**: `scdoc verify-published`.

Rules the pipeline enforces: a published ledger entry never changes (`docs-check` fails otherwise); a released tag cannot point to another digest; in production the published DOI must equal the DOI written into the uploaded files; `hold` lines are refused.

## 4. Add a new image line

1. Add an entry to `catalog/images.yaml` (id, repository, tag, title, `gpu`, `archive_policy`, `programs`, `licences`, optional `policy_note`, and `smoke:` if the image has no built-in test; put the script in `catalog/smoke/`). If it is a new Docker Hub repository, add it to `catalog/repositories.yaml`.
2. Run `scdoc stubs` (creates the manual stub, releases index and navigation), then write the manual (14 sections, same headings).
3. Decide the licence policy first (`docs-only` when a component forbids redistribution; `hold` until decided). Then follow section 3 from step 4.

## 5. Corrections

- **Unpublished draft**: change what is wrong in this repository, then `scdoc release <line> --env prod --refresh` re-renders and replaces the changed files in the draft.
- **Published record, documentation mistake** (README, citation files, manual snapshot; the image is fine): files cannot be changed, so publish a **documentation revision**: `scdoc release <line> --env prod --doc-revision 2 --reason "what was corrected"`, review the draft, then `... --yes-publish --push-docs`. It must be the same image: the pipeline refuses if the tag now has another digest. The new record is a New version of the same Zenodo record (same concept DOI, new version DOI, Zenodo version label `<tag>+doc2`); the earlier version stays valid and is marked `superseded` in the ledger; the manual, Docker Hub text and `scdoc export` then show the newest DOI. Add the old and new DOIs to `docs/errata.md`.
- **Published record, image changed**: a new `-rN` tag (section 3). A published record's metadata (description) can also be edited on Zenodo.
- **Wrong draft**: delete it on Zenodo (drafts can be deleted, published records cannot), remove `state/prod/<line>/`, and run again.

## 6. Commands

| Command | What it does |
| --- | --- |
| `scdoc doctor` | tools, credentials (read-only calls), disk, Docker |
| `scdoc plan` | per line: published / draft / pending; digest check against the registry |
| `scdoc release <line> [--env sandbox\|prod] [--tag T] [--stop-after STAGE] [--yes-publish] [--push-docs] [--refresh] [--skip-scan]` | the pipeline: resolve, verify, package, draft, render, upload, preview, publish, ledger, record check |
| `scdoc source-record [--env ...] [--yes-publish]` | the companion record of upstream source archives |
| `scdoc dockerhub [--repo R] [--apply]` | render Docker Hub overviews (dry run unless `--apply`) |
| `scdoc cite` | rewrite the reference block of every manual from the ledger |
| `scdoc stubs` | manual stubs, overview, navigation from `catalog/images.yaml` |
| `scdoc check` | schemas, forbidden strings, freeze rules (CI runs it) |
| `scdoc verify-published` | DOIs, digests and pages of every production release (CI runs it weekly) |
| `scdoc gpu [lines] [--provider P]` | collect the GPU environment and run the CPU-vs-GPU comparison for the GPU lines (gromacs-cuda, free-energy, ml-qsar, esm, gnina) on a GPU host; writes `catalog/gpu-validation/<line>/*.json` |
| `scdoc gpu-docs` | write `docs/gpu-validation.md` and the GPU block of the five GPU manuals from those results |
| `scdoc errata` | write `docs/errata.md` from the ledger |
| `scdoc release <line> --env prod --doc-revision N --reason "..."` | publish a corrected **New version of an already released tag** (same image and digest, new version DOI, same concept DOI); the earlier record becomes `superseded` in the ledger and the new release note is `<tag>-docN` |
| `scdoc export [--out DIR]` | write `export/containers.json` and `export/containers.md`: every image, tag, Docker Hub link, Zenodo record and DOI, digest, manual URL, citation (APA and BibTeX) and licence note in one file, built from the ledger (not committed; copy it into other projects) |

## 7. State, recovery

- Per release a state file lives in `state/<env>/<line>/<tag>.json` (not in git) with the finished stages; running the same command again resumes where it stopped (large uploads are retried per file).
- Release files are staged in `dist/<env>/<repo>_<tag>/` (not in git); delete them after a release to free disk space.
- Production runs write the ledger into `catalog/ledger/`; sandbox runs write into `state/sandbox/` only.
- A stuck background run does not harm anything: start the same command again.

## 8. Registry file for other projects (JSON and Markdown)

One self-contained file with all images, tags, links, DOIs and citations is generated from the release ledger; it is meant to be copied into other projects.

```bash
cd ~/projects/md/scientific-containers-docs
uv run --project pipeline scdoc export                 # writes export/containers.json and export/containers.md
uv run --project pipeline scdoc export --out ~/somewhere   # another folder
```

- Regenerate it **after every release** (new tag, new version, corrected record): the files are not kept in git (`export/` is ignored) and are rebuilt from `catalog/ledger/`, `catalog/images.yaml`, `catalog/project.yaml`, `catalog/repositories.yaml` and `catalog/sources.yaml`.
- Contents per image: line, title, repository, tag, pull commands by tag and by digest, digests, Docker Hub repository and tag URLs, Zenodo record and DOI links (version and concept), archive file and SHA-256 (or "docs-only"), manual and release-note URLs, programs, licences and licence note, verification results, primary citation (APA, BibTeX) and known issues. Top level: maintainer, website, repositories, rules, source companion record.
- Only published production releases appear; drafts and sandbox runs are ignored.

## 9. Logos on Docker Hub (upstream program logos)

Docker Hub has no logo field for ordinary repositories, so a logo can only appear at the top of the overview text, as an image from the Pages site.

- Logo files: `docs/assets/logos/<repo>.png` (resized, on a white background so they also read on the dark theme). Metadata (project, licence basis, source URL) per repository: the `logo:` entry in `catalog/repositories.yaml`.
- Show or change one: edit the `logo:` entry, put the PNG in `docs/assets/logos/`, run `scdoc stubs` (rewrites `docs/logos.md`, the attribution page), commit and push, wait for the Pages deploy, then `scdoc dockerhub --apply`.
- Only use a logo whose licence allows it: check the repository licence, any logo or trademark notice (for example MDAnalysis restricts its logos, CC0 for GROMACS) and record it in `logo.licence`.
- Currently shown (7): gromacs, interaction-profiler, qm-param, free-energy, ml-qsar, foldseek, phylo. Not shown: cadd-prep, md-analysis (MDAnalysis logos are restricted), tunnel-analysis (CAVER logo has no open licence), esm, gnina (no usable logo).
- The Docker Hub organisation avatar is set through Gravatar (organisation settings), not by API.

## 10. GPU validation (CUDA, driver, GPU architecture)

The GPU images fix the CUDA runtime but not the host driver or the GPU, so each GPU line has recorded results: probes and CPU-vs-GPU comparison scripts live in `catalog/gpu/`, results in `catalog/gpu-validation/<line>/*.json`. To add a GPU or refresh results: run `scdoc gpu <line> --provider local|modal|community` on the GPU host, `scdoc gpu-docs`, commit and push, then publish a documentation revision for the five GPU lines (`scdoc release <line> --env prod --doc-revision N --reason "..."`), `scdoc errata`, `scdoc dockerhub --apply`, `scdoc export`. A record gets `gpu-environment.json` automatically when results with the same registry digest exist. Only claim what was tested; results are compared within stated differences, never as bitwise identical.

Modal (other GPU architectures without owning them): put `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` in `~/.config/scdoc/env` and add a payment method in the Modal billing settings (GPU functions are refused without one; the monthly credit is used first). Run one GPU type per process so that runs go in parallel and each has its own spending share, for example `scdoc gpu --provider modal --modal-gpu T4 --budget-usd 1` (also L4, A100-40GB, H100, B200 and others; optionally a list of lines before `--provider`). The runner estimates the cost from the measured run time (GPU price plus CPU and memory, with a safety factor), refuses to start a run that would pass the budget, and records the spending in `state/modal-spend-<gpu>.json`. A full set (5 images on 6 GPU types) cost an estimated 3.6 USD in December 2026; one image on one GPU takes 1 to 5 minutes. Modal containers run under gVisor, so the provider is recorded as "modal".

**GROMACS speed benchmark.** `scdoc gpu-bench --local` (GPU image and CPU image on this machine) and `scdoc gpu-bench --modal T4|L4|A100-40GB|H100|B200|cpu --budget-usd N` (one Modal container each, run in parallel; a per-GPU spend file in `state/` guards the budget) write `catalog/gpu-benchmark/<line>/*.json`. `scdoc gpu <lines> --extra [--provider modal --modal-gpu X]` adds the 100 ps statistical validation and ESM weight checksums to existing results. Then `scdoc gpu-docs`, `scdoc release gromacs-cuda|gromacs-cpu --doc-revision N` (packaging adds `gpu-benchmark.json`), `scdoc errata`, `scdoc dockerhub --apply`, `scdoc export`. Benchmark numbers are orientation only, never a ranking;. Modal may place an `A100-40GB` request on an 80 GB card; the extras merge then fails by file name (use the benchmark file as reference).

**Several runs at once.** `scdoc gpu-bench --local --parallel` and `scdoc gpu-bench --modal L4|A100-40GB|H100|B200 --parallel --budget-usd N` run 1, 2, 4 and 8 simultaneous GROMACS processes on one GPU (`catalog/gpu/bench-gromacs-parallel.sh`; 2 threads each, 16 vCPUs on Modal) and write `catalog/gpu-benchmark/gromacs-cuda-parallel/*.json`; `scdoc gpu-bench-plots` and `scdoc gpu-docs` add them to the benchmark page; `gpu-benchmark.json` of the record then contains them as `simultaneous_runs`.

Side series of the simultaneous-runs benchmark: `--mps` (starts the NVIDIA MPS daemon in the container; results in `catalog/gpu-benchmark/gromacs-cuda-parallel-mps/`), `--multidir` (one `mpirun gmx_mpi -multidir` job; `...-parallel-multidir/`) and `--study NAME --threads N --concurrent "1 4" --systems "S M P"` (e.g. the thread study, `...-parallel-threads-N/`). Run local series only when the GPU is idle (check `nvidia-smi` and `docker ps` first).

**Extended GPU suite (measurements for a paper, costs Modal credit).** `pipeline/run-gpu-suite.sh list` shows the tracks with an estimated upper-bound cost; `pipeline/run-gpu-suite.sh <track>... --yes` runs them in parallel (logs in `state/logs/`), `pipeline/run-gpu-suite.sh verify` (or `scdoc gpu-verify --expect L40S A10G`) prints which GPU has which result (validation, 100 ps validation, single-run benchmark, simultaneous runs without MPS and with MPS, thread sweep, MPS numerical check). Tracks: `val-long-a100` (100 ps validation on A100-40GB), `ntomp` (`scdoc gpu-bench --modal L4|B200 --ntomp-sweep`: OpenMP threads 1, 2, 4, 8, 16 with pinning off and on, systems P and XL, results in `catalog/gpu-benchmark/gromacs-cuda-ntomp/`), `mps-a100-t4`, `mps-validate` (`scdoc gpu-bench --modal L4|H100 --mps-validate`: the CPU-vs-GPU check while three other runs share the GPU under MPS, results in `catalog/gpu-validation/gromacs-cuda-mps/`), `l40s` and `a10g` (full suite on one more GPU each). The extras step (`scdoc gpu ... --extra`) also writes the base result if Modal gives another card than requested (an `A100-40GB` request can land on an 80 GB card). Before starting, check the real Modal balance: the spend files in `state/` hold estimates only (list price x 1.4 safety, upper bounds).
