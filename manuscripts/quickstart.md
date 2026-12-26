## Introduction | Read an Item by its full key

Fjell gives application records a common shape across databases, file stores and memory. An Item contains a key, event times and application fields. A primary Item has an independent ID. A contained Item adds a parent path, so two accounts can each have an entry numbered `0`.

To run the lookup, load the supplied Items, build the full entry key and read the amount. The Node.js example creates `find` with `reader(model, raw)` and calls `find(account, id)`. Python calls `MemoryStore.get(key)`. Rust calls `Reader::get` on a `MemoryStore`.

The examples use local fixtures rather than a database connection. In an application, select an adapter, validate the requested key and check access before reading. Later exercises verify that a batch preserves input order and that denied keys never reach the reader.

## First read | One key per record

Use the record kind, local ID and ordered parent location to build the key. Numeric zero is valid. A missing result has a separate representation.

### Worked example

| Account | Entry | Result |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |
| A | 1 | missing |

```json
{
  "kt": "entry",
  "pk": 0,
  "loc": [{"kt": "account", "lk": "A"}]
}
```

Changing the account selects another record with the same local ID. A/1 is absent. Choose one language on the next three pages. The first setup uses Git and downloads the locked dependencies.

## TypeScript | Read with a Node.js index

Use Node.js 22.14 or later in the 22 series, or Node.js 24. Start in a directory without a `books` checkout. `npm ci` installs the lockfile and the `first` script compiles the TypeScript before running it.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/node
npm ci
npm run first --silent
```

{{node-read}}

### Expected output

```output
1250
900
missing
```

`find(account, id)` builds and validates the complete key through Fjell Schema. On the final line, `??` prints `missing` for an absent result without replacing zero.

## Python | Read with MemoryStore.get

Use Python 3.11 through 3.14. On Windows PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1` in place of the two environment commands.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r first.txt
python first.py
```

{{py-read}}

### Expected output

```output
1250
900
missing
```

`first.py` loads the sample into `MemoryStore`. Its `amount` wrapper returns `missing` only when `get` returns `None` for the full key.

## Rust | Read with the Reader trait

Use Rust 1.89 or later, Cargo and a C compiler. The example package includes the SQLite adapter and compiles its native dependency. This binary reads a `MemoryStore`.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/rust
cargo run --quiet --locked --bin first
```

{{rs-read}}

### Expected output

```output
1250
900
missing
```

! ledger | An open ledger and pencil | In `src/bin/first.rs` change the first account argument to B in a disposable copy. The first two lines should then both be 900.

## Diagnostics | Interpret the lookup results

The first two requests hold the entry number fixed while changing the account. The third preserves A and changes the local number to an absent value. Compare the constructed key and returned value at each step.

| If you saw | Check first |
| --- | --- |
| 900 twice | The index may keep just the last row for entry 0. |
| 1250 twice | The reader may always select the first account. |
| Three missing values | A check may be treating zero as empty. |
| A value for A/1 | Look for a fallback to the first row. |

A symptom can have several causes. Inspect the resolved parent, the type of the local ID and the index lookup before changing code. Installation and compile errors occur before any read.

## Checkout | Verify the edition source

Return to the book checkout root for the following commands. Skip the first line if already there. Leave the Python environment active if you selected Python.

```sh
cd ../..
git status --short
git describe --tags --exact-match
```

A clean checkout has no tracked changes and identifies the edition as `v0.4.0`. A downloadable source archive has no Git metadata. Keep its version label and the relevant checksums with the run.

Inputs are in `fixtures`, runnable projects are in `examples` and lookup tools are in `scripts`. The Node, Python and Rust projects have separate dependency manifests.

## Diagnostics | Record a baseline run

Record the interpreter or compiler version, the edition, the working directory, the command and its exit status. Keep the original output before changing the example.

```text
Edition       v0.4.0
Directory     examples/python
Command       python first.py
Expected      1250, 900, missing
Observed      [fill from this run]
Exit status   [fill from this run]
```

An install failure or traceback records where execution stopped. Do not record the book's expected output as an observation. If setup fails, resolve it before comparing the lookup result.

## Exercise | Change the parent argument

In a disposable copy, change only the first request from A/0 to B/0. Keep the local ID and the remaining requests unchanged. Expect 900, 900 and `missing`.

