"""Phonon dispersion of silicon with ensemble uncertainty using kaldo.

Builds a small committee of independent PET-MAD models (XS and S), computes the
phonon dispersion for each with kaldo, and reports the mean and standard deviation
of the phonon frequencies across the committee via kaldo.PhononsEnsemble.

This demonstrates the kaldo ensemble API with independent models. The full
calibrated committee (e.g. 128 last-layer prediction-rigidity heads evaluated
batched via i-PI) is available through uqphonon
(https://github.com/ppegolo/uqphonon); see the README.

Requires kaldo >= 2.2.0 (for PhononsEnsemble and force-constant symmetrization)
and UPET (https://github.com/lab-cosmo/upet).
"""
import numpy as np
import matplotlib.pyplot as plt
from ase.build import bulk
from ase.constraints import FixSymmetry
from ase.filters import StrainFilter
from ase.optimize import BFGS

from upet.ase import UPETCalculator
from kaldo.ensemble import PhononsEnsemble
import kaldo.controllers.plotter as plotter


def save_ensemble(path, ensemble, atoms, supercell, observables=("frequency",), **meta):
    """Write one .npz holding everything needed to rebuild or re-analyse the ensemble.

    second            (n_members, ...) symmetrized 2nd-order force constants, eV/A^2
    <obs>_members     (n_members, n_k, n_modes) per-member values
    <obs>_mean/_std   aggregated values, as returned by ensemble.mean_std
    numbers/positions/cell/pbc/supercell   the relaxed unit cell the IFCs belong to
    meta              any extra scalars / small arrays (kpts, delta_shift, labels ...)
    """
    data = {
        "second": np.stack([np.asarray(m.forceconstants.second.value)
                            for m in ensemble.members]),
        "numbers": atoms.get_atomic_numbers(),
        "positions": atoms.get_positions(),
        "cell": np.asarray(atoms.cell),
        "pbc": atoms.pbc,
        "supercell": np.asarray(supercell),
    }
    for obs in observables:
        stacked = np.stack([np.asarray(getattr(m, obs)) for m in ensemble.members])
        data[f"{obs}_members"] = stacked
        data[f"{obs}_mean"] = stacked.mean(axis=0)
        data[f"{obs}_std"] = stacked.std(axis=0)
    for key, val in meta.items():
        data[f"meta_{key}"] = np.asarray(val)
    np.savez_compressed(path, **data)


DEVICE = "cpu"
SUPERCELL = [3, 3, 3]
KPTS = [15, 15, 15]
DELTA_SHIFT = 3e-2
TEMPERATURE = 300
MODELS = ["pet-mad-xs", "pet-mad-s"]
OUTPUT = "si_ensemble.npz"

# Independent committee members: the XS and S PET-MAD variants.
members = [
    UPETCalculator(model="pet-mad-xs", device=DEVICE, dtype="float32", version="1.5.0"),
    UPETCalculator(model="pet-mad-s", device=DEVICE, dtype="float32", version="1.5.0"),
]

# Relax with the first model, keeping the diamond cubic symmetry.
atoms = bulk("Si", "diamond", a=5.43)
atoms.calc = members[0]
atoms.set_constraint(FixSymmetry(atoms))
BFGS(StrainFilter(atoms), logfile=None).run(fmax=1e-4)
atoms.set_constraint(None)

# One finite-difference calculation per member, force constants symmetrized per
# member, then aggregated.
ensemble = PhononsEnsemble.from_calculators(
    atoms, SUPERCELL, members,
    delta_shift=3e-2, symmetrize=True,
    kpts=KPTS, temperature=300, storage="memory",
)

mean, std = ensemble.mean_std("frequency")

# Save force constants, relaxed cell, per-member frequencies and settings.
# This replaces np.save('ensemble.npy', ensemble).
save_ensemble(
    OUTPUT, ensemble, atoms, SUPERCELL,
    kpts=KPTS, delta_shift=DELTA_SHIFT, temperature=TEMPERATURE, labels=MODELS,
)
print("mean frequency shape:", mean.shape)
print("max frequency std over the k-point mesh (THz):", float(std.max()))
