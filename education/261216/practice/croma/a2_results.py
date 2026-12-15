"""Practice A2: take the results out of a .croma file.

    python a2_results.py a1_depletion.croma

Prints k-eff of every state and writes three pictures next to the file:
    <stem>_k.png        k-eff against burnup
    <stem>_power.png    pin power map of the first state (the assembly, 17 x 17)
    <stem>_xs.png       thermal absorption cross section of every pin (group 4, 1/cm)
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import croma_tools as ct

path = sys.argv[1] if len(sys.argv) > 1 else "a1_depletion.croma"
stem = path.rsplit(".", 1)[0]
f = ct.open_croma(path)

# 1. k-eff of every state (and branch, if any)
rows = ct.list_cases(f)
burnup = [r[3] for r in rows if r[2] == "reference"]
keff = [r[4] for r in rows if r[2] == "reference"]
if len(burnup) > 1:
    plt.figure(figsize=(6, 4))
    plt.plot(burnup, keff, "o-", color="#1D3557")
    plt.xlabel("Burnup (GWd/tHM)")
    plt.ylabel("k-inf")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(stem + "_k.png", dpi=120)

# 2. pin power map: 0 where there is no fuel (guide tubes, instrument tube)
power = ct.pin_map(f, "power")
print(f"pin power: max {power.max():.4f}, min of fuel pins {power[power > 0].min():.4f}")
for name, data, label in (("power", np.where(power > 0, power, np.nan), "relative pin power"),
                          ("xs", ct.pin_map(f, "macro/absorption", group=4), "thermal Sigma_a (1/cm)")):
    plt.figure(figsize=(5.6, 4.8))
    plt.imshow(data, cmap="viridis")
    plt.colorbar(label=label)
    plt.title(f"{stem}: {label}, state 1")
    plt.xticks([])
    plt.yticks([])
    plt.tight_layout()
    plt.savefig(f"{stem}_{name}.png", dpi=120)
print("pictures:", ", ".join(f"{stem}_{n}.png" for n in (("k", "power", "xs") if len(burnup) > 1 else ("power", "xs"))))
