## The number

`correlation_range_km` is 547.1 for G6PD deficiency and 680.3 for HbS in the v3 artifacts. It is the posterior mean lengthscale of the Matérn-5/2 kernel, where correlation is about 0.52, and it sets the data-support mask: `dist_nearest_obs_km <= 2 × correlation_range_km` is `interpolated`.

I computed the empirical variogram of the same survey observations the fit reads, and the data decorrelate much sooner:

| | G6PD | HbS |
|---|---:|---:|
| observations | 910 | 1181 (manifest: 1071) |
| empirical correlation falls below 0.5 by | **~150 km** | **~75 km** |
| Matérn-5/2 lengthscale fitted to the variogram (proportion scale) | 215 km | 156 km |
| same, logit scale | 266 km | 73 km |
| `correlation_range_km` in the artifact | **547** | **680** |
| ratio | 0.39 | 0.23 |

Empirical correlation by distance (proportion scale):

| distance km | G6PD | HbS |
|---|---:|---:|
| 0–25 | 0.798 | 0.776 |
| 25–50 | 0.743 | 0.716 |
| 50–100 | 0.628 | 0.487 |
| 100–200 | 0.284 | 0.368 |
| 200–300 | 0.383 | 0.338 |
| 300–400 | 0.026 | 0.188 |
| 400–550 | 0.284 | −0.031 |

Within-country pairs only give the same short range, so continents are not doing it. Subtracting the binomial sampling variance (mean 0.00149 for G6PD, against a 0–25 km semivariance of 0.00154) does not close the gap: the noise-corrected G6PD correlation at 150 km is still about 0.35, against the 0.94 a 547-km Matérn-5/2 would imply.

## Where the posterior sits in its own prior

`derive_lengthscale_prior` anchors the prior on the observation spacing. From the same points:

| | G6PD | HbS |
|---|---:|---:|
| prior anchors (km) | 45 – 1905 | 57 – 1772 |
| prior geometric mean | 293 | 318 |
| posterior 547 / 680 is at | ~74th percentile | ~81st percentile |

So the posterior moved **up** from the prior median while the variogram points **down**.

## What it would mean if it holds

Of the cells the v3 artifacts call `interpolated`:

| | G6PD | HbS |
|---|---:|---:|
| interpolated cells | 54,541 | 58,904 |
| beyond 300 km of the nearest survey | **35,668 (65.4%)** | **36,220 (61.5%)** |
| beyond 500 km | 22,823 (41.8%) | 23,336 (39.6%) |

Under the empirical range (2 × 150 km for G6PD, 2 × 75 km for HbS), most of those would be `unknown`.

## What I am asking, and what I am not claiming

I am not claiming the surfaces are wrong. Two things could make 547/680 right while the variogram is short:

1. **Overdispersion absorbs the short-range structure.** A beta-binomial allows extra-binomial variance; if the GP treats local heterogeneity as noise, the lengthscale can be long while observed frequencies decorrelate quickly. The artifact stores no posterior interval for the lengthscale, so I cannot check this from what is published.
2. **Non-stationarity.** A single long-range kernel can be pulled by cross-continent pairs. The within-country check argues against this, it does not settle it.

**What would settle it:** refit with the lengthscale fixed at 150, 300, 547 and 680 km and compare predictive scores, or publish the posterior interval for the lengthscale. I could not do the refit here because the `surfaces` extra (PyMC) is not installed in my environment.

If the lengthscale is identified from a latent smooth field rather than from adjacency, then the artifact report and the mask documentation should say so, because at present `correlation_range_km` reads as a measured correlation length.

Reproduce: `variogram_experiment.py` and `VARIOGRAM_EXPERIMENT.md` in the ledger repo's `historical-surveys/pilot/genomeos/` (github.com/manpreetbola/protective-alleles-gnomad-v4). Numbers are computed from `data/raw/map_g6pd_surveys.csv` and `data/raw/map_hbs_surveys.csv` in this repository at the current `main`, against the v3 artifacts in `data/store/artifacts/`.