| Language | File in the language directory |
| --- | --- |
| TypeScript | `first.ts` |
| Python | `first.py` |
| Rust | `src/bin/first.rs` |

Rerun the last example command in the language directory. Edit source rather than generated output. Restore the first request and rerun it. This check tests one changed parent with fixed fixture data.

## Verification | Establish the run environment

Confirm which checkout, toolchain and dependency versions will run the example. A test against a local fixture requires no cloud service. Identify whether an output comes from execution, source inspection or a transcript supplied by another operator.

| Available context | Appropriate request |
| --- | --- |
| Chat with pasted files | Predict the result, identify assumptions and suggest a test. |
| Read-only checkout | Trace a call and cite the exact source lines. |
| Disposable working copy | Write and run a focused regression test. |
| No permitted network | Inspect existing files and explain which verification requires a download. |

For a shared diagnostic, include exact inputs and the command result. Use only synthetic record values and redact personal paths and credentials.

## Verification | Test colliding local IDs

Store records with the same local ID under different parents and call the same lookup for both full keys. Reverse the request order to catch code that returns a fixed sequence.

```text
Given    entry 0 under accounts A and B
When     I ask for B, then A
Expect   900 followed by 1250
Keep     number 0 as an integer
Exclude  real accounts and external writes
```

Keep the expected outcome independent of the chosen implementation. A keyed index, a scoped SQL query and a direct scan can all meet this small fixture contract.

## Diagnostics | Trace the lookup call

Start with `fixtures/entries.json` and the first program for the chosen language. Trace the function that builds the entry key, the read using that key and the output conversion. Compare A/0, B/0 and A/1 at each boundary.

> Optional agent exercise | Return the key builder, lookup and print statement by source path. Propose one test that fails if the parent is omitted. Make no changes.

Verify the named call sites against the code. The first programs use local data and do not request a remote database.

## Diagnostics | Review a key conversion

Review the full constructor and the fallback for an absent value. Numeric zero can be a valid ID and a valid amount. Reject unintended coercion and check for absence explicitly.

> Optional agent exercise | Supply the key builder, one read and two synthetic keys. Request predicted results and one regression input. Compare those predictions against a local run.

Include the exact dependency pin when evaluating a package call. A proposed test is unverified until the command executes.

## Exercise | Detect an incomplete index key

Index A/0 and B/0 by the local ID alone on paper. The second write replaces the first. Reverse the insertion order and the erroneous answer changes. A full-key index returns the same two results in both orders.

Test both insert orders and read both entries after the second insert. Read from the index rather than a local copy of the inserted value. This distinguishes a working lookup from a passing check on fixture data.

## Components | Choose a key representation

A single store with a globally unique ID may only need its native key. When local IDs recur by parent or data crosses stores, document which components must preserve record kind, typed local ID and parent order.

Test where the application first converts the key into a database predicate, cache slot or public identifier. Verify that each conversion preserves the distinction required by later callers.

## Components | List pinned API guides

Use Python 3.11 or later from the book root. The helper needs only the standard library. If Python is unavailable, read `docs/context/index.json` directly.

```sh
python3 scripts/brief.py
```

The command lists 17 component IDs, versions and revision prefixes. It checks the guides against the example pins and file hashes. It does not inspect installed packages.

| Your example | Begin with |
| --- | --- |
| TypeScript | `schema` for the validated lookup |
| Python | `python-lib` for the memory store |
| Rust | `rust-lib` for the memory store |

## Components | Select guide sections

Use the component ID with `brief.py` to select matching guidance. The default prints text for an optional agent exercise. The second command returns the component's `AGENTS.md` section.

```sh
python3 scripts/brief.py schema
python3 scripts/brief.py schema --section start
```

Read the relevant API or verification section before integrating the package. A schema validator can reject malformed input. The application's access check decides whether a valid key may be read.

## Components | Inspect the guide contract

Read the component contract for the declared distribution, applicable operations and cited evidence. Use the contract as reference metadata for a versioned package.

```sh
python3 scripts/brief.py schema --section contract
```

