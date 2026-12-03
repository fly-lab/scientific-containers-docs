"""Prints the PyTorch CUDA environment as JSON (run inside ml-qsar, esm or gnina)."""
import json
import torch

d = {"kind": "torch", "torch": torch.__version__, "cuda_build": torch.version.cuda, "cudnn": torch.backends.cudnn.version(),
     "cuda_available": torch.cuda.is_available(), "arch_list": torch.cuda.get_arch_list()}
if torch.cuda.is_available():
    d.update(gpu=torch.cuda.get_device_name(0), compute_capability=list(torch.cuda.get_device_capability(0)),
             memory_mib=torch.cuda.get_device_properties(0).total_memory // 2**20)
print(json.dumps(d))
