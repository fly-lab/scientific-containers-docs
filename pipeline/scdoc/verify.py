"""Stage 2 verify: pull by digest, collect facts from inside the image, run tests, scan for leaks and vulnerabilities."""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from .sh import CmdError, run

SECRET_PATTERNS = [
    r"gh[pousr]_[A-Za-z0-9]{20,}", r"github_pat_[A-Za-z0-9_]{20,}", r"AKIA[0-9A-Z]{16}",
    r"(?i)(password|passwd|secret|api[_-]?key|token)\s*[=:]\s*['\"]?[A-Za-z0-9/+_.-]{8,}",
    r"Bearer\s+[A-Za-z0-9._-]{20,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
]
PRIVATE_HINTS = [r"/home/(?!buildd/)[a-z]", r"fly_md_gromacs", r"Lablab", r"\.docs/", r"C:\\Users"]


def gpu_available() -> bool:
    return shutil.which("nvidia-smi") is not None and run(["nvidia-smi", "-L"], check=False, quiet=True).returncode == 0


def pull(repository: str, digest: str, platform: str = "linux/amd64") -> str:
    ref = f"{repository}@{digest}"
    run(["docker", "pull", "--platform", platform, ref])
    return ref


def inspect(ref: str) -> dict:
    d = json.loads(run(["docker", "image", "inspect", ref], quiet=True).stdout)[0]
    cfg = d["Config"]
    return {"image_id": d["Id"], "size": d["Size"], "architecture": d["Architecture"], "os": d["Os"], "user": cfg.get("User", ""),
            "entrypoint": cfg.get("Entrypoint"), "cmd": cfg.get("Cmd"), "workdir": cfg.get("WorkingDir"), "labels": cfg.get("Labels") or {}, "env_names": sorted(e.split("=", 1)[0] for e in cfg.get("Env", []))}


def history_scan(ref: str) -> dict:
    hist = run(["docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", ref], quiet=True).stdout
    secrets = [p for p in SECRET_PATTERNS if re.search(p, hist)]
    private = [p for p in PRIVATE_HINTS if re.search(p, hist)]
    return {"secret_hits": secrets, "private_hits": private, "layers": hist.count("\n")}


FACTS_SH = r"""
echo '### os-release'; cat /etc/os-release 2>/dev/null | head -4
if command -v dpkg-query >/dev/null 2>&1; then echo '### dpkg packages'; dpkg-query -W -f='${Package}=${Version}\n' | sort; fi
if [ -f /opt/conda/lock.explicit.txt ]; then echo '### conda explicit lock (/opt/conda/lock.explicit.txt)'; grep -E '^https' /opt/conda/lock.explicit.txt | sed 's#.*/##' | sort; fi
if command -v pip >/dev/null 2>&1; then echo '### pip packages'; pip list --format=freeze 2>/dev/null | sort; fi
"""


def facts(ref: str) -> str:
    p = run(["docker", "run", "--rm", "--entrypoint", "sh", ref, "-c", FACTS_SH], check=False, quiet=True)
    return p.stdout


def licences_text(ref: str) -> str:
    sh = r"""for f in /usr/share/doc/*/copyright; do echo "=== $f"; cat "$f"; echo; done 2>/dev/null
for d in /opt/conda/licenses /usr/share/doc/*/license* /usr/share/licenses; do [ -e "$d" ] && echo "(licence files present: $d)"; done 2>/dev/null; true"""
    return run(["docker", "run", "--rm", "--entrypoint", "sh", ref, "-c", sh], check=False, quiet=True).stdout


def _smoke_cmd(ref: str, line: dict, *, readonly: bool, gpu: bool) -> tuple[list[str], str]:
    """Build the docker command of the smoke test and the regex its output must match (empty = exit code only)."""
    base = ["docker", "run", "--rm"]
    if gpu:
        base += ["--gpus", "all", "-e", "SMOKE_GPU=1"]
    if readonly:
        base += ["--read-only", "--tmpfs", "/tmp:exec", "-u", "4242:4242"]
    sm = line.get("smoke")
    if sm and sm.get("script"):
        from .common import CATALOG
        d = CATALOG / "smoke"
        return base + ["--entrypoint", "bash", "-v", f"{d}:/opt/scdoc-smoke:ro", ref, f"/opt/scdoc-smoke/{sm['script']}"], sm.get("expect", "SMOKE-OK")
    has_script = run(["docker", "run", "--rm", "--entrypoint", "sh", ref, "-c", "test -f /opt/tests/smoke.sh"], check=False, quiet=True).returncode == 0
    if has_script:
        return base + ["--entrypoint", "bash", ref, "/opt/tests/smoke.sh"], ""
    if sm and sm.get("cmd"):
        cmd = list(base)
        if sm.get("entrypoint") is not None:
            cmd += ["--entrypoint", sm["entrypoint"] or ""]
        return cmd + [ref] + sm["cmd"], sm["expect"]
    return [], ""