| Field | Question |
| --- | --- |
| `distribution` | What would I install or check out? |
| `decision.skip` | When would this dependency add little value? |
| `integration` | What public surface should I inspect? |
| `exercise.reject` | Which case should a bad implementation fail? |
| `evidence` | Where can I verify a narrower claim? |

The example permissions describe limits on a test. They grant no access to service data or deployment operations.

## Components | Confirm a public export

Use the guide to locate an API declaration. Confirm the symbol is exported in the selected release and check how the example calls it.

```sh
python3 scripts/brief.py schema --section api
```

Compare the import in `lookup.ts` with the package entry point. For Python, use the installed module in the environment that runs `first.py`. For Rust, check the trait import in `first.rs`. A source file alone does not establish a public export.

## Components | Match the resolved version

The Node project locks npm releases and source archives. Python and Rust use exact source revisions for Fjell dependencies. A repeated `0.1.0` label identifies neither the commit nor the code selected by the build.

| Stack | Where the book records the choice |
| --- | --- |
| Node | `package.json` and `package-lock.json` |
| Python | `first.txt` and `requirements.txt` |
| Rust | `Cargo.toml` and `Cargo.lock` |

Compare the installed source against the full pin. Check the guide evidence revision separately. A shortened commit displayed by the helper is intended for reading, not as a replacement for the pin.

## Components | Inspect installed dependencies

Use the same environment for dependency inspection and the example run. `npm ls` identifies package resolution, Python's package metadata lists installed files and Cargo metadata describes resolved package sources.

```sh
npm ls @fjell/types --all
python -m pip show -f fjell-lib
cargo metadata --locked --format-version 1
```

Run only the applicable command from the language directory. Cargo may fetch locked dependencies. If the installed release predates bundled guides, use the matching pinned reference in `docs/context`.

## Verification | Check test prerequisites

A guide may include tests for the component repository and separate integration checks for a caller. A command written for the component source tree may not run in `books`.

```sh
python3 scripts/brief.py python-lib --section verify
```

Confirm the working directory, selected source revision and required resources. Identify whether a check uses memory, a local database or a remote service. Preserve skipped cases as limitations and do not attribute their expected outcomes to the run.

## Components | Read a local task procedure

Read the matching task procedure directly when a dependency or coding client does not discover its guide files. The command returns the selected Markdown section.

```sh
python3 scripts/brief.py rust-lib --section skill
```

Select only the step relevant to the operation. For key equality, compare complete typed keys in the current process before introducing a database or making dependency changes.

## Navigation | Query the lesson index

Run these commands from the checkout root. The first lists topics. The second includes the lesson blocks in a result for one topic.

```sh
python3 scripts/lookup.py
python3 scripts/lookup.py identity --include-text
```

Each route includes a topic, reason, probe and chapter links. Use its source excerpts to find the precise operation. For write conflicts, select `concurrency` and verify the example against the target adapter before generalizing.

## Verification | Record integration constraints

Record stable integration constraints alongside the caller. Include the full identity, access rule, projection and tests that distinguish denied and missing data. Identify version-specific behavior by package revision.

```text
Scope       account entries, public amount view
Identity    owner plus numeric entry number
Allowed     local fixture and the chosen reader
Check       reverse the two account requests
Exclude     private memo, real services
Evidence    record exact command and exit status
```

Keep the record short and link to the matching guide. Recheck the cited operation when the dependency changes.

## Batch reads | Accept a sequence of full keys

A batch request passes multiple keys to one caller. Define the output positions and handling of repeated keys before choosing a read strategy. This exercise accepts account and entry number pairs.

