#!/usr/bin/env bash
# SHA-256 of the cached ESM-2 weight files and tokenizer files (run inside the esm image). Prints one JSON document.
set -eu
python3 - <<'PY'
import glob, hashlib, json, os
out = {"kind": "esm_weights"}
for d in sorted(glob.glob("/opt/hf-cache/hub/models--facebook--esm2_*/snapshots/*")):
    model = d.split("/")[-3].replace("models--", "").replace("--", "/")
    files = {}
    for f in sorted(os.listdir(d)):
        p = os.path.realpath(os.path.join(d, f))
        h = hashlib.sha256()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        files[f] = h.hexdigest()
    out[model] = {"revision": d.split("/")[-1], "sha256": files}
print(json.dumps(out))
PY
