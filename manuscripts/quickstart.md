## First run | Choose your route

You have a November statement, two purchases and a question. Can the program on the other side of the handoff read the first purchase as belonging to the same statement? A correct total is useful. A correct total in the wrong account is a serious mistake.

Get the examples with Git. Start each language route at the root of this checkout. Use the published tag so that the source lines match this edition.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/books.git
cd books
```

| If you have | Turn to |
| --- | --- |
| Node.js 22.14+ or 24 | Page 4 |
| Python 3.11 to 3.14 | Page 5 |
| Rust 1.89+ and a C compiler | Page 6 |

Choose one. The first install downloads dependencies. The ledger is synthetic and runs without a database server, browser, credentials or cloud account.

## Node.js | Run the TypeScript version

Start a terminal at the root of the checkout. The Node project contains two programs. Run just the ledger for now.

```sh
cd examples/node
npm ci
npm run build
npm run quick
```

The compiler checks the source and emits JavaScript into the local build directory. The runner prints a JSON object. Ignore key order and whitespace when comparing your result with the one below.

```json
{
  "entry": 0,
  "rows": 5,
  "amountMinor": -1250,
  "currency": "USD",
  "totalMinor": -3550
}
```

The example uses the source revisions locked in the project. You can inspect them in `package.json` and `package-lock.json`. The script has already tried to open a packet under the wrong key and checked that the codec rejected it. Continue on page 7.

## Python | Run in a clean environment

Create a virtual environment first. These commands use a POSIX shell. On Windows, use the activation script for your shell under the environment’s Scripts directory.

```sh
cd examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python quick.py
```

The first purchase should be `-1250` and the total `-3550`, both in USD cents. The entry identifier is the integer zero. There are five complete records in the set.

Look in `quick.py` for the model and raw data reads. The paths are resolved relative to the script, so changing directories after installation cannot quietly point it at another ledger.

> If installation stops | Check that Git is installed and that pip belongs to the active environment. These examples fetch specific GitHub revisions. A similarly named registry package may describe a different contract.

Continue on page 7. Keep this environment active if you intend to try the three-language relay.

## Rust | Run the locked binary

The project uses the 2024 edition of Rust. It also contains the SQLite example for the last volume, so have a C compiler available for the bundled database library.

```sh
cd examples/rust
cargo run --locked --bin quick
```

Cargo may take a little time on the first build. The last line on standard output contains five fields. Expect entry zero, a count of five, the amount `-1250`, the currency USD and the total `-3550`.

The binary includes the two ledger files at compile time. If you edit a fixture, run the Cargo command again to rebuild. Executing an old binary directly would still give you the old example.

> What the lock does | Cargo checks the resolved dependency graph against the lockfile. Keep it intact while reproducing the example. A successful build confirms the code compiled. The assertions in the program establish the data result.

Continue with the ledger itself. You can return to this directory later to run the guarded write exercise.

## Inspection | Why five records?

Open `fixtures/ledger-items.json` from the checkout root. You will find only two amounts. The remaining three records explain whose money this is, which statement it belongs to and where it was spent.

| Kind | Identifier | Meaning |
| --- | --- | --- |
| Account | acct-7 | Travel |
| Statement | 2026-11 | November |
| Entry | 0 | Books, -1250 |
| Entry | 1 | Maps, -2300 |
| Merchant | m-9 | North Pier Books |

The statement belongs to the account. The entries belong to the statement. Both purchases refer to the same merchant. A second account may use its own entry zero in its own November statement.

The merchant has an identity outside the statement. Correcting the merchant’s name should leave every entry key unchanged. This is the first distinction to carry into a real project.

> Check your result | The number five counts records in the snapshot. The amount total uses only the two entries for the selected statement.

## Inspection | Read the domain

The other file, `fixtures/ledger.json`, describes the kinds of record that can appear. Find the entry definition. It says the local identifier is an integer and the two required parents are statement and account, in that order.

@ Entry / 0 > Statement / 2026-11 > Account / acct-7

Read the declaration of the merchant reference separately. It restricts the target kind. In a complete snapshot, the target must also be present. Replace the merchant with a second account and the link will fail even if the number of rows remains five.

Finally look for the summary view. It names two fields. A complete entry also contains a category, event data and the merchant link. The summary omits those on purpose.

! ledger | A train rounds a fjord beyond a desk with a ledger, a ticket and coins. | An entry number identifies a purchase only within a statement and its owning account.

## The same operation | TypeScript and the key

The TypeScript program starts with ordinary JSON. A domain check makes its contents usable for this ledger. It compares canonical identities so that two separate JavaScript objects can name the same record.

{{quick.ts}}

The application chooses the storage scope `travel`. The packet is a complete persisted representation. The final call asks the codec to check it against the expected key. An application index could replace the linear search once the collection grows.

## The same operation | Python and the owner

Python builds the address in the opposite direction from the written location array. Start with the account. Add the statement and then the entry. Each step puts the new immediate parent first.

{{quick.py}}

The generator expression selects the Item whose key equals the complete address. Comparing the entry number alone would work on this miniature dataset by accident.

The body can now be stored or handed to another component. For this exercise the code decodes it immediately and compares the whole result with the original.

> Change one thing | Add an entry zero under another statement in a separate fixture. Include its parent. The current lookup should still select November. An unscoped search would make its answer depend on list order.

## The same operation | Rust and the result

The Rust example uses a parsed domain and a vector of Items. A failed operation returns an error to the caller. The question marks propagate it so that a broken step cannot quietly turn into an empty ledger.

{{quick.rs}}

The optional expected key on the last line is useful when the caller knows what it requested. Keep that evidence. If the wrong packet arrives, a valid body alone is insufficient.

All three examples now hold the same first purchase. The next step intentionally discards information.

## The read side | Make a smaller answer

A statement screen needs an amount and currency. The named summary view produces a small response while retaining the full address.

```json
{
  "format": "fjell.view/1",
  "key": {
    "kt": "entry", "pk": 0,
    "loc": [
      {"kt": "statement", "lk": "2026-11"},
      {"kt": "account", "lk": "acct-7"}
    ]
  },
  "view": "summary",
  "fields": {"amountMinor": -1250, "currency": "USD"}
}
```

The example prints a shorter receipt combining selected values with a count and total. That receipt is specific to this exercise. The object above is the actual shape of the entry view.

Keep the complete Item on the trusted side. Replacing a stored record with a summary would discard the very fields the view was designed to omit.

## Arithmetic | Count the right money

The ledger uses integer minor units. The amount `-1250` represents a debit of 12.50 US dollars. Adding the maps purchase gives a total debit of 35.50 dollars. The program keeps the minus sign throughout.

{{sum}}

The parent comparison is doing as much work as the addition. It selects the exact statement. The currency check rejects a mixed unit. A conversion between currencies would need a rate, a date and a rounding rule belonging to the application.

> Make a test fail | In a private copy change only the second currency to EUR. Run again with assertions enabled. The program should refuse the total. Restore USD before continuing. Keep real financial validation active even when test assertions are disabled.

## Failure practice | Deliver the wrong packet

Suppose a cache returns the first purchase when the application asks for the second. Both are valid entries. Both have the same merchant, parent and currency. A check that looks only at kinds and fields would accept either one.

{{refusal}}

This is why the expected key crosses the boundary with the read. The code treats refusal as the expected outcome of an intentionally bad test. A normal read should surface an unexpected mismatch to the caller.

### Now remove the merchant

The second negative test presents the first four rows as a complete snapshot. It fails because the merchant link no longer resolves. A page of four records could be perfectly useful. Only claim a closed snapshot when the referenced targets and mandatory parents are present.

## Optional laboratory | Pass the packet on

For this exercise install all three routes first, build the TypeScript project and run the Rust binary once. From the checkout root, using the active Python environment, run the relay.

```sh
python examples/relay.py
```

The first program writes the body of the first purchase. Each reader opens those bytes under the expected address and checks every field against its own fixture. It must refuse the same bytes for entry 1 and for entry 0 under another account. It then returns its local statement total.

| Writer | Readers |
| --- | --- |
| Node.js | Node.js, Python, Rust |
| Python | Node.js, Python, Rust |
| Rust | Node.js, Python, Rust |

Nine successful lines mean each ordered pair passed, including each language reading its own work. Only one entry travels in each exchange. Sending a full account requires a complete snapshot and a transfer plan.

> Try it offline | Keep the built project and dependency caches. The Rust relay uses Cargo’s offline mode. Prepare the locked build first, then repeat without a database or network service.

## Next project | Take one real question

Choose a small data flow you own. A useful starting point is an answer that must remain true when two applications read the same record. Write that answer down before choosing the adapter.

### Four facts to collect

Give the record its complete key. Decide whether it has a mandatory owner. Identify any independent reference whose access must be checked. Name the fields that a client actually needs.

### Four results to demand

Recover the complete record after storage. Reject the right body under the wrong key. Compare the public answer with the expected view. Check one meaningful failure such as a stale edit, denied reference or incomplete import.

If those tests already pass with the system you have, keep it. If the same rules are repeatedly hand-coded across boundaries, try a shared profile on a small fixture.

Finish with the language volume closest to your work. The Node.js book follows a real request. The Python and Rust books both ask which version of a registration an editor is allowed to change.