### Worked example

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 0]]
```

From `fixtures/batch.json`, the list includes a repeated A/0, denied B/0 and absent A/1. The grant allows only A. Produce one result for each request.

## Batch reads | Apply scope before retrieval

The public projection returns a number for an allowed, present record and JSON `null` for an absent or denied one. The internal path distinguishes denial, absence and read errors.

```json
[1250, null, null, 1250]
```

A/1 reaches the reader to establish absence. B/0 never reaches it. Propagate a failed read rather than converting the batch to a list of nulls. The exercise passes the grant separately. A service obtains it from authenticated session state.

## Batch reads | Preserve positions and duplicates

The output has one position per request in input order. Keep a position when the record is absent or denied. Omitting an entry can assign the next amount to the wrong key.

| Position | Request | Result for A |
| --- | --- | --- |
| 1 | A/0 | 1250 |
| 2 | B/0 | null |
| 3 | A/1 | null |
| 4 | A/0 | 1250 |

A bulk-read implementation may group allowed keys if it reconstructs their original positions, duplicates and missing results. Authorization still precedes the bulk call.

## Batch reads | Distinguish zero from absence

Use separate tests for numeric ID `0` and amount `0`. In a fresh copy, replace the amount for A/0 with zero and run the same batch.

```json
[0, null, null, 0]
```

A fallback based on truthiness can reject the valid ID or replace a zero amount with null. Use an explicit absence check. Verify the original fixture still returns 1250.

## Batch reads | Validate the complete input

Validate every pair before dispatching any lookup. This fixture accepts a nonempty account string and an integer from zero through 9,007,199,254,740,991. Malformed input rejects the whole request.

| Candidate | Decision |
| --- | --- |
| `["A", 0]` | Accept an ordinary typed pair. |
| `["A", "0"]` | Reject text in the numeric position. |
| `["A", false]` | Reject the Boolean. |
| `["A"]` | Reject the missing second field. |

Place an invalid pair at the end of an otherwise valid batch. Assert a validation error and no reader calls. A valid request whose Item is missing has a different outcome.

## Exercise | Implement a scoped batch

Use the existing reader and `fixtures/batch.json`. Accept the trusted grant separately. Return one amount or null per input in order. Preserve duplicates and zero. Propagate reader errors and skip denied lookups.

Test both exact public results and the actual calls. Keep the supplied answer and program pins unchanged while working in a disposable copy.

> Optional agent exercise | Implement one local helper and tests for output and lookup calls. Report the changed files and observed results.

## Verification | Record the read boundary

Instrument the reader to record the complete keys it receives. The direct loop checks scope first, then reads each authorized occurrence. The public response alone cannot detect a denied read whose value is discarded.

```text
Public    1250  null  null  1250
Calls     A/0   A/1   A/0
```

A/1 is in the call trace and B/0 is absent. A test that injects a reader which fails on B can verify the permission check precedes the lookup.

## Verification | Separate behavior from call counts

Assert that the output order remains stable and that denied keys never reach the reader. Treat a fixed count of reads as a property of the current loop.

| Always required | Can change after review |
| --- | --- |
| No denied lookup | Number of repeated permitted reads |
| One result per position | Order of internal operations |
| Explicit read failure | Implementation of the error type |

Deduplicate authorized reads only when repeated positions may share the same snapshot. When a caller requires a fresh read for every occurrence, deduplication changes the contract.

## Exercise | Run the supplied batch programs

Run one command group from the repository root after the setup for that language. The Node program requires a current TypeScript build.

```sh
cd examples/node
npm run build
node build/batch.js
```

```sh-rust
cd examples/rust
cargo run --quiet --locked --bin batch
```

```sh-python
python examples/python/batch.py
```

Each program prints one JSON object containing views for an A grant, a B grant and a separate fixture with a zero amount. A nonzero exit is a failed run. Keep build messages separate from the JSON.

## Verification | Compare all twelve projected values

Object member order is irrelevant for this output. The order of positions in each array is part of the contract.

```json
{
  "A":    [1250, null, null, 1250],
  "B":    [null, 900, null, null],
  "zero": [0, null, null, 0]
}
```

Save only the JSON as `answer.json` in the checkout root and run the independent checker.

```sh
python3 examples/check_answer.py answer.json
```

The expected success message is `All 12 public values match`. This result establishes the projected data, not the read trace.

## Exercise | Test rejected batch output

Run the standalone check with no filename. It tests one valid result and twelve wrong results.

```sh
python3 examples/check_answer.py
```

Then edit a correct `answer.json` to return 900 at the first null in the A list. Expect a nonzero exit. Restore the value and change integer zero to Boolean `false`. That must fail the type check even in a language where false compares equal to zero.

## Verification | Check which keys reached the reader

The output checker does not call the store. The runnable examples record calls using `calls.push` in Node, `calls.append` in Python and a cloned key in Rust.

| Grant | Expected calls for the direct loop |
| --- | --- |
| A | A/0, A/1, A/0 |
| B | B/0 |
| Empty input | No lookup |

A denied read can populate a cache, incur a request or record data in a log even if its result is discarded. Keep the trace internal and verify that the access check runs before retrieval.

## Diagnostics | Locate a wrong account result

When B/0 returns 1250 instead of 900, read the B Item in `fixtures/entries.json` independently. Compare the received key with the key passed to the reader. Then compare the stored value with the projection.

If the reader received A/0, inspect scope and key construction. If it received B/0, inspect the index key and the returned fields. Keep expected fixture values unchanged unless the underlying contract changes.

## Diagnostics | Isolate setup failures

Record the last successful setup step and the first failure. Confirm executable versions, working directory and dependency availability before changing code.

| Symptom | Check |
| --- | --- |
| A source fetch fails | Confirm Git access, the exact revision and connectivity. |
| A module is missing | Compare the active interpreter or importing folder with the install location. |
| Cargo cannot link | Check the host toolchain and native dependencies. |
| Types disagree | Inspect the resolved versions and the exact declaration in use. |

Keep the lockfile and type checks. A different dependency set cannot verify the pinned example. Report the application result as unknown until the program runs.

## Verification | Inspect changes and assertions

Compare the working copy with its original source. Inspect new files separately because ordinary `git diff` does not show their contents until added.

```sh
git status --short
git diff --stat
git diff
git diff --cached
```

Check which wrong results the tests still reject. Removing B/0 or changing exact equality to a type-only assertion reduces coverage. A new dependency, schema change or deployment operation is outside this local batch exercise.

## Verification | Compare two implementations

Run two readers on the same serialized input and send their outputs to the same parser and checker. Differences in whitespace and object field order do not affect this JSON contract. Array order and scalar types do.

If one implementation accepts a Boolean as an ID, compare its parser with an implementation requiring an integer. Add a shared invalid-input fixture. Compare an empty batch and range boundaries before claiming parity beyond the supplied example.

## Verification | Record observed results

Record the command, working directory, resolved version, exit status and observed result. List untested paths explicitly, including runs blocked before the program started.

```text
Change      Ordered amounts for a permitted account
Source      Commit and package pin
Test        Directory, command, exit status
Evidence    Public list and authorized call trace
Failure     Exact counterexample rejected
Unverified  Service identity, real backend, latency
```

Include the smallest failing or passing fixture and changed files. Keep a predicted result separate from the observed transcript.

## Components | Select the next API by operation

Choose a component that supplies the next required operation. Confirm availability in the exact version and verify its adapter and error behavior independently.

| Next problem | Start reading |
| --- | --- |
| A repeated create changes an existing entry | The storage adapter and its duplicate handling |
| A stale client writes an old value | Conditional operations and conflict tests |
| A screen keeps the last account's amount | Client state, cache keys and invalidation |
| Two stores give different totals | The portable model, bridge and contract checks |
| The caller needs related records | Query planning, limits and permissions |

If the current database constraint or projection already meets the requirement, keep it. A shared component is useful when callers need to preserve the same contract across a new boundary.

## Exercise | Test an existing application read

Choose a read-only development path. Use two synthetic parents that share a local ID. Trace where the application receives authenticated scope, builds the key and maps absence or denial to the public response.

Add a local regression test of those two records and run the application's own checks. Repeat against the actual adapter in an isolated environment if its key encoding or cache behavior is relevant. The book's local fixture cannot establish that behavior.

## Exercise | Check a candidate batch response

Compare this input with the required response. The lengths and most values are correct. Check each slot's type as well as its value.

```json
{
  "A":    [1250, null, null, 1250],
  "B":    [null, 900, null, null],
  "zero": [false, null, null, 0]
}
```

Save it as JSON and run `check_answer.py` against the file. Correct the rejected value. Then name the separate assertion needed to prove that denied keys did not reach the reader.

## Worked answer | Check types and read calls

The first value in the `zero` list is a Boolean. An allowed amount must be an integer. Python treats `False == 0` as true, so the checker compares both type and value. The parser rejects duplicate JSON object fields through `unique`.

{{quick-judge}}

Changing `false` to `0` repairs the output. To verify authorization, inspect the call trace or inject a reader that fails if it receives B under an A grant.
