"""Zenodo deposit REST API client (legacy /api/deposit/depositions interface). Only the calls the pipeline needs."""
from __future__ import annotations

import hashlib
import time
from pathlib import Path

import requests

HOSTS = {"sandbox": "https://sandbox.zenodo.org", "prod": "https://zenodo.org"}


class ZenodoError(RuntimeError):
    pass


class Zenodo:
    def __init__(self, env: str, token: str):
        if env not in HOSTS:
            raise ValueError(env)
        self.env, self.host = env, HOSTS[env]
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {token}"

    def _req(self, method: str, path: str, *, ok=(200, 201, 202, 204), retries: int = 3, **kw):
        url = path if path.startswith("http") else f"{self.host}{path}"
        for attempt in range(retries):
            try:
                r = self.s.request(method, url, timeout=kw.pop("timeout", 120), **kw)
            except requests.RequestException as exc:
                if attempt == retries - 1:
                    raise ZenodoError(f"{method} {url}: {type(exc).__name__}") from exc
                time.sleep(2 ** attempt * 3)
                continue
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(2 ** attempt * 5)
                continue
            if r.status_code not in ok:
                raise ZenodoError(f"{method} {url} -> HTTP {r.status_code}: {r.text[:600]}")
            return r
        raise ZenodoError(f"{method} {url}: gave up after {retries} attempts")

    def get(self, dep_id) -> dict:
        return self._req("GET", f"/api/deposit/depositions/{dep_id}").json()

    def create(self, metadata: dict) -> dict:
        dep = self._req("POST", "/api/deposit/depositions", json={}).json()
        return self.update_metadata(dep["id"], metadata)

    def update_metadata(self, dep_id, metadata: dict) -> dict:
        md = dict(metadata)
        md["prereserve_doi"] = True
        return self._req("PUT", f"/api/deposit/depositions/{dep_id}", json={"metadata": md}).json()

    def new_version(self, record_id, keep=()) -> dict:
        r = self._req("POST", f"/api/deposit/depositions/{record_id}/actions/newversion").json()
        draft = self._req("GET", r["links"]["latest_draft"]).json()
        for f in self._req("GET", f"/api/deposit/depositions/{draft['id']}/files").json():
            if f["filename"] in keep:
                continue   # inherited unchanged file (for example the image archive of a documentation revision): no re-upload
            self._req("DELETE", f"/api/deposit/depositions/{draft['id']}/files/{f['id']}")
        return self.get(draft["id"])

    def files(self, dep_id) -> list[dict]:
        return self._req("GET", f"/api/deposit/depositions/{dep_id}/files").json()

    @staticmethod
    def md5(path: Path) -> str:
        h = hashlib.md5()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        return h.hexdigest()

    def upload(self, dep: dict, path: Path, attempts: int = 3) -> dict:
        bucket = dep["links"]["bucket"]
        want = self.md5(path)
        for attempt in range(attempts):
            with open(path, "rb") as fh:
                r = self._req("PUT", f"{bucket}/{path.name}", data=fh, timeout=7200, retries=1)
            got = r.json().get("checksum", "").replace("md5:", "")
            if got == want:
                return {"name": path.name, "md5": want, "bytes": path.stat().st_size}
            time.sleep(5)
        raise ZenodoError(f"checksum mismatch after upload of {path.name}: local md5 {want}, Zenodo {got}")

    def publish(self, dep_id) -> dict:
        return self._req("POST", f"/api/deposit/depositions/{dep_id}/actions/publish", timeout=600).json()

    def delete_draft(self, dep_id) -> None:
        self._req("DELETE", f"/api/deposit/depositions/{dep_id}")


def metadata_for(ctx: dict, description_html: str, *, version_label: str | None = None) -> dict:
    line, project = ctx["line"], ctx["project"]
    creators = []
    for a in ctx["authors"]:
        c = {"name": a.get("name_zenodo") or f"{a['family_name']}, {a['given_names']}"}
        if a.get("affiliation"):
            c["affiliation"] = a["affiliation"]
        if a.get("orcid"):
            c["orcid"] = a["orcid"]
        creators.append(c)
    related = [
        {"relation": "isDocumentedBy", "identifier": ctx["manual_url"], "scheme": "url", "resource_type": "other"},
        {"relation": "isIdenticalTo", "identifier": f"https://hub.docker.com/r/{line['repository']}/tags?name={line['tag']}", "scheme": "url", "resource_type": "software"},
    ]
    return {
        "upload_type": "software", "title": ctx["title"], "creators": creators, "description": description_html,
        "version": version_label or line["tag"], "keywords": ctx["keywords"], "access_right": "open",
        "license": "other-open", "language": project.get("language", "eng"), "publication_date": ctx["date"],
        "related_identifiers": related,
        "notes": "Executable container image record. The build recipe is not distributed; see THIRD_PARTY_LICENSES.txt and the manual for licences and the source offer.",
    }
