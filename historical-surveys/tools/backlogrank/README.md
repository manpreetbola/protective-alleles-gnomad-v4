# backlogrank

Rust, no dependencies. Orders the era backlog by how much a row from it would add, and writes two queues:
one line at a time, and one document at a time.

The number it prints is a priority, not a measurement. Every component is named and printed beside the
score, so the ordering can be argued with instead of trusted. Run `backlogrank --explain` for the table.

## Building, and the execution gate on this host

`cargo build --release` on Windows works and the binary runs natively. That is the default and it was
verified on 2026-12-01 at 00:46 with a fresh unsigned build, from both the repo path and the vault path.

It has not always worked. At 00:09 the same class of freshly built binary was refused with
"An Application Control policy has blocked this file": CodeIntegrity event 3077, policy `0283ac0f`, logged
against `powershell.exe` loading the exe, and a Rust DLL loaded through `ctypes` was refused the same way
with `WinError 4551`. About twenty minutes later the same binaries ran, with Smart App Control still reading
`VerifiedAndReputablePolicyState = 1` and no policy event in the log. **The cause of the block lifting is not
established.** Signing was tested and is not the explanation either: the binaries that run are `NotSigned`.

**The rule that follows is to try native first.** If a fresh build is refused, wait a few minutes and retry
before changing anything, and do not rewrite the tool in another language on the strength of one block.

**The fallback that always works is a musl build in WSL.** It needs no C toolchain and no sudo, because the
musl target links with the `rust-lld` that ships with Rust:

```bash
RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
  cargo build --release --target x86_64-unknown-linux-musl
```

The binary lands at `target/x86_64-unknown-linux-musl/release/backlogrank` and runs inside WSL. Windows paths
become `/mnt/c/...` there; relative paths need no translation. `build-and-run.sh` does the WSL build and run
in one step.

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
