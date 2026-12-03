"""CPU vs GPU comparison of ESM-2 embeddings in float32 (run inside the esm image with a GPU). Prints one JSON document."""
import json
import torch
from transformers import AutoTokenizer, EsmForMaskedLM

SEQS = [
    "MKTAYIAKQRQISFVKSHFSRQLEERLGLIEVQAPILSRVGDGTQDNLSGAEKAVQVKVKALPDAQFEVV",
    "GSSHHHHHHSSGLVPRGSHMASMTGGQQMGRGSEFELRRQACGRTRAPPPPPLRSGC",
    "MVLSPADKTNVKAAWGKVGAHAGEYGAEALERMFLSFPTTKTYFPHFDLSHGSAQVKGHGKKVADALTNAVAHVDDMPNALSALSDLHAHKLRVDPVNFKLLSHCLLVTLAAHLPAEFTPAVHASLDKFLASVSTVLTSKYR",
    "MSKGEELFTGVVPILVELDGDVNGHKFSVSGEGEGDATYGKLTLKFICTTGKLPVPWPTLVTTFSYGVQCFSRYPDHMKQHDFFKSAMPEGYVQERTIFFKDDGNYKTRAEVKFEGDTLVNRIELKGIDFKEDGNILGHKLEYNYNSHNVYIMADKQKNGIKVNFKIRHNIEDGSVQLADHYQQNTPIGDGPVLLPDNHYLSTQSALSKDPNEKRDHMVLLEFVTAAGITHGMDELYK",
    "MAHHHHHHVDDDDKMENLYFQGSMKVLAAGIVGGRLDFGRTMEQYFPAEEFAISMKGAQVDLALGARIGNLHDAFHVGGLWRLNVAGGKVSAVRYEFEGSTVRVNGITQKLEAMHR",
]
torch.backends.cuda.matmul.allow_tf32 = False
torch.backends.cudnn.allow_tf32 = False
out = {"kind": "esm2_cpu_vs_gpu", "dtype": "float32", "tf32_matmul": False, "torch": torch.__version__, "cuda": torch.version.cuda,
       "gpu": torch.cuda.get_device_name(0), "n_sequences": len(SEQS), "models": {}}
for name in ("facebook/esm2_t12_35M_UR50D", "facebook/esm2_t33_650M_UR50D"):
    tok = AutoTokenizer.from_pretrained(name)
    model = EsmForMaskedLM.from_pretrained(name).eval()
    res = {"max_abs_diff": 0.0, "min_cosine_token": 1.0, "min_cosine_mean_embedding": 1.0}
    for seq in SEQS:
        batch = tok([seq], return_tensors="pt")
        with torch.inference_mode():
            cpu = model.to("cpu")(**batch, output_hidden_states=True).hidden_states[-1].float()
            gpu = model.to("cuda")(**{k: v.to("cuda") for k, v in batch.items()}, output_hidden_states=True).hidden_states[-1].float().cpu()
        res["max_abs_diff"] = max(res["max_abs_diff"], float((cpu - gpu).abs().max()))
        res["min_cosine_token"] = min(res["min_cosine_token"], float(torch.nn.functional.cosine_similarity(cpu, gpu, dim=-1).min()))
        res["min_cosine_mean_embedding"] = min(res["min_cosine_mean_embedding"], float(torch.nn.functional.cosine_similarity(cpu.mean(1), gpu.mean(1), dim=-1).min()))
    res["max_abs_value"] = float(cpu.abs().max())
    out["models"][name.split("/")[1]] = res
    del model
print(json.dumps(out))
