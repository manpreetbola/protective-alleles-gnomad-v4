A question that decides the shape of any PR here, and I would rather ask it than guess.

There are two contracts a literature-derived row could enter through, and our data fits neither cleanly.

**`contract/literature_evidence.schema.json`** is allele-based: 37 columns, with `an`, `ac_lower`, `ac_upper`, `count_basis` and `denominator_basis`, one row per measurement of one allele in one independently sampled population or stratum. Our rows are not that. A screening programme reports **carriers among people examined**, and converting that to an allele frequency needs a Hardy-Weinberg assumption the source did not make.

**`CARRIER_OBSERVATIONS_SCHEMA`** is the right shape: `carriers` over `n_individuals`, which is what a screening programme actually prints, and it is the schema the pilot passes. But reading `genomeos/observations/schema.py`, its docstring says the source is KIR gene presence/absence, and the adapters under `genomeos/observations/sources/` are AFND, gnomAD HGDP+1KG, MAP surveys, MAP G6PD, WBBC and publications. So the carrier table exists, and the literature route into it does not.

**So the question is: which door do carrier-screening measurements from the literature come through?**

Three possibilities as I see them, and I do not know which is intended:

1. **A new adapter** alongside `map_surveys.py`, reading a curated carrier table that is committed as a reviewed input. This is the closest match to how MAP surveys already enter, and it is what the pilot is shaped for.
2. **The literature-evidence path**, if a carrier measurement is admissible there with `count_basis` naming carriers over individuals rather than alleles. If so, I have been preparing the wrong file and should switch.
3. **Neither**, in which case the gap is in the contract rather than in my data, and the honest outcome is that this waits until the contract says where carriers-over-people from literature belong.

I have not opened a PR because the first line of it depends on this answer. If it is (1), the PR is one adapter, one committed input table, one flag in `scripts/build_observations.py`, and tests. If it is (2), the work is a 37-column TSV and 19 field decisions per row, which is a much larger job and I would want to know before starting it.

Reading `docs/literature-evidence-curation.md`, the distinction it draws is "one measurement of one allele in one independently sampled population", and carriers among individuals is not that. But the carrier table's only documented source is KIR, so I would rather be told than infer.
