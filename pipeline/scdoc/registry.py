"""Stage 1 resolve: tag -> digest(s) from the registry. Never trusts a local tag."""
from __future__ import annotations

import json
import re

from .common import TAG_RE
from .sh import run


def resolve(repository: str, tag: str) -> dict:
    if not TAG_RE.match(tag):
        raise ValueError(f"{tag} is not an immutable release tag (does not match the tag grammar)")
    ref = f"{repository}:{tag}"
    info = run(["docker", "buildx", "imagetools", "inspect", ref], quiet=True).stdout
    m = re.search(r"^Digest:\s+(sha256:[0-9a-f]{64})", info, re.M)
    if not m:
        raise RuntimeError(f"cannot read digest of {ref}")
    top = m.group(1)
    raw = run(["docker", "buildx", "imagetools", "inspect", "--raw", f"{repository}@{top}"], quiet=True).stdout
    doc = json.loads(raw)
    platforms: dict[str, str] = {}
    attestations: list[str] = []
    if "manifests" in doc:  # index
        for mf in doc["manifests"]:
            plat = mf.get("platform", {})
            if mf.get("annotations", {}).get("vnd.docker.reference.type") == "attestation-manifest":
                attestations.append(mf["digest"])
            elif plat.get("os") and plat["os"] != "unknown":
                platforms[f"{plat['os']}/{plat['architecture']}"] = mf["digest"]
    else:  # single manifest
        platforms["linux/amd64"] = top
    return {"repository": repository, "tag": tag, "digest_index": top, "platforms": platforms, "attestations": attestations, "raw": raw}
