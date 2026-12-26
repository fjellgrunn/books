## Introduction | Item lookups and Node.js storage

Fjell for Node.js defines typed Item keys and provides runtime validation, projections and storage adapters. Use `ComKey` from `@fjell/types` for an entry identified by its local number and account. Use `key(model, input)` from `@fjell/schema` to validate the complete address before lookup.

The first example builds a local index with `snapshot` and `identity`. The filesystem examples call `createContainedFilesystemLibrary` or `createContainedFilesystemLibrary2` from `@fjell/lib-fs`, then use `library.operations` to create, get and update Items by key.

The HTTP service checks access before reading a file or a cache and returns a projection. The file adapter is not a relational database or a session manager. Use Node.js 22.14 or later in the 22 series, or Node.js 24, with npm.

## First read | Run the contained Item lookup

Start in a new directory with Git and Node.js. If setup is already complete, run the last command from `books/examples/node`. The npm script compiles `first.ts` and runs it.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/node
npm ci
npm run first --silent
```

### Expected output

```output
1250
900
missing
```

{{node-read}}

The same numeric ID selects two different Items under A and B. Entry 1 in A is absent. The examples read local fixtures.

## Identity | Construct and compare a ComKey

`ComKey` describes the record kind, local ID and parent kinds. `entry("A", 0)` returns the `entry` kind with numeric ID zero and an `account` location for A.

{{node-key}}

Compare keys by value. JavaScript object equality compares references. Fjell Schema's `identity` encodes the record kind, typed ID and ordered parents for the local index.

{{node-compare}}

Indexing by `pk` alone would replace A/0 when B/0 is inserted.

## Lookup | Validate and index a snapshot

The model from `fixtures/accounts.json` requires a text account ID and integer entry ID. `snapshot` validates the full fixture, including duplicate keys and missing required parents.

{{node-index}}

{{node-find}}

The lookup validates each requested key through `key`. A valid absent key returns `undefined`. A text `"0"` in the integer position is a validation error.

## API | Project fields after authorization

Call `project` with the model, Item and view name. The example returns the `fields` of `amount`, which excludes the private `memo`.

{{node-view}}

The guarded call checks the requested account against a trusted grant before lookup. Keep this step even if the record is cached.

{{node-scope}}

! letters | A letter going into a mailbox | Check the complete response against the allowed fields and verify that it omits stored fields outside the projection.

## Tests | Verify scope, absence and zero

Test both parent scopes and the valid absent key. Check the exact result fields rather than only the amount.

{{node-test}}

{{node-grant}}

The guard takes a fixed grant in this test. A service obtains scope from its authenticated request context. Use `??` to supply a missing marker without replacing zero.

## Files | A store with one parent

From `examples/node`, run the following after setup. The program owns a temporary directory and removes it on completion. `Entry` extends the Item type with application fields.

```sh
npm run storage --silent
```

{{node-type}}

Supply the record and parent kinds in the first array and the corresponding folder names in the second. Pass the root directory and take the operations from the returned library.

{{node-files}}

## Files | Verify a duplicate create failure

Use `store.create(record, { key })` and read each result with `store.get(key)`. The explicit key includes the account parent.

{{node-create}}

{{node-duplicate}}

The second create of A/0 rejects with `EEXIST` on the cause. Verify that both original values survive. The expected final line is `duplicate rejected, A = 1250, B = 900`. A duplicate after an interrupted request does not by itself identify the writer.

## Source | Locate the lookup and projection

Read the following paths relative to `examples/node`. Follow key construction, fixture validation, lookup and projection separately. The unguarded fixture reader and the scoped service response have different call contracts.

| File | Responsibility |
| --- | --- |
| `fixture.ts` | Load the checked-in JSON as unknown data. |
| `lookup.ts` | Build keys, validate input, index records and produce a view. |
| `first.ts` | Demonstrate the public result and test a fixed grant. |
| `storage.ts` | Exercise real files in a temporary directory. |

> Optional agent exercise | Trace B/0 through the relevant functions. Identify the parent validation and the first point at which `memo` is excluded from the response.

## Dependencies | Resolve the package actually loaded

Run the commands inside `examples/node` after `npm ci`. `npm ls` shows how a package resolves through the tree. `npm explain` shows why it is present.

```sh
npm ls @fjell/types @fjell/schema --all
npm explain @fjell/types
```

The example uses npm releases and pinned source archives. For an archive, verify the full commit URL and lockfile integrity. A distribution version is not sufficient to identify its source. When several copies resolve, verify the one seen by the importing module.

## Dependencies | Locate matching public declarations

From the book root, use Python 3.11 or later to read the bundled guide sections. The files are also available under `docs/context`.

```sh
python3 scripts/brief.py types --section api
python3 scripts/brief.py schema --section use
python3 scripts/brief.py lib-fs --section verify
```

Read the declarations, validation guidance and filesystem checks for the package pins. A source checkout may contain files that are absent from the install. Check the package export map before adopting a deep import.

## Dependencies | Check NodeNext resolution

With `"type": "module"` and NodeNext, local TypeScript imports use the emitted `.js` filename. Import type-only symbols such as `ComKey` with `import type`. That symbol need not exist at runtime.

```text
lookup.ts       compiled into build/lookup.js
first.ts        imports ./lookup.js
build/first.js  resolves that file at runtime
```

Compile then run the emitted entry point with Node. If the same package ships browser imports, check those with Bundler resolution and an actual browser build. Each check covers its selected environment.

## Dependencies | Diagnose incompatible copies

When an assignment reports the same type name on both sides, inspect the declaration paths and resolved versions. Generic defaults and branded values can differ. For runtime errors, `instanceof` also depends on the constructor actually loaded.

Align compatible package versions through supported dependency ranges or exact pins. Reinstall into an empty consumer and compile the original import. Report the remaining duplicate paths or incompatible constraint. A broad cast cannot establish compatibility.

## Validation | Validate runtime input

A TypeScript annotation does not validate a path segment or parsed JSON. The fixture reader returns `unknown`. The schema validates the snapshot before indexing and checks requested keys before lookup.

@ Outside / Unknown JSON > Model / Check shape > Reader / Typed lookup

Test an invalid text ID in a numeric slot. Require validation to reject it before any lookup. A valid absent key must follow a separate path. An assertion that changes only the static type does not change either runtime value.

## HTTP example | Parse IDs before numeric conversion

Validate the raw path before calling `Number`. A canonical numeric segment has one spelling per ID. This avoids multiple textual routes for one logical key.

{{original-reply}}

### Fixture limits

`request.ts` accepts harbor or summit, season 2026 and a canonical integer of at most six digits. It rejects `00`, fractions and query strings. A general service should parse search parameters separately and verify the router's treatment of encoded path separators.

## HTTP example | Validate the ordered coordinate

`validateComKey(key, coordinate, context)` compares the built key against the application's declared kind order. Supply that coordinate independently of the request.

{{original-route}}

In this fixture the registration belongs to a season and the season belongs to a team. The URL begins with the team. The key lists the season before the team. Reverse the locations and require rejection before any store call. A valid key for another team still needs authorization.

## HTTP example | Convert wire event times

The wire Item contains event time strings. In-memory fields can use JavaScript dates. Verify key equality before hydrating the record and validate the incoming shape first.

{{original-hydrate}}

This fixture helper assumes an active record and checks `deleted.at` is null. It preserves that state while converting the other event times. For a general importer, test invalid timestamps, offsets and supported precision in a serialized round trip.

## HTTP example | Check the complete projection

`project(model, wire, "roster")` applies the declared projection after conversion to the validated wire shape. The stored Item contains fields and references that the response does not include.

{{original-view}}

Inspect the result's key, view name and fields. The key can disclose identity even if the field list is short. JSON serialization of this validated fixture is not a general-purpose conversion for arbitrary JavaScript objects.

## Files | A store with two parents

`createContainedFilesystemLibrary2` takes the record kind, ordered parent kinds, folder mapping and options. The HTTP example shows this variant and takes the store from `library.operations`.

{{original-fs}}

The location array is nearest first. The folder mapping names the record and parents in that order. `globalDirectory` points to a fresh temporary root. Automatic directory creation is enabled only for this local exercise.

## Files | Compare logical and physical keys

The file adapter maps a logical key to a path using its configured folders. Verify actual physical output. Route hierarchy, location order and directory hierarchy need not match.

### Worked example

```text
HTTP   /teams/harbor/seasons/2026/registrations/0
Key    registration 0, season "2026", team "harbor"
File   seasons/2026/teams/harbor/registrations/0.json
```

Changing the folder mapping can make existing records unreachable without changing their logical keys. Test an old file with the candidate reader and compare key, events and payload. A create-and-read test using only the candidate cannot establish backward readability.

## Files | Verify conflict classification on disk

A rejected promise could reflect denied filesystem access or a bad filename. Assert the error category and read the original record by its complete key after the failed operation.

### Worked example

{{original-only}}

The HTTP fixture's valid second create fails with `EEXIST` and the stored shirt remains 7. A different adapter may use a different error type. Keep the caller's conflict category distinct from the driver's code.

## Files | Test independent writers

A sequential duplicate test does not verify overlapping writes. Prepare two valid writes to the same empty key from independent clients, synchronize their start and record both outcomes.

```text
Writer 1     A/2, 1300 cents
Writer 2     A/2, 1400 cents
Expected     one success and one duplicate
Read back    exactly the successful value
```

Read back the winning value through a fresh reader and check the same local ID under another parent. Run the test in separate processes if production writers use separate processes. The supplied file exercise establishes only sequential rejection.

## Files | Commits and external effects

Validate and authorize before writing. Distinguish the committed record from delivery of a notification or another external effect. Prefer a durable operation record when effects must be safely retried.

| Observed state | Next action |
| --- | --- |
| No write attempted | Correct the input or access decision. |
| Write result unknown | Reconcile using the original operation ID. |
| Record present and effect pending | Resume the effect under its own retry policy. |

A thrown hook after commit does not prove that storage rolled back. On retry, compare the operation identifier and its intended input. An Item key identifies the record and cannot distinguish distinct requests for that record.

## HTTP example | Run the loopback service

From `examples/node` with dependencies installed, build and run the service. It allocates a temporary directory and an ephemeral loopback port. Its requests run in the same local exercise.

```sh
npm run build
npm run request
```

### Expected summary

```text
GET 200 | shirt 7 to 17 | scope 404 | malformed 400
```

The fixed synthetic grant allows harbor. The before-and-after checks read through HTTP, the file adapter and the projection. The example does not configure a production router or authenticate a user.

## HTTP example | Verify status, headers and body

Assert the exact status, JSON body and cache header. This service uses the same error body for denied and absent reads. Only an allowed miss reaches the file store.

| Request | Response in the exercise |
| --- | --- |
| Allowed harbor registration 0 | 200 with a roster view |
| Denied summit 0 or absent harbor 99 | 404 with an empty object |
| Registration number 00 | 400 with an empty object |
| POST to the read route | 405 with an Allow header for GET |

The method check also sends `Allow: GET` on a 405. Unhandled read errors are reported as a 500. Use both response assertions and an internal read trace to locate a misplaced access check.

> Optional agent exercise | Trace both 404 paths in `request.ts`. Verify that only the allowed miss reaches `store.get`.

## Cache | Authorize before reuse

Check current permission before reading the file or using a cached result. The example stores one projection in a process-local map with a fixed permitted team.

{{original-lookup}}

A shared service cache needs all parameters that affect returned data, including identity, projection and access scope when applicable. A scope in a key does not implement revocation. Re-evaluate permission before reuse.

## Cache | Measure file reads and responses

Repeat an allowed read and verify both its exact response and the absence of another store call. Issue denied, malformed and wrong-method requests and require rejection without a read.

{{original-contract}}

The counter stays at one for several different reasons. Test the response for each case. Clearing the map before the repeat changes the count but need not change the response.

## Cache | Invalidate derived data after updates

Await the authoritative update, invalidate the affected projection and read the full key again. This example changes one field and compares the entire new response.

{{original-edit}}

The example counts three file reads. The first request fills the cache, the valid absence at 99 checks the store and the reread loads the updated Item. An application must also invalidate dependent lists, filters and aggregates if the changed field affects them.

## HTTP example | HTTP and application caches

The response sets `Cache-Control: private, no-store`. The process still holds an application-managed map. Cache headers do not clear local component state or that map.

```sh
node build/request.js --serve
```

Open the printed loopback URL after the built-in checks. Expect shirt 17. Changing the team segment to summit returns 404 with `{}`. Press Enter in the server terminal to stop it. Inspect browser-managed copies and application state separately in a real client.

## HTTP example | Release listener and temporary files

Stop the listener and wait for its close event before removing its storage. The exercise owns the temporary directory and removes it in `finally`, including when an assertion fails.

{{original-cleanup}}

`npm test` includes a child-process check that sends requests, closes input and verifies an empty temporary directory. Verify a natural exit and cleanup. A test timeout is not evidence of shutdown.

## Asynchronous reads | Share only pending work

The helper in `sharing.ts` uses one map for pending reads of an authorized account and one immutable view. A call for the same full key can reuse the pending promise.

{{node-share}}

The map entry is set before the loader runs. Both fulfillment and rejection clear it. A later request starts a new load. The helper does not cache resolved results.

## Asynchronous reads | Handle derived promise rejection

`pending.finally(clear)` creates a second promise. If the original rejects and `clear` returns normally, the derived promise also rejects. Handling the original promise does not handle the derived one.

@ First promise / Callers catch > Cleanup / Runs once > New promise / Also rejects

The exercise uses `then(clear, clear)` with synchronous cleanup that returns normally. Both callers continue to receive the original failure. If cleanup can itself fail, handle that error explicitly. Do not suppress process-wide rejections.

## Asynchronous reads | Verify failed sharing and retry

Two same-key callers start in one turn. The first loader attempt throws a known error. The test checks one loader call and the exact reason seen by both callers.

{{node-failure}}

Run `npm run build` from the Node directory, then run this command.

```sh
node --unhandled-rejections=strict build/sharing.js
```

The test yields so an unhandled rejection can surface. An explicit retry verifies the failed read released its slot. The helper does not retry automatically.

## Cache | Evaluate Fjell Cache separately

Use `@fjell/cache` when the application needs the supported cache policies of that version. Inspect initialization, bounds, expiration, invalidation and disposal in the matching guide and the `EnhancedMemoryCacheMap` example.

| Requirement | Evidence to request |
| --- | --- |
| Share overlapping reads | One underlying load and the same failure for both callers |
| Retry after failure | A new load begins after the rejected one settles. |
| Terminate a script | A separate process returns when real work ends. |

Check whether the selected implementation already shares in-flight work. Keep the promise helper's tests separate from the library's behavior and run equivalent checks against the resolved package.

## Cache | Reject stale in-flight completions

Deleting a cached value after a write does not prevent an earlier read from filling the slot again. Capture a view generation when the read begins. Admit the result only if that generation and its authorization scope remain current.

```text
Read starts     generation 6, shirt 7
Write commits   generation 7, shirt 17
Read finishes   generation 6 is obsolete
```

Use a controlled promise to release the old read after the write. Check both cache insertion and client rendering. Wall-clock delays do not reliably impose this order.

## Asynchronous reads | Define cancellation ownership

A subscriber can stop waiting without cancelling the shared loader. Define who owns the underlying abort, how long the operation may run and what happens when the final subscriber leaves.

Use a controlled loader with two subscribers. Cancel one and require the other to receive its result. Then cancel both and count underlying cancellations. Verify a subsequent lookup can start fresh. The supplied promise helper has no cancellation API.

## Runtime | Verify process lifecycle

Referenced timers and listeners keep a Node.js process active. Cache housekeeping that should allow natural exit must not keep a one-shot command running. A service needs a referenced resource to remain available.

| Process | Resource that owns its lifetime |
| --- | --- |
| Lookup command | The active lookup and output |
| HTTP service | The listening server and outstanding requests |
| Queue worker | A live subscription or explicitly managed polling loop |

Test a child process with the selected options. For a command, require a natural zero exit. For a service, verify availability after idle and release listeners and subscriptions on shutdown.

## Client | Encode each path segment

Encode each path segment separately before joining the path. A slash in an identifier otherwise changes the route structure. Verify that the server reconstructs the original key.

```text
Team ID        North/South
Segment        North%2FSouth
Route suffix   /seasons/2026/players/0
```

The Node Lab `client-api` example checks a loopback request and verifies that reversed parents do not reach HTTP. Test encoded separators and literal percent signs through the deployed proxy and router. The book's fixed route accepts only its two literal team names.

## Client | Track request identity in UI state

Track pending, present, absent, denied and failed outcomes as the public disclosure policy permits. Include the full key and visibility scope when deciding whether a completion belongs to the active request.

| State | What a user should see |
| --- | --- |
| Loading | A progress indicator for the selected account |
| Ready | An allowed amount, including zero |
| Unavailable | The product's missing or denied message |
| Failed | A recoverable error without private details |

Delay a request, switch accounts and finish the old request last. Verify the former record does not appear in the new view. Test that an authorized zero value renders as present.

## Client | Scope provider lifetime

A React provider can supply a client or cache to its descendants. Recreating it on every render discards state. Sharing request-specific state between unrelated server renders can disclose data.

Scope server state to each request. Reset or replace client state on authorization changes. Test two consumers under one provider and a separate tree with a different scope. Complete the older request last.

The Node Lab `providers` example is an initial render check. Test hydration and subscription cleanup in your application separately.

## Diagnostics | Verify diagnostic field allowlists

Record stable operation and outcome fields without logging full requests, Items, credentials or paths. Include a safe correlation value if required by policy.

```json
{"operation":"read","outcome":"unavailable"}
```

The child-process test inspects both streams with trace logging and checks for selected private fixture fields and temporary paths. This detects known regressions. Test newly added sensitive fields and keep allowed diagnostics explicit.

## Dependencies | Exercise the installed archive

Compile a minimal consumer outside the workspace with the exact package archive and its declared peers. Verify exported entry points, declaration targets and shipped guide files. For earlier releases, identify which guide files require a separate reference.

Check strict NodeNext resolution and run the emitted code. For a browser target, also exercise the Bundler configuration. Record the artifact integrity, resolved dependency tree and exact failing import. A source tree can resolve files absent from the archive.

## Verification | Match tests to integration claims

Select the smallest test that exercises the claimed boundary. A mock can test how a caller maps an error. Inspecting physical paths requires the actual file adapter. Route tests need a listener or the target server framework.

| Claim | Suitable evidence |
| --- | --- |
| Parent order matters | A typed key and a reversed path rejected before I/O |
| Create preserves data | Real file read after a second create |
| Policy precedes storage | Call trace for denied and missing inputs |
| HTTP shape stays fixed | A second client comparing the full response |
| The process can exit | Strict child run, exit status and cleanup |

The loopback exercise does not verify deployed proxies, credential handling or revocation. Test those with synthetic records in a representative isolated environment.

## Verification | Record compatibility and results

Record Node and npm versions, package sources, commands, exit statuses and observed response and read traces. List any prerequisites or boundaries the run did not cover.

When storage changes, verify that the new reader can open old files and determine whether the old reader can open newly written files. A source rollback does not reverse physical data changes.

## Exercise | Implement an ordered batch lookup

Return one amount or null per validated request in order. Check the supplied grant before any read, preserve duplicates and zero, and propagate a failed read.

### Worked example

The A grant allows the first and repeated A/0. B/0 is denied and A/1 is absent.

{{node-batch}}

Test with a reader that throws on a B call and a separate store where A/0 has amount zero.

## Worked answer | Assert the batch read trace

Wrap the actual fixture lookup and record each full key. The trace detects an unauthorized read even if the projected response contains null for it.

{{node-spy}}

Run `npm run build` and `node build/batch.js` in the Node directory. The program also checks the B grant, an empty batch, malformed input and the zero-cent copy. The original A/0 remains 1250. Keep the no-denied-read assertion independent of the loop's exact call count.
