# Is the fitted correlation range the one the survey data show?

An experiment on the v3 surfaces, written 2026-12-16. It asks a question about genomeOS's own model using
genomeOS's own observations. Nothing here is a new model; it is a variogram check.

## The question

The atlas fits a Matérn-5/2 Gaussian process to allele-frequency observations. `genomeos/surfaces/fit.py`
sets `correlation_range_km = posterior mean lengthscale × Earth radius`, and the data-support mask takes
`dist_nearest_obs_km <= 2 × correlation_range_km` as "interpolated" (`mask.py:82`, `range_multiplier = 2.0`).

In the v3 artifacts:

| dataset | observations | correlation_range_km | mask reach (2×) |
|---|---:|---:|---:|
| G6PD deficiency | 910 | **547.1** | 1094 km |
| HbS (rs334) | 1071 | **680.3** | 1361 km |

For a Matérn-5/2 kernel, correlation at the lengthscale is about 0.52. So the model is saying neighbouring
places stay correlated to around 550 and 680 km.

**Does the survey data agree?**

## Method

`pilot/genomeos/variogram_experiment.py`. Steps:

1. Rebuild the observation frequency from the same source the fit reads.
   - G6PD: male hemizygous frequency `number_males_deficient / number_males`, what `map_g6pd.py` uses. 910 rows.
   - HbS: allele frequency `(hbas + 2 hbss) / (2 (hbaa + hbas + hbss))`. 1181 rows (the v3 manifest counts
     1071; the fit's exact subset is not shipped, so this is the same source table rather than the same rows —
     a caveat, not a different dataset).
2. Every pair within 3000 km, great-circle distance.
3. Semivariance per distance bin: γ(h) = ½ mean((pᵢ − pⱼ)²). Empirical correlation = 1 − γ(h)/var(p).
4. Fit γ(h) = c₀ + c(1 − ρ_M52(h; ℓ)) to get an effective lengthscale ℓ, on the proportion scale and on the
   logit scale the GP actually models.

## Result

Empirical correlation by distance (proportion scale):

| distance km | G6PD corr | HbS corr |
|---|---:|---:|
| 0–25 | 0.798 | 0.776 |
| 25–50 | 0.743 | 0.716 |
| 50–100 | 0.628 | 0.487 |
| 100–200 | 0.284 | 0.368 |
| 200–300 | 0.383 | 0.338 |
| 300–400 | 0.026 | 0.188 |
| 400–550 | 0.284 | −0.031 |
| 550–700 | −0.506 | 0.125 |

| | G6PD | HbS |
|---|---:|---:|
| empirical correlation falls below 0.5 by | **~150 km** | **~75 km** |
| Matérn-5/2 lengthscale fitted to the variogram, proportion scale | 215 km | 156 km |
| same, logit scale | 266 km | 73 km |
| the model's `correlation_range_km` | **547 km** | **680 km** |
| ratio (fitted range ÷ model range) | 0.39 | 0.23 |

**The fitted range is about 2.5× the empirical range for G6PD and about 4× for HbS.** Within-country pairs only
give the same short range, so continents are not doing it. Subtracting the binomial sampling variance (mean
0.00149 for G6PD against its 0–25 km semivariance of 0.00154) does not close the gap: at 150 km the
noise-corrected G6PD correlation is still about 0.35 against the 0.94 a 547 km Matérn-5/2 would imply.

## Where the posterior sits in its own prior

`derive_lengthscale_prior` anchors the prior on the observation spacing: lower = 3× median nearest-neighbour
spacing, upper = domain extent / 8. Computed from the same points:

| | G6PD | HbS |
|---|---:|---:|
| nearest-neighbour median | 15 km | 19 km |
| prior anchors | 45 – 1905 km | 57 – 1772 km |
| prior geometric mean | 293 km | 318 km |
| prior sigma | 0.955 | 0.876 |
| posterior 547 / 680 sits at | ~74th percentile | ~81st percentile |

So the posterior moved **up** from the prior median, while the variogram points **down**. That is the puzzle.

## What it would mean if it holds

The mask uses 2 × `correlation_range_km`. Of the cells the v3 artifacts call `interpolated`:

| | G6PD | HbS |
|---|---:|---:|
| interpolated cells | 54,541 | 58,904 |
| beyond 300 km of the nearest survey | **35,668 (65.4%)** | **36,220 (61.5%)** |
| beyond 500 km | 22,823 (41.8%) | 23,336 (39.6%) |
| beyond 800 km | 8,831 (16.2%) | 11,588 (19.7%) |

Under the empirical range (2 × 150 km for G6PD, 2 × 75 km for HbS) most of those would be `unknown`.

## Two ways it could still be right, and what would settle it

1. **Overdispersion absorbs the short-range structure.** A beta-binomial allows extra-binomial variance; if the
   GP treats local heterogeneity as noise, its lengthscale can be long while observed frequencies still
   decorrelate quickly. The model stores no posterior interval for the lengthscale in the artifact, so this
   cannot be checked from what is published.
2. **Non-stationarity.** A single long-range kernel averaged over continents can be pulled by cross-continent
   pairs; a variogram assumes stationarity. The within-country check argues against this but does not settle
   it.

**What would settle it:** refit with the lengthscale fixed at, say, 150, 300, 547 and 680 km and compare
predictive scores (PSIS-LOO or posterior predictive), or publish the posterior interval for the lengthscale.
That needs the `surfaces` extra (PyMC), which is not installed in this environment, so it was not done here.

## What this is not

It is not a claim that the fitted surfaces are wrong. It is a measured question about one stated number: the
data decorrelate at roughly 150 km for G6PD and 75 km for HbS, and the model's range is 547 and 680. If the
answer is that the lengthscale is identified from a latent smooth field rather than from adjacency, then the
report and the mask should say so, because at present the number reads as a measured correlation length.

Reproduce: `python pilot/genomeos/variogram_experiment.py`, bin table in `variogram_bins.csv`.
