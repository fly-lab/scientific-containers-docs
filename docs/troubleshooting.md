# Troubleshooting

| Symptom | Check |
| --- | --- |
| `permission denied` on files you created | run with `-u "$(id -u):$(id -g)"` |
| `could not select device driver "" with capabilities: [[gpu]]` | install the NVIDIA Container Toolkit (Linux) or enable the WSL 2 backend and the host driver (Windows) |
| GPU works, then fails after a Windows driver update | `wsl --shutdown`, restart Docker Desktop |
| `exec format error` | the images are `linux/amd64` only |
| Different results on another machine | compare tag, digest, GPU, driver and thread counts, see [reproducibility](concepts/reproducibility.md) |
