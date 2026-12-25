# A test to go with each question

Choose a question before installing a library. Run `python3 scripts/lookup.py` at the checkout root and ask for a named path, for example `python3 scripts/lookup.py migration --include-text`. The output includes links to chapters and the code each chapter quotes. Use the [installation instructions](../README.md) for the chosen stack.

## Would an Item solve a real problem?

Use `adoption` and `identity`. Write the owner's path and a sentence that would still be true after a transfer. A player survives a transfer. A registration belongs to a particular team and season. Read registration zero in both teams. The answers should differ even when the shirt numbers match. If you have one simple query, a stable schema and no transfer boundary, keep the original query.

## Can we change storage?

Use `migration` and `report`. Run [crossing.py](../examples/python/crossing.py). It loads the 27 records, moves the registrations into SQL and through nested documents, and compares all the records by typed key. A document filed under the wrong season must fail. Then run [office.py](../examples/python/office.py). Reopen both captures, check the historical shirt and try to create an edition twice. A successful transfer should preserve the original 7 and expose the corrected 17 only where intended.

## Can we change programming language?

Use `relay`. Build the three quick starts and run [the relay](../examples/relay.py). Look for nine successful lines with entry zero, −1,250 USD minor units and a total of −3,550. Every reader must reject entry one and a same-numbered entry at the other account. A passing ledger exercise covers a single packet at a time. Test an entire roster independently.

## Can we retry a request?

Use `create`, `api` and `cache`. Run `npm test` in [the Node.js example](../examples/node). Expect a duplicate rejection with the original cause, HTTP 400 for a malformed address, HTTP 404 for the other club, a reduced public response, and a new value after invalidation. Check both process streams and local cleanup. Before handling an ambiguous timeout, read back the authoritative result with the original scope and check the operation record. The lab cannot establish distributed cache coherence or authenticate a real user.

## Can two officials edit safely?

Use `concurrency`. In [the Rust example](../examples/rust), run `cargo test --locked --bin guarded`. Require one winner, a conflict for the stale writer and no other changed Items. Run `cargo run --locked --bin guarded` and compare the rollback with the later commit. Do this again against the database and isolation level you plan to use.

## Can a public screen show only the approved result?

Use `frontend`. Follow [Matchday](https://github.com/fjellgrunn/example-matchday/tree/v0.1.0) and compare the Vue board before and after an operator's correction in Streamlit. A disallowed goal changes the board from 2–1 to 1–1. Keep the original edition readable. Confirm that the transfer includes only the public fields. This demonstration uses known fixtures and has no authority over a league's real results.
