"""doctor: tools, credentials (read-only calls), disk, docker. Prints OK/FAIL per item; never prints secrets."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import requests

ENV_FILE = Path(os.environ.get("SCDOC_ENV", Path.home() / ".config" / "scdoc" / "env"))


def load_env() -> dict[str, str]:
    env = {}
    if ENV_FILE.is_file():
        for raw in ENV_FILE.read_text().splitlines():
            if "=" in raw and not raw.lstrip().startswith("#"):
                k, v = raw.split("=", 1)
                env[k.strip()] = v.strip()
    env.update({k: v for k, v in os.environ.items() if k.startswith(("ZENODO", "DOCKERHUB"))})
    return env


def _line(ok: bool, name: str, note: str = "") -> bool:
    print(f"  {'OK  ' if ok else 'FAIL'}  {name}{('  ' + note) if note else ''}")
    return ok


def run() -> int:
    env = load_env()
    good = True
    print("tools")
    for tool, required in (("docker", True), ("git", True), ("gh", True), ("gzip", True), ("jq", False), ("syft", False), ("trivy", False), ("pigz", False), ("skopeo", False)):
        ok = shutil.which(tool) is not None
        good &= _line(ok or not required, tool, "" if ok else ("missing" if required else "missing (optional)"))
    print("credentials file")
    if ENV_FILE.is_file():
        mode = oct(ENV_FILE.stat().st_mode & 0o777)
        good &= _line(mode == "0o600", f"{ENV_FILE} permissions", mode)
    else:
        good &= _line(False, "env file", f"{ENV_FILE} not found")
    for key in ("ZENODO_SANDBOX_TOKEN", "ZENODO_TOKEN", "DOCKERHUB_USER", "DOCKERHUB_TOKEN"):
        good &= _line(bool(env.get(key)) and env.get(key) != "paste-here", key, "set" if env.get(key) else "empty")
    print("Zenodo (read-only list call)")
    for name, host, key in (("sandbox", "https://sandbox.zenodo.org", "ZENODO_SANDBOX_TOKEN"), ("production", "https://zenodo.org", "ZENODO_TOKEN")):
        try:
            r = requests.get(f"{host}/api/deposit/depositions", params={"size": 1}, headers={"Authorization": f"Bearer {env.get(key, '')}"}, timeout=30)
            good &= _line(r.status_code == 200, f"{name} token", f"HTTP {r.status_code}")
        except requests.RequestException as exc:
            good &= _line(False, f"{name} token", type(exc).__name__)
    print("GitHub")
    gh = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True)
    good &= _line(gh.returncode == 0, "gh auth status")
    print("docker")
    d = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True)
    good &= _line(d.returncode == 0, "docker daemon", d.stdout.strip())
    free = shutil.disk_usage(Path.home()).free / 2**30
    good &= _line(free > 100, "free disk", f"{free:.0f} GiB")
    print("doctor:", "all required checks passed" if good else "problems found")
    return 0 if good else 1