def smoke(ref: str, line: dict) -> dict:
    gpu = bool(line.get("gpu")) and gpu_available()
    out: dict = {"gpu_used": gpu}
    for key, ro in (("image_user", False), ("uid4242_readonly", True)):
        cmd, expect = _smoke_cmd(ref, line, readonly=ro, gpu=gpu)
        if not cmd:
            out[key] = {"result": "none", "log": "no smoke test available"}
            continue
        if line.get("gpu") and not gpu:
            out[key] = {"result": "none", "log": "GPU image but no GPU available on this host"}
            continue
        p = run(cmd, check=False, quiet=True)
        text = p.stdout + p.stderr
        ok = p.returncode == 0 and (not expect or re.search(expect, text, re.M) is not None)
        out[key] = {"result": "pass" if ok else "fail", "log": text[-6000:], "command": " ".join(cmd)}
    return out


def trivy(ref: str, outdir: Path) -> dict:
    """Vulnerability and secret scan plus SPDX SBOM through the Trivy image (reads the image from the local Docker)."""
    cache = Path.home() / ".cache" / "trivy"
    cache.mkdir(parents=True, exist_ok=True)
    outdir.mkdir(parents=True, exist_ok=True)
    import os
    sock_gid = str(os.stat("/var/run/docker.sock").st_gid)
    base = ["docker", "run", "--rm", "-u", f"{os.getuid()}:{os.getgid()}", "--group-add", sock_gid, "-e", "HOME=/tmp",
            "-v", "/var/run/docker.sock:/var/run/docker.sock", "-v", f"{cache}:/cache", "-v", f"{outdir}:/out", "aquasec/trivy:latest", "--cache-dir", "/cache"]
    res = {"scan": "error", "sbom": "error"}
    p = run(base + ["image", "--quiet", "--scanners", "vuln,secret", "--severity", "CRITICAL,HIGH", "--ignore-unfixed", "--format", "json", "--output", "/out/trivy.json", ref], check=False, quiet=True)
    if p.returncode == 0 and (outdir / "trivy.json").is_file():
        data = json.loads((outdir / "trivy.json").read_text())
        vulns = [v for r in data.get("Results", []) for v in r.get("Vulnerabilities", []) or []]
        secrets = [s for r in data.get("Results", []) for s in r.get("Secrets", []) or []]
        res.update(scan="fail" if secrets else "pass", fixable_critical_high=len(vulns), secrets=len(secrets))
    else:
        res["scan_error"] = (p.stderr or p.stdout)[-800:]
    p = run(base + ["image", "--quiet", "--format", "spdx-json", "--output", "/out/sbom.spdx.json", ref], check=False, quiet=True)
    if p.returncode == 0 and (outdir / "sbom.spdx.json").is_file():
        res["sbom"] = "ok"
    else:
        res["sbom_error"] = (p.stderr or p.stdout)[-800:]
    return res


def verify(repository: str, resolved: dict, line: dict, workdir: Path, *, skip_scan: bool = False) -> dict:
    ref = pull(repository, resolved["platforms"]["linux/amd64"] if "linux/amd64" in resolved["platforms"] else resolved["digest_index"])
    meta = inspect(ref)
    report = {"ref": ref, "inspect": meta, "history": history_scan(ref), "smoke": smoke(ref, line)}
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / "software-versions.txt").write_text(facts(ref))
    (workdir / "THIRD_PARTY_LICENSES.txt").write_text(f"Declared licences of this image line (catalog):\n{line['licences']}\n\nThe text below is copied from the image (/usr/share/doc/*/copyright and licence folders).\n\n" + licences_text(ref))
    report["scan"] = {"scan": "skipped", "sbom": "skipped"} if skip_scan else trivy(ref, workdir)
    (workdir / "verify-report.json").write_text(json.dumps(report, indent=2))
    return report


def gate(report: dict, line: dict) -> list[str]:
    """Return the list of blocking problems (empty = verified)."""
    problems = []
    if report["history"]["secret_hits"]:
        problems.append(f"possible secret in image history: {report['history']['secret_hits']}")
    if report["history"]["private_hits"]:
        problems.append(f"private path or project name in image history: {report['history']['private_hits']}")
    for key, v in report["smoke"].items():
        if isinstance(v, dict) and v.get("result") == "fail":
            problems.append(f"smoke test failed ({key})")
    if report["smoke"]["image_user"]["result"] == "none" and not line.get("gpu"):
        problems.append("no smoke test available for this line (add `smoke` to catalog/images.yaml)")
    sc = report["scan"]
    if sc.get("scan") == "fail":
        problems.append(f"secret scan found {sc.get('secrets')} secret(s)")
    if sc.get("scan") == "error":
        problems.append("vulnerability/secret scan could not run (use --skip-scan to override)")
    if sc.get("sbom") == "error":
        problems.append("SBOM could not be generated (use --skip-scan to override)")
    return problems
