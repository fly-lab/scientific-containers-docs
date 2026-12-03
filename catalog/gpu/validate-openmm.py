"""OpenMM forces and energy on Reference (double), CPU and CUDA (single, mixed, double) for a TIP3P water box with PME (run inside the free-energy image)."""
import json
import numpy as np
import openmm as mm
from openmm import app, unit

ff = app.ForceField("amber14-all.xml", "amber14/tip3p.xml")
mod = app.Modeller(app.Topology(), [])
mod.addSolvent(ff, model="tip3p", boxSize=mm.Vec3(2.5, 2.5, 2.5) * unit.nanometer)
system = ff.createSystem(mod.topology, nonbondedMethod=app.PME, nonbondedCutoff=0.9 * unit.nanometer, constraints=app.HBonds, rigidWater=True)
pos = mod.positions


def evaluate(platform, props):
    ctx = mm.Context(system, mm.VerletIntegrator(0.002), mm.Platform.getPlatformByName(platform), props)
    ctx.setPositions(pos)
    st = ctx.getState(getForces=True, getEnergy=True)
    f = st.getForces(asNumpy=True).value_in_unit(unit.kilojoule_per_mole / unit.nanometer)
    return float(st.getPotentialEnergy().value_in_unit(unit.kilojoule_per_mole)), np.array(f)


e0, f0 = evaluate("Reference", {})
norm = float(np.sqrt((f0 ** 2).sum(axis=1).mean()))
rows = {}
for label, platform, props in (("CPU", "CPU", {}), ("CUDA_single", "CUDA", {"Precision": "single"}), ("CUDA_mixed", "CUDA", {"Precision": "mixed"}), ("CUDA_double", "CUDA", {"Precision": "double"})):
    e, f = evaluate(platform, props)
    rows[label] = {"energy_diff_kj_mol": e - e0, "energy_rel_diff": abs(e - e0) / abs(e0), "force_rms_diff_rel": float(np.sqrt(((f - f0) ** 2).sum(axis=1).mean()) / norm),
                   "force_max_abs_diff": float(np.abs(f - f0).max())}
e1, f1 = evaluate("CUDA", {"Precision": "mixed"})
e2, f2 = evaluate("CUDA", {"Precision": "mixed"})
print(json.dumps({"kind": "openmm_platforms", "openmm": mm.version.version, "system": f"TIP3P water box, {system.getNumParticles()} particles, PME, cutoff 0.9 nm", "reference_energy_kj_mol": e0,
                  "reference_force_rms": norm, "platforms_vs_reference": rows, "cuda_mixed_repeat_energy_diff": e2 - e1, "cuda_mixed_repeat_force_max_diff": float(np.abs(f2 - f1).max())}))
