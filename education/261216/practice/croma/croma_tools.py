"""Small helpers to read a .croma file (HDF5) for the practice.

    import croma_tools as ct
    f = ct.open_croma("a1_essm.croma")
    ct.list_cases(f)                         # state, case, branch, burnup, k-eff
    p = ct.pin_map(f, "power")               # one assembly as a 2-D pin map (17 x 17)
    q = ct.core_map(f, "power")              # every assembly of a core, side by side

File layout (state_SSS/case_CCC/plane_001/assembly_AAA/...):
    case attributes   keff, burnup (on the state), branch, boron, fuel_temp, mod_temp, fxy, ...
    solution/         power (pin), flux (pin, group), burnup (pin), surface_* (pin, face, group)
    macro/            absorption, nu_fission, kappa_fission, transport, scattering (pin, group[, group])
    micro/            nuclide-wise cross sections and number densities
"""
import h5py
import numpy as np


def open_croma(path):
    return h5py.File(path, "r")


def list_cases(f):
    """Print and return (state, case, branch, burnup GWd/tHM, keff) of every calculation in the file."""
    rows = []
    for s in sorted(k for k in f if k.startswith("state_")):
        burnup = float(f[s].attrs["burnup_cumulative"])
        for c in sorted(f[s]):
            a = f[s][c].attrs
            rows.append((s, c, str(a["branch"]), burnup, float(a["keff"])))
    for r in rows:
        print(f"{r[0]}  {r[1]}  {r[2]:<22s} {r[3]:7.2f} GWd/tHM   k = {r[4]:.6f}")
    return rows


def _octant_to_full(values, n):
    """A 1/8-assembly pin list (CROMA order: rows r = 1..m from the centre, columns c = r..m) to an n x n map."""
    m = (n + 1) // 2
    order = [(r, c) for r in range(1, m + 1) for c in range(r, m + 1)]
    index = {rc: k for k, rc in enumerate(order)}
    full = np.empty((n, n) + values.shape[1:], values.dtype)
    for j in range(n):
        for i in range(n):
            a, b = abs(j - (m - 1)) + 1, abs(i - (m - 1)) + 1
            full[j, i] = values[index[(min(a, b), max(a, b))]]
    return full


def pin_map(f, quantity="power", state=1, case=1, assembly=1, group=None):
    """One assembly as an (n x n) map: quantity is a solution/ dataset (power, flux, burnup) or macro/<xs>.

    group (1-based) picks one energy group of a (pin, group) quantity.
    """
    n = int(f["header/geometry"].attrs["npinx"])
    node = f[f"state_{state:03d}/case_{case:03d}/plane_001/assembly_{assembly:03d}"]
    path = quantity if "/" in quantity else f"solution/{quantity}"
    values = node[path][()]
    if group is not None:
        values = values[:, group - 1]
    if values.shape[0] == n * n:
        return values.reshape((n, n) + values.shape[1:])
    return _octant_to_full(values, n)


def _placement(f):
    """{assembly number: (row, col, id)} from the header (rows and columns as the deck's lp_map writes them)."""
    g = f["header/geometry/assemblies"]
    return {int(k.split("_")[1]): (int(g[k].attrs["row"]), int(g[k].attrs["col"]), str(g[k].attrs["id"])) for k in g}


def core_map(f, quantity="power", state=1, case=1, group=None):
    """Every assembly of a core deck side by side, laid out as the deck's lp_map (NaN where there is none)."""
    n = int(f["header/geometry"].attrs["npinx"])
    where = _placement(f)
    ny = max(r for r, _, _ in where.values())
    nx = max(c for _, c, _ in where.values())
    out = np.full((ny * n, nx * n), np.nan)
    for a, (row, col, _) in where.items():
        out[(row - 1) * n:row * n, (col - 1) * n:col * n] = pin_map(f, quantity, state, case, a, group)
    return out


def assembly_ids(f):
    """The lp_map of assembly ids, as written in the deck."""
    where = _placement(f)
    ny = max(r for r, _, _ in where.values())
    nx = max(c for _, c, _ in where.values())
    lp = [["" for _ in range(nx)] for _ in range(ny)]
    for row, col, name in where.values():
        lp[row - 1][col - 1] = name
    return lp


def assembly_power(f, state=1, case=1):
    """Assembly-average power map (mean of the pin powers of the fuel pins), laid out as the lp_map."""
    n = int(f["header/geometry"].attrs["npinx"])
    where = _placement(f)
    ny = max(r for r, _, _ in where.values())
    nx = max(c for _, c, _ in where.values())
    out = np.full((ny, nx), np.nan)
    for a, (row, col, _) in where.items():
        p = pin_map(f, "power", state, case, a)
        if np.any(p > 0):
            out[row - 1, col - 1] = p[p > 0].mean()
    return out
