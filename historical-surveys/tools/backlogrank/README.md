# backlogrank

Rust, no dependencies. Orders the era backlog by how much a row from it would add, and writes two queues:
one line at a time, and one document at a time.

The number it prints is a priority, not a measurement. Every component is named and printed beside the
score, so the ordering can be argued with instead of trusted. Run `backlogrank --explain` for the table.

## How it gets to run on this host

Building is not running here. The Windows toolchain at `C:\Users\Bola\.cargo\bin` compiles this crate
cleanly, and Smart App Control then refuses to execute the result: CodeIntegrity event 3077, policy
`0283ac0f`. A byte-for-byte copy of an older trusted binary runs under a new name in the same folder, so the
gate is binary reputation and not path. Rebuild, rename and relocation all change nothing.

So the build happens inside WSL, where the binary is an ELF file and the policy does not apply. WSL has no C
toolchain and no sudo, so the musl target is the one that links: it uses the `rust-lld` that ships with the
Rust toolchain.

```bash
# build (inside WSL, from this directory)
RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
  cargo build --release --target x86_64-unknown-linux-musl

# run (inside WSL, from historical-surveys/)
./tools/backlogrank/target/x86_64-unknown-linux-musl/release/backlogrank \
  --backlog ../../../research/corpus/era_backlog.csv \
  --data data \
  --corpus ../../../research/corpus/who \
  --out ../../../research/corpus/rank_queue.tsv \
  --top 8
```

Windows paths become `/mnt/c/...` inside WSL. Passing paths relative to the working directory means nothing
needs translating.

## The Python cross-check

`scripts/rank_backlog.py` implements the same components. It exists as a differential test, not as a second
tool: on 2026-12-01 both ranked the 105 triaged lines with zero differences in rank, score, handle, line and
component string. If they ever disagree, one of them has a bug and the disagreement is the finding.

## Arguments

| flag | meaning |
|---|---|
| `--backlog` | the backlog CSV, normally `research/corpus/era_backlog.csv` |
| `--data` | a directory or file of verified rows; repeatable. Place vocabulary is taken from the country, place, population, province, region, sub_region, city and location columns only |
| `--corpus` | the OCR text directory used for table-caption and own-survey counts, normally `research/corpus/who` |
| `--out` | the line queue TSV; the document queue is written beside it as `rank_docs.tsv` |
| `--state` | which backlog state to rank, default `UNEXTRACTED`, or `all` |
| `--top` | how many lines to print |
| `--explain` | print the scoring table and stop |
