Extending the check to the rest of the v3 set, from the artifacts alone. The AFND frequency tables are not in the repo and their fetcher now returns HTTP 404 from the source, so the variogram could not be computed for the HLA, cytokine and KIR layers. But their manifests show the same number is much larger.

## All 30 v3 artifacts

| family | artifacts | correlation_range_km | cells called interpolated |
|---|---:|---|---|
| G6PD deficiency | 1 | 547 | 70.1% |
| HbS (rs334) | 1 | 680 | 75.7% |
| HLA | 20 | 921 – 3310 (median 1702) | 93.8 – 99.2% |
| cytokines | 4 | 1184 – 2329 (median 1967) | 72.0 – 96.1% |
| KIR | 4 | 1020 – 2578 (median 1983) | 95.9 – 98.9% |

**26 of the 30 have a range above 1000 km, and 26 of the 30 call more than 90% of their cells interpolated.** The largest is an HLA allele at 3310 km, which puts its mask reach at 6620 km.

The AFND layers rest on 77 to 416 observations each, against 910 and 1071 for the two layers in the issue. With that density and a range of 1,000–3,300 km, the mask labels essentially the world's land as within reach of the data.

That is the point of the issue stated at scale: it is not only G6PD and HbS. If a long lengthscale is legitimate for sparse global panels, then `interpolated` is not doing the work the word suggests — the 94–99% figures come from `dist_nearest_obs_km <= 2 × correlation_range_km`, and the range is the number in question.

I could not test the AFND layers' variograms. If the maintainers would point at the frequency table the v3 fits read (or the fetch path that still works), the same variogram can be run for them in minutes.
