# Fjell Field Library

**Timothy O'Brien** · Published by **Discursive** · Second edition

[Try the lookup in your browser](https://getfjell.com/library/html/quickstart.html#task-1). Entry `0` holds `1250` cents in account A and `900` in account B. You need both the account and the entry number to find the right amount.

## Pick one book

| Book | What you'll do | Download |
| --- | --- | --- |
| [Fjell Quick Start](https://getfjell.com/library/html/quickstart.html#task-1) | Run a lookup in your language. | [PDF](output/pdf/fjell-quickstart.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.2.0/fjell-quickstart.epub) |
| [Fjell Basics](https://getfjell.com/library/html/overview.html#task-1) | Use the same key in a JSON document and a SQL table. | [PDF](output/pdf/fjell-overview.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.2.0/fjell-overview.epub) |
| [Fjell for Node.js](https://getfjell.com/library/html/node.html#task-1) | Select response fields and handle a duplicate file write. | [PDF](output/pdf/fjell-node.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.2.0/fjell-node.epub) |
| [Fjell for Python](https://getfjell.com/library/html/python.html#task-1) | Create, edit and delete records. Save a report in DuckDB. | [PDF](output/pdf/fjell-python.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.2.0/fjell-python.epub) |
| [Fjell for Rust](https://getfjell.com/library/html/rust.html#task-1) | Try the same update in memory and in a SQLite transaction. | [PDF](output/pdf/fjell-rust.pdf) · [EPUB](https://github.com/fjellgrunn/books/releases/download/v0.2.0/fjell-rust.epub) |

## Run the first example

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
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

[All downloads](https://github.com/fjellgrunn/books/releases/tag/v0.2.0) · [First edition](https://github.com/fjellgrunn/books/releases/tag/v0.1.0) · [Reading paths for agents](docs/playbooks.md)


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

Each edition uses the same [manuscripts](manuscripts) and extracts its listings from the checked-in examples. The [workflow](.github/workflows/check.yml) checks the distributed files, validates EPUB with EPUBCheck, rebuilds every edition, and runs the programs. For downloads, put the ten PDF and EPUB files next to [SHA256SUMS](output/SHA256SUMS) and run `sha256sum --check --strict SHA256SUMS`. The full [catalog](output/catalog.json) also has page counts, file digests, chapter links and references.

Rebuilding the editions uses Pillow 13.0.0. The [ImageMath advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) had no patched version on PyPI during verification. The press processes only the supplied artwork and uses no ImageMath operations. Keep inputs trusted and review the dependency before a new build. Reading the distributed editions needs no Python packages.

## Rights

The [Apache License 2.0](LICENSE) applies to the example programs and build tools. The books and illustrations are published by Discursive. No additional license for those works is granted here. Font licenses are included in [assets/fonts](assets/fonts).
