"""CPU vs GPU comparison of ADMET-AI predictions (run inside the ml-qsar image with a GPU). Prints one JSON document."""
import json
import os
import subprocess
import sys

SMILES = ["CCO", "CC(=O)Oc1ccccc1C(=O)O", "CN1C=NC2=C1C(=O)N(C(=O)N2C)C", "CC(C)Cc1ccc(cc1)C(C)C(=O)O", "c1ccc2c(c1)ccc1ccccc12",
          "CC12CCC3C(C1CCC2O)CCC4=CC(=O)CCC34C", "OC(=O)c1ccccc1O", "CCN(CC)CCNC(=O)c1ccc(N)cc1", "C1CCCCC1", "NC(=O)c1ccccc1"]


def predict():
    from admet_ai import ADMETModel
    import torch
    df = ADMETModel(include_physchem=False, drugbank_path=None, num_workers=0).predict(SMILES)
    return {"device": "cuda" if torch.cuda.is_available() else "cpu", "columns": list(df.columns), "values": df.to_numpy().tolist()}


if len(sys.argv) > 1 and sys.argv[1] == "predict":
    print(json.dumps(predict()))
    sys.exit(0)

env_cpu = dict(os.environ, CUDA_VISIBLE_DEVICES="")
res = {}
for label, env in (("cpu", env_cpu), ("gpu", dict(os.environ))):
    p = subprocess.run([sys.executable, __file__, "predict"], capture_output=True, text=True, env=env)
    res[label] = json.loads(p.stdout.strip().splitlines()[-1])
cpu, gpu = res["cpu"]["values"], res["gpu"]["values"]
diffs = [abs(a - b) for r1, r2 in zip(cpu, gpu) for a, b in zip(r1, r2)]
print(json.dumps({"kind": "admet_ai_cpu_vs_gpu", "n_molecules": len(SMILES), "n_endpoints": len(res["cpu"]["columns"]), "cpu_device": res["cpu"]["device"], "gpu_device": res["gpu"]["device"],
                  "max_abs_diff": max(diffs), "mean_abs_diff": sum(diffs) / len(diffs)}))
