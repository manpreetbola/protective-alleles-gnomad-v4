# ocrscan

A small Rust tool that walks a corpus of OCR text files and prints the lines where a measurement might be.
Built for the archive campaign: the harvest pulls thousands of OCR texts from institutional repositories,
and reading them one by one does not scale.

No dependencies. The release binary is about 220 KB and compiles in under ten seconds.

## Build

```bash
cargo build --release
```

## Run

```bash
./target/release/ocrscan --dir ../corpus --terms sickling,thalassaemia --numeric --out hits.tsv
```

Output is a TSV with `file`, `line`, `kind` (`term`, `number`, `term+number`) and a 320-character snippet.

## Options

| flag | meaning |
|---|---|
| `--dir` | corpus root, walked recursively for `.txt` |
| `--terms a,b` | case-insensitive terms to look for |
| `--numeric` | also report lines that carry a printed measurement |
| `--out path` | write the TSV to a file instead of stdout |
| `--max-per-file n` | cap hits per file, default 25 |
| `--min-len n` | skip lines shorter than n characters, default 12 |

## Why Rust

The job is a single pass over thousands of files, and it runs while the harvest is still downloading. A
static binary starts in milliseconds, walks the tree with no interpreter overhead, and can be pointed at
any directory of text without a Python environment. It also means the scanning step is identical on any
machine that runs the corpus, which matters when the corpus outlives the session that built it.

The tool decides nothing. It surfaces candidates; a human or a verification pass decides what each number
means.
