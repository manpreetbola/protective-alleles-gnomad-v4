# genomeOS pilot: 26 Saudi carrier observations

Built by `pilot/genomeos/build_pilot.py`, which lives beside what it builds. Nothing here is ledger data and nothing here is ingested.

## What it is

One published table, the Alhamdan 2017 Saudi premarital screening results, turned into the shape
`CARRIER_OBSERVATIONS_SCHEMA` already accepts. 26 rows: **13 sickle-cell trait under `chr11-5227002-T-A`**,
which lands today, and **13 beta-thalassaemia trait under `phenotype:thalassaemia-trait`**, which needs the
one entity the catalogue does not have.

One table, both halves of the argument.

| file | what it is |
|---|---|
| `saudi_2011_2015_carrier_observations.csv` | the 16 contract columns and nothing else |
| `saudi_2011_2015_provenance.csv` | per-row derivation and gazetteer trail, 12 columns |
| `build_pilot.py` | the builder; re-runs in about 20 seconds |
| `geocode_cache.json` | the raw Nominatim responses, so a re-run does not re-query |
| `ISSUE_DRAFT.md` | the issue text, for Mannu to file |

Validation, run in genomeOS's own `.venv` against `genomeos.observations.schema`:

```
SCHEMA PASS: all 26 rows satisfy CARRIER_OBSERVATIONS_SCHEMA
variant_id
chr11-5227002-T-A               13
phenotype:thalassaemia-trait    13
```

## The two rules that make the numbers defensible

**The count is derived, and it says so.** The source prints a denominator and a percentage and no count, so
`carriers = round(pct/100 * n)`. Every row carries `carriers_derived` and `derivation_gap`, the distance from a
whole person. Anything further than 0.5 people is refused, not rounded. The largest gap here is **0.467**.

**The radius has a rule and the rule travels with the row.** `radius_km` is **half the diagonal of the geocoded
administrative bounding box**:

```
radius_km = hypot((north - south) * 111, (east - west) * 111 * cos(mid latitude)) / 2
```

The box it came from is in `bounding_box` on the same row, and the rule string is in `radius_rule`, so a
reviewer can recompute any radius without asking anyone. No radius in this file is a default.

## The coordinates are proposals, not facts

No file in the ledger carries a latitude or a longitude. Every coordinate here comes from a Nominatim
administrative-boundary lookup, is marked `coordinate_status: proposed_unreviewed`, and records its
`geocode_query` and the returned `geocode_display_name` in Arabic so the match can be checked.

Two refusals are built in, because the first build got one wrong:

- A hit outside Saudi Arabia is refused.
- A hit whose bounding box spans less than 50 km is refused.

The first build had Riyadh resolving to a Zain phone shop on Riyadh Street in Al Khobar, about 400 km from
Riyadh, with a bounding box 0.0001 degrees wide. The schema rejected the zero radius it produced, which is how
it was found. The query was repaired to "Riyadh Region, Saudi Arabia".

## What a reviewer should check

1. That `sampling_design: carrier_screening` is the right label for premarital screening of couples, and that
   `disease_ascertainment_excluded: true` is right for this source.
2. That a region centroid plus a half-diagonal radius is an acceptable representation of a whole-province
   survey, or what the house rule is instead.
3. That a count derived from a printed rate is admissible under the derivation allowlist, and if not, what
   the alternative is. This is the one decision that decides whether the other 288 thalassaemia rows can
   follow.
