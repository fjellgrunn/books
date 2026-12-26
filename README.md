# Fjell Field Library

**Timothy O'Brien** · Published by **Discursive** · Fourth edition (v0.4.0) · 2026-12-26 UTC · Five 50-page books

Fjell defines Item keys and record contracts for applications that use databases, document stores or files. An Item contains a typed key, event metadata and application fields. A primary Item has an independent ID. A contained Item adds an ordered parent path. The adapter maps that logical key to its physical storage. The application supplies access policy, projections and transaction scope.

Build the complete key before reading an Item. In Python, `Key("account", "A").child("entry", 0)` supplies a key for `MemoryStore.get`. In Rust, build it with `Key::new` and `child`, then call `Reader::get`. The Node.js lookup validates and indexes Items with `@fjell/schema`. Its file exercise calls `library.operations.get(key)` on `@fjell/lib-fs`. [Try the browser lookup](https://getfjell.com/library/html/quickstart.html#task-1) or choose a [reading path](docs/playbooks.md).

## Pick one book

| Book | Reference and exercises | Checkout downloads |
| --- | --- | --- |
| [Fjell Quick Start](https://getfjell.com/library/html/quickstart.html#introduction) | Keyed reads and ordered batches with explicit scope. | [HTML](output/html/quickstart.html) · [PDF](output/pdf/fjell-quickstart.pdf) · [EPUB](output/epub/fjell-quickstart.epub) |
| [Fjell Basics](https://getfjell.com/library/html/overview.html#introduction) | Item identity, SQL and JSON mappings, cache invalidation and migration. | [HTML](output/html/overview.html) · [PDF](output/pdf/fjell-overview.pdf) · [EPUB](output/epub/fjell-overview.epub) |
| [Fjell for Node.js](https://getfjell.com/library/html/node.html#introduction) | Runtime validation, file-backed Items, HTTP responses and cache behavior. | [HTML](output/html/node.html) · [PDF](output/pdf/fjell-node.pdf) · [EPUB](output/epub/fjell-node.epub) |
| [Fjell for Python](https://getfjell.com/library/html/python.html#introduction) | Conditional edits, SQLite mappings, DuckDB captures and report authority. | [HTML](output/html/python.html) · [PDF](output/pdf/fjell-python.pdf) · [EPUB](output/epub/fjell-python.epub) |
| [Fjell for Rust](https://getfjell.com/library/html/rust.html#introduction) | Store traits, SQLite conflicts and rollback, PostgreSQL integration. | [HTML](output/html/rust.html) · [PDF](output/pdf/fjell-rust.pdf) · [EPUB](output/epub/fjell-rust.epub) |

## Find a component API or test

The following commands use Python 3.11 or later and the standard library from the checkout root. Use `--include-text` for the selected chapters and `--section api` for the component declarations.

```sh
python3 scripts/lookup.py identity --include-text
python3 scripts/brief.py
python3 scripts/brief.py rust-lib-sql --section api
python3 scripts/brief.py python-lib
```

The [edition snapshot](docs/context/index.json) pairs 17 direct Fjell dependencies with their guide files and hashes. The helper checks versions and pinned revisions before returning a prompt. For a different dependency or version use the [component guide reader](https://github.com/fjellgrunn/agent-guides) and inspect the installed manifest.

The books include optional coding-agent exercises. See [AGENTS.md](AGENTS.md) for local use. The web reader can copy exercise instructions without contacting an external service.

## Run the first example

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books
```

Pick **one** of the following blocks. Each prints the same three lines.

```text
1250
900
missing
```

The last lookup asks for entry 1 in A. The [sample file](fixtures/entries.json) has only entry 0 in each account.

### Node.js 22.14+ or 24

```sh
cd examples/node
npm ci
npm run first --silent
```

[TypeScript source](examples/node/first.ts) · [How the index works](examples/node/lookup.ts)

### Python 3.11–3.14

```sh
cd examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r first.txt
python first.py
```

[Python source](examples/python/first.py) · [Windows instructions](https://getfjell.com/library/html/quickstart.html#task-3)

### Rust 1.89+ with Cargo and a C compiler

```sh
cd examples/rust
cargo run --quiet --locked --bin first
```

[Rust source](examples/rust/src/bin/first.rs) · The example package includes a native SQLite driver.

## More examples

From the checkout root, `python3 examples/python/tables.py` runs the [JSON and SQL example](examples/python/tables.py) using only the standard library and SQLite 3.37 or later. Other examples use pinned dependencies. Install them in a separate environment. Run Python with assertions enabled.

[Optional exercises](docs/advanced.md) include the original roster, HTTP, two-writer and cross-language examples. All fixtures are synthetic.

[Fourth edition release](https://github.com/fjellgrunn/books/releases/tag/v0.4.0) · [Third edition](https://github.com/fjellgrunn/books/releases/tag/v0.3.0) · [Second edition](https://github.com/fjellgrunn/books/releases/tag/v0.2.0) · [First edition](https://github.com/fjellgrunn/books/releases/tag/v0.1.0)

Third-edition EPUBs remain available for [Quick Start](https://github.com/fjellgrunn/books/releases/download/v0.3.0/fjell-quickstart.epub), [Basics](https://github.com/fjellgrunn/books/releases/download/v0.3.0/fjell-overview.epub), [Node.js](https://github.com/fjellgrunn/books/releases/download/v0.3.0/fjell-node.epub), [Python](https://github.com/fjellgrunn/books/releases/download/v0.3.0/fjell-python.epub) and [Rust](https://github.com/fjellgrunn/books/releases/download/v0.3.0/fjell-rust.epub).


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

When changing the browser example, run `npm ci` and `npm run reader` from `examples/node` before rebuilding. Run `npm run check:reader` to compare the generated script and license with the checked-in assets.

For a browser check, install `playwright==1.66.1` and run `python -m playwright install chromium` or set `FJELL_BROWSER_CHROMIUM` to a local Chrome executable. Run `python scripts/check_reader.py`. It serves the output on loopback and checks the example and the old bookmarks with and without JavaScript.

The three formats use the same [manuscripts](manuscripts). Listings are extracted from the unchanged checked-in examples. Original listings link to `v0.1.0`. Later listings link to `v0.3.0`. The [workflow](.github/workflows/check.yml) checks the distributed files, validates EPUB with EPUBCheck, rebuilds the books and runs the programs. Put the ten PDF and EPUB files next to [SHA256SUMS](output/SHA256SUMS) and run `sha256sum --check --strict SHA256SUMS`. The [catalog](output/catalog.json) records edition IDs, page counts, file digests, chapter links and source references.

Rebuilding the editions uses Pillow 13.0.0. The [ImageMath advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) had no patched version on PyPI during verification. The press processes only the supplied artwork and uses no ImageMath operations. Keep inputs trusted and review the dependency before a new build. Reading the distributed editions needs no Python packages.

## Rights

The [Apache License 2.0](LICENSE) applies to the example programs and build tools. The books and illustrations are published by Discursive. No additional license for those works is granted here. Font licenses are included in [assets/fonts](assets/fonts).
