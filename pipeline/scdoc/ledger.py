"""Ledger helpers shared by the release pipeline and docs-check: the freeze fingerprint of a published entry."""
from __future__ import annotations

import hashlib
import json


def frozen_digest(entry: dict) -> str:
    """SHA-256 of every field except `status` and `superseded_by` (those are the only fields allowed to change after publication)."""
    frozen = {k: v for k, v in entry.items() if k not in ("status", "superseded_by")}
    return hashlib.sha256(json.dumps(frozen, sort_keys=True, default=str).encode()).hexdigest()


def latest_entries(entries: list[dict]) -> dict:
    """(line, tag) -> the newest ledger entry (highest documentation revision) of that tag."""
    out: dict = {}
    for e in entries:
        k = (e["line"], e["tag"])
        if k not in out or int(e.get("doc_revision", 1)) > int(out[k].get("doc_revision", 1)):
            out[k] = e
    return out
