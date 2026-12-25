![Fjell Field Library](docs/cover.jpg)

# Fjell Field Library

**Timothy O'Brien** · **Discursive** · First edition

Two clubs can each have a registration numbered zero. A player can change clubs the week after scoring a goal. If you move your data from a document store into SQL, can you still tell who scored for whom?

These five short books follow records across storage, language and application boundaries. Work through one of the labs, inspect the data before and after, then try the case that should fail. All fixtures are synthetic.

| Volume | Start with this question | Editions |
| --- | --- | --- |
| 01 · [The Shape of an Item](https://getfjell.com/library/html/overview.html) · Overview | What has to survive when 27 Items become rows and documents? | [PDF](output/pdf/fjell-overview.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.1.0/fjell-overview.epub) |
| 02 · [Five Records](https://getfjell.com/library/html/quickstart.html) · Quick Start | Can a different runtime read the right statement and reject the wrong key? | [PDF](output/pdf/fjell-quickstart.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.1.0/fjell-quickstart.epub) |
| 03 · [Following a Request](https://getfjell.com/library/html/node.html) · Node.js | Which fields can the client see? What if a create is repeated? | [PDF](output/pdf/fjell-node.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.1.0/fjell-node.epub) |
| 04 · [The Club Office](https://getfjell.com/library/html/python.html) · Python | How do we correct a shirt number and still reproduce last week's report? | [PDF](output/pdf/fjell-python.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.1.0/fjell-python.epub) |
| 05 · [Guarded Writes](https://getfjell.com/library/html/rust.html) · Rust | What happens when two officials submit a correction from the same starting point? | [PDF](output/pdf/fjell-rust.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.1.0/fjell-rust.epub) |

[Read online](https://getfjell.com/books.html) · [Download the edition](https://github.com/fjellgrunn/books/releases/tag/v0.1.0) · [Browse the catalog](output/catalog.json) · [Find a lab](docs/playbooks.md)

## Run a lab

Start at the root of the [v0.1.0 checkout](https://github.com/fjellgrunn/books/tree/v0.1.0). Pick one stack. Git and a network connection are required for initial dependency installation. The examples use local fixtures, temporary storage and loopback networking. Keep the lockfiles. The manifests distinguish stable npm packages from Fjell source releases and preview revisions.

### Node.js 22.14+ or 24 and TypeScript

```sh
cd examples/node
npm ci
npm test
npm run request -- --serve
```

Visit the printed address on this computer. Change `harbor` to `summit` and expect a 404. Press Enter in the terminal to shut down. The automated test makes its own requests and checks that the directory is empty afterward. See [request.ts](examples/node/request.ts).

### Python 3.11–3.14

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

[Compare documents with SQLite rows](examples/python/crossing.py), then [save two editions in DuckDB](examples/python/office.py). Inspect the report for the same team, season and registration in each edition. The separate [Database Crossing lab](https://github.com/fjellgrunn/example-crossing) takes the same records through PostgreSQL and MongoDB, with a partial copy and a rolled-back import.

### Rust 1.89+ with Cargo

```sh
cd examples/rust
cargo test --locked
cargo run --locked --bin quick
cargo run --locked --bin guarded
```

[Follow the guarded write](examples/rust/src/bin/guarded.rs) through memory, a rolled-back transaction and a race between two SQLite connections. The first build also needs a native C toolchain.

### All three

After the steps above, return to the repository root with the Python environment active and run `python examples/relay.py`. Each writer sends the same ledger packet to all three readers. All nine paths must agree on entry 0 and a total of −3,550 USD minor units. They must also reject the packet for entry 1 and for entry 0 in another account.

## Find evidence for a decision

Run `python3 scripts/lookup.py` for the list of questions. Try `python3 scripts/lookup.py concurrency --include-text` for a compact reading path, runnable probe and source lines. The lookup uses the Python standard library and makes no network requests. [Agent instructions](AGENTS.md) explain how to connect a chapter to a test and a specific revision.

## Rebuild the books

Use Python 3.12 in a separate environment. Open `output/html/overview.html` directly, or serve the output locally. All art, styles and fonts are included.

```sh
python3 -m venv .press
. .press/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python scripts/press.py
python scripts/check.py
```

Each edition uses the same [manuscripts](manuscripts) and extracts its listings from the checked-in examples. The [workflow](.github/workflows/check.yml) checks the distributed files, validates EPUB with EPUBCheck, rebuilds every edition, and runs the programs. For downloads, put the ten PDF and EPUB files next to [SHA256SUMS](output/SHA256SUMS) and run `sha256sum --check --strict SHA256SUMS`. The full [catalog](output/catalog.json) also has page counts, file digests, chapter links and references.

Rebuilding the editions uses Pillow 13.0.0. The [ImageMath advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) had no patched version on PyPI during verification. The press processes only the supplied artwork and uses no ImageMath operations. Keep inputs trusted and review the dependency before a new build. Reading the distributed editions needs no Python packages.

## Rights

The [Apache License 2.0](LICENSE) applies to the example programs and build tools. The books and illustrations are published by Discursive. No additional license for those works is granted here. Font licenses are included in [assets/fonts](assets/fonts).
