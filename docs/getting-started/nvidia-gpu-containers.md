# NVIDIA GPU containers

Images marked "GPU" need an NVIDIA GPU, a current NVIDIA driver on the host, and Docker with GPU support.

```bash
docker run --rm --gpus all nvidia/cuda:12.9.1-base-ubuntu24.04 nvidia-smi -L
```

- **Linux:** install the NVIDIA Container Toolkit and restart Docker.
- **Windows:** install the NVIDIA driver on Windows (not inside WSL) and use Docker Desktop with the WSL 2 backend.
- Each manual states the CUDA version of the image and which GPU generations were tested.
