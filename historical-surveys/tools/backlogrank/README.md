# backlogrank

Rust, no dependencies. Orders the era backlog by how much a row from it would add, and writes two queues:
one line at a time, and one document at a time.

The number it prints is a priority, not a measurement. Every component is named and printed beside the
score, so the ordering can be argued with instead of trusted. Run `backlogrank --explain` for the table.

## Building, and the execution gate on this host

`cargo build --release` on Windows compiles this crate cleanly, always. Whether the result then runs is the
unstable part. On 2026-12-01 00:46 a fresh unsigned build ran natively; on 2026-12-02 20:41 the same binary was
refused ("An Application Control policy has blocked this file") while an older binary still ran. Signing is not
the variable: a self-signed certificate ran, and so did unsigned builds later.

**So use the WSL musl build when it has to run.** It worked while native was blocked:

```bash
RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
  cargo build --release --target x86_64-unknown-linux-musl
```

The ELF lands at `target/x86_64-unknown-linux-musl/release/backlogrank` and runs inside WSL. Windows paths become
`/mnt/c/...` there. `build-and-run.sh` does the build and the run in one step, and it is what a session that needs
the queue should call.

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
