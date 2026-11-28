"""plan: what is released, what is a draft, what is pending, per image line (reads the ledger, the saved state and the registry)."""
from __future__ import annotations

import json

from .common import CATALOG, ROOT, lines, load_yaml
from .registry import resolve


def run() -> int:
    bad = 0
    print(f"{'line':22} {'catalog tag':30} {'status':16} registry")
    for l in lines():
        cands = sorted((CATALOG / "ledger" / l["id"]).glob(f"{l['tag']}*.yaml")) if (CATALOG / "ledger" / l["id"]).is_dir() else []
        led = max(cands, key=lambda f: int(load_yaml(f).get("doc_revision", 1))) if cands else CATALOG / "ledger" / l["id"] / f"{l['tag']}.yaml"
        stf = ROOT / "state" / "prod" / l["id"] / f"{l['tag']}.json"
        if led.exists():
            e = load_yaml(led)
            status = e["status"] + (f" (doc{e['doc_revision']})" if e.get("doc_revision") else "")
            reg = "-"
            try:
                r = resolve(l["repository"], l["tag"])
                reg = "digest unchanged" if r["digest_index"] == e["digest_index"] else "DIGEST CHANGED (error)"
                bad += reg.startswith("DIGEST")
            except Exception as exc:
                reg = f"not found ({type(exc).__name__})"
        elif stf.exists():
            st = json.loads(stf.read_text())
            status = "draft" if "publish" not in st.get("done", []) else "published?"
            reg = f"stages: {','.join(st.get('done', []))}"
        else:
            status, reg = "pending", ""
        print(f"{l['id']:22} {l['tag']:30} {status:16} {reg}  [{l['archive_policy']}]")
    return 1 if bad else 0
