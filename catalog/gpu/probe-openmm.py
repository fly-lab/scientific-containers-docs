"""Prints the OpenMM platforms and CUDA properties as JSON (run inside the free-energy image)."""
import json
import openmm as mm

d = {"kind": "openmm", "openmm": mm.version.version, "platforms": [mm.Platform.getPlatform(i).getName() for i in range(mm.Platform.getNumPlatforms())]}
if "CUDA" in d["platforms"]:
    p = mm.Platform.getPlatformByName("CUDA")
    d["cuda_properties"] = {k: p.getPropertyDefaultValue(k) for k in p.getPropertyNames()}
print(json.dumps(d))
