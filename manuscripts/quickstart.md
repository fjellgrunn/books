## First read | Get one amount

Read entry 0 in account A. The result is `1250` cents. Switch to B and the result is `900`. Only the account changed.

| Account | Entry | Result |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |
| A | 1 | missing |

The table shows all three results the example prints.

### The key for A and 0

```json
{
  "kt": "entry",
  "pk": 0,
  "loc": [{"kt": "account", "lk": "A"}]
}
```

The key holds the type, the local ID and the parent account. Zero is a valid ID. An absent entry is a separate result.

> Pick one language | Each of the next three pages runs the same lookup. Use just the one for your stack. Git and an internet connection are needed for the first install.

## TypeScript | Run with Node.js

Use Node.js 22.14+ or 24. Start in a folder with no existing `books` checkout. These commands install the locked packages, compile TypeScript and run the example.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
cd books/examples/node
npm ci
npm run first --silent
```

### What runs

{{node-read}}

### Expected output

```output
1250
900
missing
```

`find` is defined in `lookup.ts`. It uses Fjell Schema to check the key. The `??` operator preserves an amount of zero.

## Python | Run with Python

Use Python 3.11 through 3.14. The commands below work on macOS and Linux. In Windows PowerShell use `py -3 -m venv .venv` and then `.\.venv\Scripts\Activate.ps1` for the two environment steps.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r first.txt
python first.py
```

### What runs

{{py-read}}

### Expected output

```output
1250
900
missing
```

`MemoryStore` keeps the sample in memory. The `amount` function in `first.py` returns `missing` only when `get` returns `None`.

## Rust | Run with Cargo

Use Rust 1.89 or later, Cargo and a C compiler. The example package also includes the SQLite adapter. The first build compiles its native dependency.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
cd books/examples/rust
cargo run --quiet --locked --bin first
```

### What runs

{{rs-read}}

### Expected output

```output
1250
900
missing
```

! ledger | An open ledger and pencil | In src/bin/first.rs, change the first call from account A to B. Run the Cargo command again. Both of the first two lines should now read 900.
