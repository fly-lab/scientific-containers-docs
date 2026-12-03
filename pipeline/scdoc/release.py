"""The release pipeline: resolve -> verify -> package -> draft -> render -> upload -> preview -> publish -> ledger."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from . import package as pk
from . import registry, verify as vf
from .common import CATALOG, DOCS, ROOT, lines, load_yaml, sha256_file
from .doctor import load_env
from .zenodo import Zenodo, ZenodoError, metadata_for

STAGES = ["resolve", "verify", "package", "draft", "render", "upload", "preview", "publish", "ledger"]


class State:
    def __init__(self, env: str, line_id: str, tag: str):
        self.path = ROOT / "state" / env / line_id / f"{tag}.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.d = json.loads(self.path.read_text()) if self.path.exists() else {"done": []}

    def save(self):
        self.path.write_text(json.dumps(self.d, indent=2))

    def done(self, stage: str) -> bool:
        return stage in self.d["done"]

    def mark(self, stage: str):
        if stage not in self.d["done"]:
            self.d["done"].append(stage)
        self.save()


def say(msg: str):
    print(f"\n==> {msg}", flush=True)


def ledger_dir(env: str) -> Path:
    return CATALOG / "ledger" if env == "prod" else ROOT / "state" / env / "ledger"


def previous_record(env: str, line_id: str, key: str):
    """Newest published entry of this line in this Zenodo environment (to create a New version of it), or None."""
    d = ledger_dir(env) / line_id
    best, best_t = None, -1.0
    if d.is_dir():
        for f in d.glob("*.yaml"):
            if f.stem == key:
                continue
            e = load_yaml(f)
            rid = int(e["zenodo"]["record_id"])
            if e["status"] in ("published", "superseded") and e["zenodo"]["env"] == env and rid > best_t:
                best, best_t = e, rid
    return best


def run(line_id: str, *, env: str, tag: str | None = None, stop_after: str | None = None, yes_publish: bool = False, skip_scan: bool = False, label_suffix: str = "", keep: bool = False, push_docs: bool = False, refresh: bool = False, doc_revision: int | None = None, reason: str = "") -> int:
    ls = {l["id"]: l for l in lines()}
    if line_id not in ls:
        print(f"unknown line {line_id}; see catalog/images.yaml")
        return 2
    line = dict(ls[line_id])
    if tag:
        line["tag"] = tag
    project = load_yaml(CATALOG / "project.yaml")
    if line["archive_policy"] == "hold":
        print(f"line {line_id} is on hold: {line.get('hold_reason')}")
        return 2
    if env == "prod" and not project["authors"][0].get("affiliation"):
        print("production release needs an affiliation in catalog/project.yaml")
        return 2
    cred = load_env()
    key = "ZENODO_SANDBOX_TOKEN" if env == "sandbox" else "ZENODO_TOKEN"
    zen = Zenodo(env, cred[key])
    if label_suffix and env != "sandbox":
        print("--label-suffix is for sandbox rehearsals only")
        return 2
    suffix = label_suffix or (f"doc{doc_revision}" if doc_revision else "")
    key = line["tag"] + (f"+{suffix}" if suffix else "")
    base_entry = None
    if doc_revision:
        if doc_revision < 2 or not reason:
            print("--doc-revision needs a number >= 2 and --reason \"what was corrected\"")
            return 2
        bf = ledger_dir(env) / line_id / f"{line['tag']}.yaml"
        if not bf.exists():
            print(f"no published release of {line['tag']} in this environment; a documentation revision corrects an existing release")
            return 2
        base_entry = load_yaml(bf)
        prev_doi = previous_record(env, line_id, key)["zenodo"]["version_doi"]
        line.update(version_label=key, doc_revision=doc_revision, supersedes=prev_doi, doc_revision_reason=reason)
    st = State(env, line_id, key)
    if refresh:
        if st.done("publish"):
            print("this release is already published; files of a published record cannot be changed (publish a new version instead)")
            return 2
        for stage in ("render", "upload", "preview"):
            if stage in st.d["done"]:
                st.d["done"].remove(stage)
        st.save()
    rdir = pk.release_dir(ROOT, env, line)
    if suffix:
        rdir = rdir.with_name(rdir.name + f"+{suffix}")
    workdir = ROOT / "state" / env / line_id / f"{key}.work"

    def stop(stage: str) -> bool:
        return stop_after == stage

    # 1 resolve
    say("1 resolve: tag -> digest from the registry")
    resolved = registry.resolve(line["repository"], line["tag"])
    print(f"   index {resolved['digest_index']}\n   platforms {resolved['platforms']}")
    if st.d.get("digest_index") and st.d["digest_index"] != resolved["digest_index"]:
        print("ERROR: the tag now points to a different digest than in this run's state. A release tag must never move.")
        return 1
    if base_entry and base_entry["digest_index"] != resolved["digest_index"]:
        print("ERROR: a documentation revision must keep the image: the tag now points to a different digest than the published release.")
        return 1
    st.d["digest_index"] = resolved["digest_index"]
    st.mark("resolve")
    if stop("resolve"):
        return 0

    # 2 verify
    say("2 verify: pull, inspect, smoke tests, scans")
    if not st.done("verify"):
        report = vf.verify(line["repository"], resolved, line, workdir, skip_scan=skip_scan)
        problems = vf.gate(report, line)
        for p in problems:
            print("   PROBLEM:", p)
        if problems:
            print("verify failed; nothing was uploaded")
            return 1
        st.mark("verify")
    report = json.loads((workdir / "verify-report.json").read_text())
    print("   smoke:", {k: v["result"] for k, v in report["smoke"].items() if isinstance(v, dict)}, "scan:", report["scan"].get("scan"))
    if stop("verify"):
        return 0

    # 3 package
    say("3 package: archive, manifests, versions, licences")
    if not st.done("package"):
        if rdir.exists():
            shutil.rmtree(rdir)
        reuse = base_entry.get("archive") if base_entry else None   # documentation revision: the archive is unchanged and stays in the record
        res = pk.package_static(line, resolved, report, project, rdir, workdir, env=env, reuse_archive=reuse)
        st.d["archive"] = res["archive"]
        st.mark("package")
    archive = st.d.get("archive")
    print("   archive:", archive)
    if stop("package"):
        return 0

    # 4 draft (reserve the DOI)
    say("4 draft: Zenodo deposition with reserved DOI")
    ctx0 = pk.context(line, resolved, report, project, env=env, version_doi=None, concept_doi=None, archive=archive)
    desc = pk.jenv().get_template("zenodo-description.html.j2").render(**ctx0)
    label = key
    md = metadata_for(ctx0, desc, version_label=label)
    if not st.done("draft"):
        prev = previous_record(env, line_id, key)
        if prev:
            print(f"   New version of record {prev['zenodo']['record_id']}")
            keep = (base_entry["archive"]["file"],) if base_entry and base_entry.get("archive") else ()
            dep = zen.new_version(prev["zenodo"]["record_id"], keep=keep)
            dep = zen.update_metadata(dep["id"], md)
        else:
            dep = zen.create(md)
        st.d["dep_id"] = dep["id"]
        st.d["version_doi"] = dep["metadata"]["prereserve_doi"]["doi"]
        st.d["concept_doi"] = None
        st.d["draft_url"] = dep["links"].get("html")
        st.mark("draft")
    dep = zen.get(st.d["dep_id"])
    print(f"   draft {st.d['dep_id']}  reserved DOI {st.d['version_doi']}\n   {st.d['draft_url']}")
    if stop("draft"):
        return 0

    # an earlier run may have published this draft and stopped before the ledger was written (for example a timeout of the publish call)
    already = bool(dep.get("submitted")) and dep.get("state") == "done"
    if already:
        print("   this draft is already published on Zenodo (an earlier run stopped before the ledger was written): resuming at the ledger")
        st.d.update(record_id=dep["id"], version_doi=dep["doi"], concept_doi=dep["conceptdoi"], record_url=dep["links"]["html"])
        import requests
        rec = requests.get(f"{zen.host}/api/records/{dep['id']}", timeout=60).json()
        rdir.mkdir(parents=True, exist_ok=True)
        for f in rec["files"]:
            if f["size"] <= 200 * 2**20 and f["key"] != (archive or {}).get("file"):
                (rdir / f["key"]).write_bytes(requests.get(f["links"]["self"], timeout=600).content)   # restore the files exactly as published
        for stage in ("render", "upload", "preview", "publish"):
            st.mark(stage)
    if not already:
        # 5 render (needs the DOI)
        say("5 render: README, citation files, manual snapshot, checksums")
        prefix = st.d["version_doi"].split("/", 1)[0]
        concept_doi = dep.get("conceptdoi") or (f"{prefix}/zenodo.{dep['conceptrecid']}" if dep.get("conceptrecid") else None)
        if not concept_doi:
            print("ERROR: the draft does not expose its concept record id; refusing to write a wrong concept DOI")
            return 1
        st.d["concept_doi_draft"] = concept_doi
        pk.render_doi_files(line, resolved, report, project, rdir, archive, env=env, version_doi=st.d["version_doi"], concept_doi=concept_doi)
        extra = {archive["file"]: archive["sha256"]} if (base_entry and archive) else None
        pk.write_sums(rdir, extra)
        st.mark("render")
        if stop("render"):
            return 0

        # 6 upload
        say("6 upload: files to the draft")
        names = sorted(p.name for p in rdir.iterdir() if p.is_file())
        have = {f["filename"]: f for f in zen.files(st.d["dep_id"])}
        for name in names:
            path = rdir / name
            if name in have and have[name].get("checksum") == Zenodo.md5(path):
                print(f"   skip {name} (already uploaded)")
                continue
            if name in have:
                print(f"   replace {name}")
                zen._req("DELETE", f"/api/deposit/depositions/{st.d['dep_id']}/files/{have[name]['id']}")
            else:
                print(f"   upload {name} ({path.stat().st_size} bytes)")
            zen.upload(dep, path)
        st.mark("upload")
        if stop("upload"):
            return 0

        # 7 preview gate
        say("7 preview: human gate")
        print(f"   Draft URL: {st.d['draft_url']}\n   Reserved version DOI: {st.d['version_doi']}\n   Files: {len(names)}")
        if not yes_publish:
            print("   Review the draft, then run again with --yes-publish to publish. Publishing is permanent.")
            return 0
        if env == "prod":
            typed = input(f"   Type the version DOI {st.d['version_doi']} to publish: ").strip()
            if typed != st.d["version_doi"]:
                print("   DOI does not match; not published")
                return 1
        st.mark("preview")

        # 8 publish
        say("8 publish")
        if not st.done("publish"):
            reserved = st.d["version_doi"]
            rec = zen.publish(st.d["dep_id"])
            got = rec["doi"]
            same = got == reserved or (env == "sandbox" and got.split("/", 1)[1] == reserved.split("/", 1)[1])
            if not same:
                print(f"   ERROR: published DOI {got} differs from the DOI {reserved} written into the uploaded files")
                return 1
            if got != reserved:
                print(f"   note: sandbox registers {got} while the files say {reserved} (sandbox DOI prefix; production uses the same prefix in both)")
            st.d["record_id"] = rec["id"]
            st.d["version_doi"] = rec["doi"]
            st.d["concept_doi"] = rec["conceptdoi"]
            st.d["record_url"] = rec["links"]["html"]
            st.mark("publish")
        print(f"   published {st.d['record_url']}  DOI {st.d['version_doi']}  concept {st.d['concept_doi']}")

    # 9 ledger
    say("9 ledger")
    lpath = write_ledger(env, line, key, resolved, report, archive, st.d)
    st.mark("ledger")
    if env == "prod":
        from . import docsync
        entry = load_yaml(lpath)
        ctx = pk.context(line, resolved, report, project, env=env, version_doi=st.d["version_doi"], concept_doi=st.d["concept_doi"], archive=archive)
        paths = docsync.write_docs(ROOT, line, entry, ctx)
        run_check = __import__("scdoc.check", fromlist=["run"]).run()
        if run_check != 0:
            print("   docs-check failed after writing release files; not committing")
            return 1
        docsync.commit_and_tag(ROOT, line_id, key.replace("+", "-"), st.d["version_doi"], paths, push=push_docs)

    # 9b check the published record against the ledger
    say("9b check: published record vs ledger")
    from .checkrecord import check
    entry = load_yaml(ledger_dir(env) / line["id"] / f"{key}.yaml")
    problems = check(env, entry, rdir)
    for pr in problems:
        print("   PROBLEM:", pr)
    print("   record matches the ledger" if not problems else "   check FAILED")
    return 1 if problems else 0


def write_ledger(env: str, line: dict, key: str, resolved: dict, report: dict, archive, sd: dict) -> Path:
    import datetime as dt
    import yaml
    entry = {
        "line": line["id"], "repository": line["repository"], "tag": line["tag"], "status": "published",
        "digest_index": resolved["digest_index"], "platforms": resolved["platforms"], "image_id": report["inspect"]["image_id"],
        "archive": archive,
        "zenodo": {"env": env, "record_id": sd["record_id"], "version_doi": sd["version_doi"], "concept_doi": sd["concept_doi"]},
        "manual": f"images/{line['id']}/manual/", "release_note": f"images/{line['id']}/releases/{key.replace('+', '-')}/",
        "verified": {"date": dt.date.today().isoformat(), "smoke": report["smoke"]["image_user"]["result"], "smoke_uid4242_readonly": report["smoke"]["uid4242_readonly"]["result"], "scan": report["scan"].get("scan", "none") if report["scan"].get("scan") in ("pass", "fail") else "none"},
        "licence_policy": line["archive_policy"], "superseded_by": None,
    }
    if line.get("doc_revision"):
        entry.update(version_label=key, doc_revision=line["doc_revision"], supersedes=line["supersedes"], doc_revision_reason=line["doc_revision_reason"])
    path = ledger_dir(env) / line["id"] / f"{key}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(entry, sort_keys=False))
    print("   ledger:", path.relative_to(ROOT))
    return path
