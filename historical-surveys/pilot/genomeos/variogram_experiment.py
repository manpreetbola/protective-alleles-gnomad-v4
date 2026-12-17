#!/usr/bin/env python3
"""variogram_experiment: is the atlas's fitted correlation range the one the survey data show?

GenomeOS fits a Matérn-5/2 Gaussian process to allele-frequency observations and reports a lengthscale as
`correlation_range_km`: 547.1 km for G6PD deficiency and 680.3 km for HbS in the v3 artifacts. That number
sets how far the fitted surface carries information: in a Matérn-5/2 kernel, correlation at the lengthscale
is about 0.52, and the model's data-support mask uses a multiple of it.

Nobody has checked it against the spatial correlation in the observations themselves. That is the experiment.

Method (straight spatial statistics, no new model):
  1. Take the survey observations the fit is built from.
     G6PD: male hemizygous frequency, number_males_deficient / number_males (what map_g6pd.py uses).
     HbS: allele frequency, (hbas + 2 * hbss) / (2 * (hbaa + hbas + hbss)).
  2. Every pair within 3000 km, great-circle distance.
  3. Empirical semivariance per distance bin: gamma(h) = 0.5 * mean((p_i - p_j)^2).
  4. Fit gamma(h) = c0 + c * (1 - rho_M52(h; ell)) to get an effective lengthscale ell, and read off
     the distance at which the empirical correlation has fallen to 0.5.
  5. Compare ell with the fitted correlation_range_km.

Caveats stated in the write-up: the variogram assumes second-order stationarity, the sampling is
cluster-weighted (dense where surveys were done), and the sampling noise enters the nugget.

Writes `variogram_bins.csv` and prints the comparison.

Usage:
    python pilot/genomeos/variogram_experiment.py
"""
from __future__ import annotations

import csv
import math
import pathlib

import numpy as np
from scipy.optimize import curve_fit

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[4] / "genomeos" / "genomeos-upstream"
G6PD = REPO / "data" / "raw" / "map_g6pd_surveys.csv"
HBS = REPO / "data" / "raw" / "map_hbs_surveys.csv"
OUT = HERE / "variogram_bins.csv"

EARTH = 6371.0
MODEL_RANGE = {"g6pd": 547.1, "hbs": 680.3}


def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * EARTH * np.arcsin(np.sqrt(a))


def m52(h, ell):
    x = np.sqrt(5) * np.asarray(h) / ell
    return (1 + x + x * x / 3) * np.exp(-x)


def load_g6pd():
    rows = [r for r in csv.DictReader(open(G6PD, encoding="utf-8"))]
    out = []
    for r in rows:
        try:
            m = float(r["number_males"] or "")
            d = float(r["number_males_deficient"] or "")
        except ValueError:
            continue
        if m > 0 and 0 <= d <= m:
            out.append((float(r["latitude"]), float(r["longitude"]), d / m, m))
    return out


def load_hbs():
    rows = [r for r in csv.DictReader(open(HBS, encoding="utf-8"))]
    out = []
    for r in rows:
        try:
            aa = float(r["hbaa"] or 0)
            a_s = float(r["hbas"] or 0)
            ss = float(r["hbss"] or 0)
        except ValueError:
            continue
        an = 2 * (aa + a_s + ss)
        ac = a_s + 2 * ss
        if an > 0 and 0 <= ac <= an:
            out.append((float(r["latitude"]), float(r["longitude"]), ac / an, an / 2))
    return out


def variogram(points):
    lat = np.array([p[0] for p in points])
    lon = np.array([p[1] for p in points])
    p = np.array([p[2] for p in points])
    n = np.array([p[3] for p in points])

    i, j = np.triu_indices(len(points), k=1)
    d = haversine(lat[i], lon[i], lat[j], lon[j])
    keep = d <= 3000
    i, j, d = i[keep], j[keep], d[keep]
    diff2 = (p[i] - p[j]) ** 2

    edges = [0, 25, 50, 100, 200, 300, 400, 550, 700, 900, 1200, 1600, 2200, 3000]
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (d >= a) & (d < b)
        if m.sum() < 30:
            continue
        out.append({
            "lo": a, "hi": b, "mid": (a + b) / 2,
            "pairs": int(m.sum()),
            "gamma": float(0.5 * diff2[m].mean()),
        })

    var_p = float(np.var(p))
    for r in out:
        r["corr"] = 1 - r["gamma"] / var_p if var_p > 0 else float("nan")
    return out, var_p, float(np.mean(n)), len(points)


def fit_range(bins):
    h = np.array([r["mid"] for r in bins])
    g = np.array([r["gamma"] for r in bins])

    def model(hh, c0, c, ell):
        return c0 + c * (1 - m52(hh, ell))

    try:
        popt, _ = curve_fit(model, h, g, p0=[0.001, max(g) * 1.2, 500], bounds=([0, 0, 30], [10, 10, 5000]),
                            maxfev=20000)
        return float(popt[2]), float(popt[0]), float(popt[1])
    except Exception as exc:  # noqa: BLE001
        return None, None, None


def main() -> int:
    results = {}
    all_bins = []
    for name, loader in (("g6pd", load_g6pd), ("hbs", load_hbs)):
        points = loader()
        bins, var_p, mean_n, n_obs = variogram(points)
        ell, c0, c = fit_range(bins)
        # distance at which the empirical correlation first falls below 0.5
        half = next((r["mid"] for r in bins if r["corr"] < 0.5), float("nan"))
        results[name] = (len(points), var_p, mean_n, ell, c0, c, half)
        for r in bins:
            all_bins.append({"dataset": name, **r})
        print(f"== {name}: {len(points)} observations, var(p)={var_p:.5f}, mean n={mean_n:.0f}")
        print(f"   empirical corr<0.5 at ~{half:.0f} km; Matern-5/2 fit lengthscale {ell:.0f} km"
              f"  (model reports {MODEL_RANGE[name]:.0f} km)")
        for r in bins:
            print(f"     {r['lo']:>5}-{r['hi']:<5}{r['pairs']:>10,} pairs  gamma={r['gamma']:.5f}  corr={r['corr']:+.3f}")

    with OUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["dataset", "lo", "hi", "mid", "pairs", "gamma", "corr"])
        writer.writeheader()
        writer.writerows(all_bins)
    print(f"\nwrote {OUT.name}")

    print("\nSUMMARY  dataset  obs  model_range_km  empirical_range_km  ratio  corr@model_range")
    for name, (n, v, mn, ell, c0, c, half) in results.items():
        c_at = next((r["corr"] for r in all_bins if r["dataset"] == name and r["lo"] <= MODEL_RANGE[name] < r["hi"]), None)
        print(f"{name:<8}{n:>6}{MODEL_RANGE[name]:>16.0f}{ell:>20.0f}{ell / MODEL_RANGE[name]:>8.2f}"
              f"{('%.3f' % c_at) if c_at is not None else '     ?':>18}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
