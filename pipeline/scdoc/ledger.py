"""Ledger helpers shared by the release pipeline and docs-check: the freeze fingerprint of a published entry."""
from __future__ import annotations

import hashlib
import json


def frozen_digest(entry: dict) -> str:
    """SHA-256 of every field except `status` and `superseded_by` (those are the only fields allowed to change after publication)."""
    frozen = {k: v for k, v in entry.items() if k not in ("status", "superseded_by")}
    return hashlib.sha256(json.dumps(frozen, sort_keys=True, default=str).encode()).hexdigest()
