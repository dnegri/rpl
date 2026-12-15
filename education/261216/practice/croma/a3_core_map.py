"""Practice A3: k-eff, assembly power and pin power of a 2-D core run.

    python a3_core_map.py a3_core.croma

Prints k-eff and the assembly power map (the same numbers as the .out table
"NORMALIZED 2D ASSEMBLY POWER DISTRIBUTION") and writes <stem>_pins.png, the pin power of the quarter core.
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import croma_tools as ct

path = sys.argv[1] if len(sys.argv) > 1 else "a3_core.croma"
stem = path.rsplit(".", 1)[0]
f = ct.open_croma(path)

ct.list_cases(f)
ids = ct.assembly_ids(f)
ap = ct.assembly_power(f)
print("\nassembly power (id: power)")
for row_ids, row_p in zip(ids, ap):
    print("  " + "  ".join(f"{i:>3s}:{p:6.3f}" if not np.isnan(p) else f"{i:>3s}:   -  " for i, p in zip(row_ids, row_p) if i))

pins = ct.core_map(f, "power")
pins[pins <= 0] = np.nan            # reflector and guide tubes
print(f"\npeak pin power {np.nanmax(pins):.3f}")
plt.figure(figsize=(7, 6))
plt.imshow(pins, cmap="inferno")
plt.colorbar(label="relative pin power")
n = int(f["header/geometry"].attrs["npinx"])
for k in range(1, pins.shape[0] // n):
    plt.axhline(k * n - 0.5, color="white", lw=0.4)
    plt.axvline(k * n - 0.5, color="white", lw=0.4)
plt.title(f"{stem}: pin power, quarter core")
plt.xticks([])
plt.yticks([])
plt.tight_layout()
plt.savefig(stem + "_pins.png", dpi=120)
print("picture:", stem + "_pins.png")
