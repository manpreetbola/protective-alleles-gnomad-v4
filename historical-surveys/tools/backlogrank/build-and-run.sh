#!/usr/bin/env bash
# Build backlogrank for musl inside WSL and run it against the live corpus.
#
# This host will not execute a newly compiled Windows binary (Smart App Control, CodeIntegrity 3077,
# policy 0283ac0f). The Windows toolchain still compiles fine; the ELF produced here is what runs.
# WSL has no C compiler and no sudo, so the musl target is the one that links, using the rust-lld
# that ships with the Rust toolchain.
set -eu
export PATH="$HOME/.cargo/bin:$PATH"

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../.." && pwd)"

cd "$here"
RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
  cargo build --release --target x86_64-unknown-linux-musl

cd "$repo"
exec ./tools/backlogrank/target/x86_64-unknown-linux-musl/release/backlogrank \
  --backlog "${BACKLOG:-../../../research/corpus/era_backlog.csv}" \
  --data data \
  --corpus "${CORPUS:-../../../research/corpus/who}" \
  --out "${OUT:-../../../research/corpus/rank_queue.tsv}" \
  "$@"
