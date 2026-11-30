"""Fictitious OER data of two runs, in a simple CSV layout (EC-Lab column names), so the OER
notebook can be shown before real data exist. Nothing here was measured.

Protocol SOP-OER-003 (extended): Rs check, Cdl CVs 0.90-1.00 V vs RHE, polarisation 5 mV/s
1.0-1.7 V vs RHE, PEIS at 1.50 / 1.55 / 1.60 V vs RHE, Rs check at the end. 1 M KOH, Hg/HgO
reference (0.924 V vs RHE), geometric area 1 cm2. Potentials in the files are vs the reference,
as the potentiostat writes them; currents in mA.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
REF = 0.924  # Hg/HgO 1 M KOH vs RHE
E0 = 1.229
rng = np.random.default_rng(7)

SAMPLES = {
    "ST03-26r001": dict(
        sample="JK26s001-01", title="NiFe LDH on Ni foam", area=1.0,
        eta10=0.250, b=0.036, rs=0.42, rs_drift=0.03, cdl=2.6, q_n=0.90,
    ),
    "ST03-26r002": dict(
        sample="JK26s001-02", title="Ni on 316L steel", area=1.0,
        eta10=0.350, b=0.072, rs=0.48, rs_drift=0.09, cdl=0.8, q_n=0.88,
    ),
}


def j_of_eta(eta, p):
    """Faradaic current density (mA/cm2) at an iR-free overpotential (V)."""
    return 10.0 * 10 ** ((eta - p["eta10"]) / p["b"])


def j_at_applied(e_rhe, p, rs):
    """Solve E = E0 + eta + j*A*Rs (j in mA/cm2, Rs in ohm) for j by bisection."""
    lo, hi = np.full_like(e_rhe, -0.5), np.full_like(e_rhe, 0.8)
    for _ in range(60):
        mid = (lo + hi) / 2
        j = j_of_eta(mid, p)
        f = E0 + mid + j * p["area"] * rs / 1000 - e_rhe
        hi = np.where(f > 0, mid, hi)
        lo = np.where(f > 0, lo, mid)
    return j_of_eta((lo + hi) / 2, p)


def write(path: Path, header: list[str], cols: list[np.ndarray]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.column_stack(cols)
    np.savetxt(path, data, delimiter=",", header=",".join(header), comments="", fmt="%.6g")


def eis(p, e_rhe, rs, f):
    j = float(j_at_applied(np.array([e_rhe]), p, rs)[0])  # mA/cm2 at this applied E
    rct = p["b"] / (np.log(10) * j / 1000)  # ohm cm2 (Tafel slope / current)
    q = p["cdl"] / 1000 * 1.3  # F s^(n-1) cm-2, a bit above Cdl
    w = 2 * np.pi * f
    zc = 1 / (q * (1j * w) ** p["q_n"])
    z = (rs * p["area"] + rct * zc / (rct + zc)) / p["area"]
    z = z * (1 + rng.normal(0, 0.004, f.size)) + rng.normal(0, 0.002, f.size) * (1 + 1j)
    return z


for run, p in SAMPLES.items():
    out = HERE / run
    t = 0.0
    files = []
    # Rs check at the start (100 kHz - 1 kHz at 1.0 V vs RHE)
    for tag, rs in (("start", p["rs"]), ("end", p["rs"] * (1 + p["rs_drift"]))):
        f = np.logspace(5, 3, 21)
        z = eis({**p, "eta10": 5.0}, 1.0, rs, f)  # no faradaic current at 1.0 V
        name = f"{run}_Rs_{tag}.csv"
        write(out / name, ["freq/Hz", "Re(Z)/Ohm", "-Im(Z)/Ohm"], [f, z.real, -z.imag])
        files.append(name)
    # Cdl: CVs 0.90-1.00 V vs RHE, 3 cycles each, last kept
    for rate in (10, 20, 40, 60, 80, 100):
        e_up = np.linspace(0.90, 1.00, 101)
        e = np.concatenate([e_up, e_up[::-1]])
        sign = np.concatenate([np.ones(101), -np.ones(101)])
        j = sign * p["cdl"] * rate / 1000 * (1 + 0.15 * (1 - np.exp(-np.abs(e - 0.90) / 0.004)))
        j += 0.002 + rng.normal(0, 0.0015, e.size)
        tt = t + np.cumsum(np.full(e.size, 0.001 / (rate / 1000)))
        name = f"{run}_Cdl_{rate}mVs.csv"
        write(out / name, ["time/s", "Ewe/V", "<I>/mA"], [tt, e - REF, j * p["area"]])
        files.append(name)
    # polarisation 1.0 -> 1.7 -> 1.0 V vs RHE at 5 mV/s (capacitive current +- Cdl*rate)
    e_up = np.arange(1.0, 1.7 + 1e-9, 0.001)
    e = np.concatenate([e_up, e_up[::-1]])
    sign = np.concatenate([np.ones(e_up.size), -np.ones(e_up.size)])
    jf = j_at_applied(e, p, p["rs"] * (1 + p["rs_drift"] / 2))
    j = jf + sign * p["cdl"] * 0.005 + rng.normal(0, 0.02, e.size) * (1 + jf / 50)
    tt = np.arange(e.size) * 0.2
    name = f"{run}_polarisation_5mVs.csv"
    write(out / name, ["time/s", "Ewe/V", "<I>/mA"], [tt, e - REF, j * p["area"]])
    files.append(name)
    # PEIS at three potentials vs RHE
    for e_rhe in (1.50, 1.55, 1.60):
        f = np.logspace(5, -1, 61)
        z = eis(p, e_rhe, p["rs"] * (1 + p["rs_drift"] / 2), f)
        name = f"{run}_PEIS_{e_rhe:.2f}V.csv"
        write(out / name, ["freq/Hz", "Re(Z)/Ohm", "-Im(Z)/Ohm"], [f, z.real, -z.imag])
        files.append(name)
    meta = {
        "run": {
            "code": run,
            "title": f"OER extended, {p['title']}",
            "station": {"code": "ST-003", "name": "Electrocatalysis station 1"},
            "operator": "JK",
            "params": {"area_cm2": p["area"], "ref_vs_rhe_v": REF, "electrolyte": "1 M KOH"},
            "protocol": {"label": "SOP-OER-003 v02", "act": 100},
        },
        "experiment": {
            "code": "JK26e001",
            "title": "NiFe vs Ni electrodes for alkaline OER (DEMO)",
            "question": "Does Fe lower the OER overpotential at high current density?",
        },
        "samples": [{"code": p["sample"], "title": p["title"]}],
        "demo": "fictitious data, made by make_demo_data.py",
    }
    (out / "AMBER_run.json").write_text(json.dumps(meta, indent=2))
    files.append("AMBER_run.json")
    (out / "MANIFEST.txt").write_text("\n".join(files) + "\n")
    print(run, len(files), "files")
