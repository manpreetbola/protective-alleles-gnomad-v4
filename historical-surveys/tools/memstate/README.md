# memstate

Prints where the campaign stands, read from the files themselves: the state table in PLAN.md, the
data inventory in `data/`, and the last lines of `docs/RESEARCH_LOG.md`. Built for a session that
starts cold after the conversation is gone.

```bash
cargo build --release
./target/release/memstate --repo ../.. --tail 12
./target/release/memstate --repo ../.. --json
```

Output: the seven targets with their state, every CSV with its row count, the recent log, and the
next step. Nothing is inferred; it reads the files.
