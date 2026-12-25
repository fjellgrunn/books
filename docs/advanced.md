# Optional exercises

These projects use larger datasets and separate fixtures. You can read all five books without them.

Start at the root of the [v0.2.0 checkout](https://github.com/fjellgrunn/books/tree/v0.2.0). Pick one stack. Git and a network connection are required for initial dependency installation. The examples use local fixtures, temporary storage and loopback networking. Keep the lockfiles. The manifests distinguish stable npm packages from Fjell source releases and preview revisions.

## Node.js 22.14+ or 24 and TypeScript

```sh
cd examples/node
npm ci
npm test
npm run request -- --serve
```

Visit the printed address on this computer. Change `harbor` to `summit` and expect a 404. Press Enter in the terminal to shut down. The automated test makes its own requests and checks that the directory is empty afterward. See [request.ts](../examples/node/request.ts).

## Python 3.11–3.14

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r examples/python/requirements.txt
python -m pip check
python examples/python/quick.py
python examples/python/crossing.py
python examples/python/office.py
```

[Compare documents with SQLite rows](../examples/python/crossing.py), then [save two editions in DuckDB](../examples/python/office.py). Inspect the report for the same team, season and registration in each edition. The separate [Database Crossing lab](https://github.com/fjellgrunn/example-crossing) takes the same records through PostgreSQL and MongoDB, with a partial copy and a rolled-back import.

## Rust 1.89+ with Cargo

```sh
cd examples/rust
cargo test --locked
cargo run --locked --bin quick
cargo run --locked --bin guarded
```

[Follow the guarded write](../examples/rust/src/bin/guarded.rs) through memory, a rolled-back transaction and a race between two SQLite connections. The first build also needs a native C toolchain.

## All three

After the steps above, return to the repository root with the Python environment active and run `python examples/relay.py`. Each writer sends the same ledger packet to all three readers. All nine paths must agree on entry 0 and a total of −3,550 USD minor units. They must also reject the packet for entry 1 and for entry 0 in another account.
