## Introduction | Follow a request through Node

An agent can add a TypeScript interface that makes your editor happy while the HTTP handler still accepts the wrong data. The compiler sees declared types. A live route receives text and bytes. This book follows one account lookup across that gap and back to a client.

You will start with a runnable example, isolate a filesystem write and decide how to handle a request that fails while two callers wait. Each step gives the agent a narrow decision. You keep the business rules and the evidence for accepting its work.

> First prompt | Trace the path from a route parameter to the returned cents. Mark where input is checked, where permission is decided and where the private memo disappears. If a step is absent in the example, label it as work the real service still needs.

Have Node.js 22.14 or later in the 22 series, or Node 24, and npm available. Use a clean checkout. The exercises use local files and artificial accounts. No cloud credentials are needed.

## First read | Read an entry

Read entry 0 in two accounts. A returns `1250` cents and B returns `900`. Asking for entry 1 in A returns `missing`.

Use Git and Node.js 22.14+ or 24. If you already ran the Quick Start, stay in `books/examples/node` and run just the last command.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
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

The script compiles TypeScript and runs `first.ts`. Select the file name above a listing to see the whole program.

{{node-read}}

## Identity | Build a key

Import `ComKey` from `@fjell/types`. It describes a record identified by its own number and a parent account.

{{node-key}}

For `entry("A", 0)`, the type is `entry`, the ID is the number zero and the only parent is account A.

### Compare by value

JavaScript compares objects by reference. Fjell Schema's `identity` function makes a string from the type, the ID and the ordered parents. Equal keys give equal strings.

{{node-compare}}

> Use the full key | A map indexed only by `pk` would put both accounts under zero. Writing B would overwrite A.

## Lookup | Index the records

The sample has two accounts and two entries. The model in `fixtures/accounts.json` requires a text account ID and an integer entry ID.

### Build once

{{node-index}}

`snapshot` validates this complete input set. It rejects two rows with the same full key or an entry whose account is absent.

### Read many times

{{node-find}}

`key` checks the requested key against the model. A valid request for an absent entry returns `undefined`. The string `"0"` fails the integer check. Keep those two outcomes distinct.

## API | Return only the amount

The stored entry has a `memo` field. The public response should contain only `cents`. The model declares a view named `amount` with that one field.

{{node-view}}

Check the requested account against a trusted grant before looking up the record.

{{node-scope}}

! letters | A letter going into a mailbox | The caller receives just the fields selected for the response. Check permission separately, even if the result comes from a cache.

## Tests | Check the response

Start with the stored rows. These assertions check that the lookup used the right account and that an absent record stayed absent.

{{node-test}}

Next, give the caller access to A only. B exists, but the caller gets no result for it.

{{node-grant}}

The first argument is a fixed test grant. In a service, derive it from the authenticated request. Never let a client choose its own grant.

> Zero cents | Use `value ?? "missing"` when the value can be zero. A truthiness test would incorrectly label zero as missing.

## Files | Save one entry per account

The optional `storage.ts` program uses `@fjell/lib-fs`. It creates a temporary folder and deletes it when the program finishes. From `examples/node` run this command.

```sh
npm run storage --silent
```

The type adds the application's two fields to a Fjell Item. The record helper supplies the key and managed event timestamps.

{{node-type}}

Pass the entry type first and the parent type second. List the folders in that same order.

{{node-files}}

## Retry | Protect the first write

Write both entries using their full keys. Each amount must come back from its own account.

{{node-create}}

Now try to create A/0 again with a different value. Check for the specific file-exists error and read the first value back.

{{node-duplicate}}

The adapter logs the expected error. The last line should read `duplicate rejected, A = 1250, B = 900`. A duplicate tells you the key was taken. Compare the stored value with your intended write before treating a retry as successful.

## Read the project | Give your agent a small map

The example spans a typed key, a schema, a read function and a projection. Start with these files before giving a coding tool the entire repository. All paths in this table are relative to `examples/node`.

| File | Responsibility |
| --- | --- |
| `fixture.ts` | Load the checked-in JSON as unknown data. |
| `lookup.ts` | Build keys, validate input, index records and produce a view. |
| `first.ts` | Demonstrate the public result and test a fixed grant. |
| `storage.ts` | Exercise real files in a temporary directory. |

> Prompt for Claude Code | Trace B/0 through the first three files. Show which function knows the parent kind, which checks the actual identifier and which decides what may leave the service. Point out the difference between the unrestricted fixture lookup and the guarded response.

Check that the agent noticed that last distinction. Returning a stored snapshot directly could restore the private memo to a public interface.

## Read the project | Resolve the package you use

The sample depends on published npm packages and pinned source archives. Two libraries can share a namespace while having different installation histories. Have the agent inspect the dependency tree before reasoning from an online example.

```sh
npm ls @fjell/types @fjell/schema --all
npm explain @fjell/types
```

Run these inside `examples/node` after `npm ci`. The first shows installed versions and their parents. The second explains why a package is present. If you see more than one copy, identify which import each caller resolves.

A source archive can keep its package version while its contents change. Match the exact commit in the URL and the lockfile integrity value. A package name and a short version string cannot establish those details by themselves.

> Review point | The examples deliberately preserve their source pins. A guide published later can help you find a concept. Use the copy in this edition to reason about the actual code here.

## Read the project | Find the right guidance

From the book root, use the bundled guide reader to retrieve a narrow source map. These commands need Python 3.11 or later. You can also open the corresponding files under `docs/context`.

```sh
python3 scripts/brief.py types --section api
python3 scripts/brief.py schema --section use
python3 scripts/brief.py lib-fs --section verify
```

The first map points to declarations for the key types. The second addresses the decision to validate a portable model. The third identifies checks for a filesystem adapter. A source test can use files that are absent from a consumer package.

> Brief for ChatGPT | Given the package pins, the exported declarations and the lookup function, propose a type-safe change. Cite the declaration that supports each imported name. Mark anything that depends on the filesystem instead of the model.

Treat any suggested deep import as a reason to inspect the package's export map. A path that happens to exist in a repository may disappear from its built tarball.

## Read the project | Keep ESM imports honest

The sample declares `"type": "module"`. Its compiler uses NodeNext for both modules and resolution. You will see imports ending in `.js` in files whose names end in `.ts`. Those are the names that must resolve after compilation.

```text
lookup.ts       compiled into build/lookup.js
first.ts        imports ./lookup.js
build/first.js  resolves that file at runtime
```

A TypeScript-only symbol such as `ComKey` belongs in an `import type` declaration. The compiler can erase it. Asking Node to import it as a runtime value can fail even when the editor knows its definition.

Run a clean build and invoke the compiled entry point with Node. A browser bundler can resolve names differently. If your project targets both environments, add a second type check with Bundler resolution and exercise an actual browser build. Passing either one on its own establishes only that environment.

## Read the project | Recognize duplicate types

Two installations of a dependency can cause a surprising error. The compiler prints the same type name on both sides of a failed assignment. The declarations might come from distinct releases, use different generic defaults or refer to separate branded values.

Check the first diagnostic before changing application types. Compare the declaration paths and full dependency chains. For classes, also check whether a runtime error constructed in one package passes an `instanceof` test against the constructor imported by another.

### A repair to request

Align the compatible package family through its supported dependency ranges or released exact pins. Reinstall into an empty consumer and compile the original example. Keep the lockfile diff and any remaining duplicate paths.

> Stop condition | If no compatible set resolves, give the maintainer a small typed consumer that reproduces the issue. A forced install or a broad cast would hide the evidence the maintainer needs.

## Validate the boundary | Know what a type cannot check

A route parameter begins as text. A parsed JSON body can contain a Boolean where your code expects a number. The annotation on `entry` tells a TypeScript caller what to supply. It cannot turn external data into a validated argument.

The fixture helper returns `unknown`. That choice makes the boundary easy to see. The schema reads the complete input before the program constructs its index. The call to `key` checks the requested address against that same model.

@ Outside / Unknown JSON > Model / Check shape > Reader / Typed lookup

Ask an agent what would happen if the application used a type assertion immediately after parsing. The malformed value would still exist at runtime. A compiler that trusted the assertion would simply stop pointing out some possible mistakes.

### Negative example

Try a string ID in the numeric position. Require a validation error before lookup. A well-formed but absent integer key should take the separate missing path.

## Validate the boundary | Parse the route once

The HTTP exercise in `request.ts` accepts a deliberately small route. It names one of two teams, fixes the season at 2026 and accepts a canonical decimal registration number of at most six digits.

{{original-reply}}

The route expression runs before `Number(id)`. That ordering rejects `00`, an empty segment and decimal fractions. A direct numeric conversion would accept some values that the canonical route excludes. Two spellings for a single key can also produce duplicate cache entries.

The example operates on the raw URL and expects no query string. If your service supports query parameters, separate the path from the search portion and validate each parameter. Define how your router handles encoded slashes before putting an arbitrary team name in a segment.

## Validate the boundary | Construct the coordinate

The roster stores a registration inside a season inside a team. The array on the key lists season first. The HTTP path runs from team to season to registration. Your agent needs to see both orders.

{{original-route}}

The coordinate is defined by the application and expects the sequence `registration`, `season`, `team`. A validator that learns the expected sequence from the incoming key would have no independent rule to check.

> Try a mutation | Reverse the two locations in a scratch test and require a validation failure before the store is called. Then try a different valid team. Its shape may pass while the caller's grant still prevents access.

## Validate the boundary | Handle dates on the way in

An Item returned by a library can hold JavaScript dates. A JSON document carries strings. Treat conversion as a separate operation and check identity before using unrelated data to populate the typed record.

{{original-hydrate}}

The roster program calls this helper after schema validation. Its input is the active record for a known registration. The check on `deleted.at` makes that assumption visible. The function does not turn a historical record into an active one.

For a general importer, decide whether to reject invalid timestamps, how to treat offsets and which precision must survive. Ask for a round trip with a known instant and a rejected malformed string. Check the serialized result as well as the in-memory type.

## Validate the boundary | Choose an external view

The roster's internal object contains a reference to a player, several event times and the dates of the registration. The reader needs the shirt number and position. The projection defines those visible fields.

{{original-view}}

In this fixture the JSON conversion turns dates into wire values and leaves the selected data in the shape expected by the model. JSON copying can lose unsupported values in arbitrary JavaScript objects. Keep this conversion tied to the validated domain.

Inspect the entire response. The view includes a key and a view name alongside the field values. If a product requires anonymous results, the key itself may reveal too much. Agree on an explicit audience before treating a projection as public.


## Persistence | Configure a contained store

A one-parent entry and a two-parent registration require different mappings in the filesystem example. Use the constructor whose type parameters describe the actual path. Here is the registration setup from `request.ts`.

{{original-fs}}

The first array names parent kinds in nearest-first order. The second names the folders for the item and its parents. The root is a fresh temporary directory. Automatic directory creation is convenient in this isolated program.

> Ask the agent | Show how the route, the location array and the physical path differ. Read the adapter's actual output before claiming that an existing directory tree is compatible.

## Persistence | Inspect the file that was written

The example checks the physical file for registration 0 in the harbor team. Compare these three representations. The season appears before the team on disk, even though the browser visits the team first.

```text
HTTP   /teams/harbor/seasons/2026/registrations/0
Key    registration 0, season "2026", team "harbor"
File   seasons/2026/teams/harbor/registrations/0.json
```

The folder names come from the configured mapping. Changing the array in the constructor can move a reader away from existing data without changing the logical Item at all.

For an upgrade, save a harmless file produced by the older adapter. Open it in a disposable copy with the candidate reader before performing any writes. Compare the returned key, event fields and payload. A test that creates and reads exclusively with the new version cannot establish compatibility with the earlier layout.

## Persistence | Check the rejected write

The registration exercise creates one player registration with shirt 7. It then attempts a second create under the same key with shirt 99. The assertion inspects the error's cause.

{{original-only}}

A rejected promise alone is weak evidence. A read-only directory or an invalid filename might also reject the operation. The error check distinguishes a duplicate in the tested driver. Reading the original shirt back shows the intended data survived.

For another adapter, look up its documented conflict type and repeat the behavioral check. A document database will not necessarily report a filesystem error code. Keep the invariant common and isolate the translation in the adapter integration.

## Persistence | Make two writers overlap

A sequential duplicate test misses the interval between a check for existence and the actual write. Ask an agent to create two independent calls against the same fresh address. Use distinguishable proposed values so you can tell which one won.

```text
Writer 1     A/2, 1300 cents
Writer 2     A/2, 1400 cents
Expected     one success and one duplicate
Read back    exactly the successful value
```

Arrange for both calls to be ready before releasing them. Await both outcomes and check the final value with a fresh reader. Verify B/2 independently so that a collision across parents cannot masquerade as a duplicate.

The supplied file exercise establishes sequential behavior. The two-writer protocol here is an additional integration requirement. If a production store is accessed from separate processes, run that version of the test on an isolated instance as well.

## Persistence | Choose how to retry

Suppose a write succeeds and a hook throws while sending a notification. The caller receives an error. Repeating the whole operation can create another notification or hit the duplicate guard. The original response does not tell the caller which effects happened.

Ask the agent to separate three phases. First validate the input and authorize the operation. Then commit the record. Finally deliver any external effect using a durable way to recognize a repeat.

| Observed state | Next action |
| --- | --- |
| No write attempted | Correct the input or access decision. |
| Write result unknown | Reconcile using the original operation ID. |
| Record present and effect pending | Resume the effect under its own retry policy. |

A key can identify the registration. It cannot by itself distinguish a repeated request from a new registration attempt at the same address. Record the intended operation and make conflicting reuse visible.

## Service | Run the local HTTP exercise

Switch to `examples/node` with the dependencies installed. Build and run the service exercise. It creates a temporary folder, binds an ephemeral port on the loopback interface and issues its own requests.

```sh
npm run build
npm run request
```

Look for this summary among the logs.

```text
GET 200 | shirt 7 to 17 | scope 404 | malformed 400
```

The application uses a fixed practice grant for harbor. It shows how scope affects the reader without introducing an external authentication service. It will refuse a summit lookup even though the fixture describes that team.

A successful response before and after the edit demonstrates a complete path through the live HTTP listener, file adapter and projected response. Read those assertions before asking an agent to generalize the result to a production router or shared cache.

## Service | Check status and body together

The example exercises four classes of request. The service also checks that it sends JSON and the intended cache policy. Verify those details independently of the amount or shirt number.

| Request | Response in the exercise |
| --- | --- |
| Allowed harbor registration 0 | 200 with a roster view |
| Denied summit 0 or absent harbor 99 | 404 with an empty object |
| Registration number 00 | 400 with an empty object |
| POST to the read route | 405 with an Allow header for GET |

Grouping denied and absent results is a disclosure decision for this endpoint. Preserve their different meanings inside the service. In particular, a denied request should stop before the file read while an allowed miss reaches the store.

> Prompt for an agent | Compare the response body and the number of file reads for the two 404 cases. Show me why comparing HTTP status alone would miss a misplaced policy check.

## Service | Put permission before reuse

The roster helper receives a team and number. Its first decision determines whether the caller's synthetic grant covers the team. Only then does it check the in-process map.

{{original-lookup}}

The map holds a projection for a single view under a fixed grant. If a server reuses one map across users, the key may need an authorization scope, projection version and request parameters. Recheck access even when the requested identity already has an entry.

A present but stale permission is different from a stale jersey number. Decide where revocation takes effect before assigning either a lifetime.

## Service | Count reads with a purpose

For an allowed request, the program compares the result with an independently projected fixture. It repeats that request, then tries a denied team, an invalid number and the wrong method.

{{original-contract}}

The count stays at one for different reasons. The repeated permitted request hits the map. The next three requests are refused before a file lookup. A single counter cannot show which path was taken, so the test checks every response as well.

> Change one assumption | Clear the map before the repeated request in a disposable run. Predict which assertion fails first. A response equality check should still pass.

## Service | Invalidate after a write

The exercise edits the shirt through the store, removes the cached projection and asks the server for the registration again. The update targets the existing full key.

{{original-edit}}

Why three reads? The first permitted request populated the map. The missing registration 99 required another file lookup. After the edit, the registration 0 request loads the new value. The denied team, invalid number and repeated hit added none.

A real roster page might hold both a detail entry and a sorted list. Removing the detail alone can leave the list in the wrong order. Ask the agent to name every derived answer that depends on a changed field and give a test for the first one the current invalidation strategy misses.


## Service | Inspect the browser boundary

The response includes `Cache-Control: private, no-store`. The HTTP client should avoid storing the response. The process still has its own map of projected records. The header cannot tell that application code when to evict a value.

You can inspect a running instance after the built-in tests. From the Node example directory, start the compiled server in a terminal.

```sh
node build/request.js --serve
```

Open the loopback URL printed after “Read” in a second local client. The program has already applied the edit, so the visible shirt should be 17. Change the team segment to summit and expect an empty 404 response. Press Enter in the server terminal to close it.

> Review point | A browser application might also copy JSON into component state or storage. Inspect those paths separately. A correct header cannot erase a value that a component kept from an earlier session.

## Service | Close the server cleanly

A successful HTTP test can leave a listener open. A failed assertion can leave temporary files behind. The example gives the folder one owner and releases it even when the exercise fails.

{{original-cleanup}}

The server itself stops inside `exercise`. The program waits for its close event before returning. This ordering matters when the last request still needs a file. Deleting the folder first could turn a successful read into a sporadic error.

The separate consumer test starts the service as a child process, makes requests, ends the child's input and verifies an empty temporary directory. Run it with `npm test`. Ask an agent to inspect the process exit status and the folder contents. A timeout can terminate a test without establishing clean shutdown.

## Asynchronous reads | Share work for one key

Two views may ask for the same record before the first request has finished. An in-flight map gives them a shared operation. The teaching helper in `sharing.ts` creates a private map for one permitted account and one immutable view.

{{node-share}}

The function stores the promise before the loader runs. A second call can observe it immediately. Both success and failure clear the entry. A later call performs a fresh read. This helper stores no completed results.

## Asynchronous reads | Understand the extra promise

An agent might write `void pending.finally(clear)` and return `pending`. Both waiting callers handle their failures, yet the process still reports an unhandled rejection. Why?

The call to `finally` creates a second promise. When the original rejects and cleanup completes normally, that second promise also rejects with the original reason. Discarding its reference leaves nobody responsible for handling that new rejection.

@ First promise / Callers catch > Cleanup / Runs once > New promise / Also rejects

The exercise attaches a fulfillment handler and a rejection handler with `then(clear, clear)`. Both perform the same synchronous map operation and return normally. The original promise still delivers the underlying error to its callers.

This reasoning depends on the cleanup itself succeeding. If cleanup can fail, give that error a separate reporting path. Never add a process-wide handler that silently discards unrelated failures.

## Asynchronous reads | Reproduce a failed shared read

The first load in `sharing.ts` throws a known error. Two requests start in the same turn. The assertions check the number of loader calls and the reason observed by each caller.

{{node-failure}}

From the Node directory, run `npm run build` and then the following command.

```sh
node --unhandled-rejections=strict build/sharing.js
```

The explicit yield gives a forgotten rejection a chance to surface. The retry is a new call made by the test. It proves cleanup freed the slot. There is no hidden automatic retry inside the reader.

## Asynchronous reads | Decide when to use Fjell Cache

The small promise map explains one operation in isolation. A longer-lived application may also need expiration, bounded storage, invalidation and a way to observe cache behavior. Check `@fjell/cache` when those policies need to work together.

The Node example collection includes an `EnhancedMemoryCacheMap` exercise. Read the matching package guide and the example's initialization and cleanup code. If a cache already combines identical in-flight reads, an additional promise map in the caller can complicate cancellation and failure handling.

| Requirement | Evidence to request |
| --- | --- |
| Share overlapping reads | One underlying load and the same failure for both callers |
| Retry after failure | A new load begins after the rejected one settles. |
| Terminate a script | A separate process returns when real work ends. |

Keep the tests for the teaching helper separate from claims about the library. Run corresponding checks on the version the application uses.

## Asynchronous reads | Handle a late response

Invalidating an entry after a write works in the simple exercise. Now allow a read to begin before the write and finish after it. The completed read can put the old value right back into the map.

One solution associates a generation with the cached view. Capture the generation when the read begins. Advance it as part of the application's change handling. Admit the result only if both generation and scope still match at completion.

```text
Read starts     generation 6, shirt 7
Write commits   generation 7, shirt 17
Read finishes   generation 6 is obsolete
```

The old response might already be on its way to a browser. The UI needs a matching rule for ignoring a completion after a screen or account change. Ask the agent to pause a promise explicitly and release it in the undesired order. Tests that depend on a ten-millisecond delay may never exercise the race reliably.

## Asynchronous reads | Separate waiting from ownership

Imagine two panels share one network request. One panel closes before the reply. If its cleanup aborts the underlying fetch, the second panel loses a request it still needs. If the request always runs to completion, it can consume resources after every reader leaves.

Describe what each caller owns. It can stop waiting or discard its own completion. The shared operation needs an owner for cancellation, a bound on its lifetime and a policy for when the last subscriber leaves.

### A deterministic check

Create two subscriptions. Cancel the first, complete the controlled loader and require the second to receive its value. Repeat with both cancelled and inspect the number of underlying cancellations. Follow with a new lookup of the same key.

The promise helper deliberately has no cancellation API. Treat this test as a design requirement when adding one. Do not promise that the existing helper cancels network work.

## Asynchronous reads | Let a short process finish

Node keeps an event loop alive while it has referenced work. A periodic cache housekeeping timer can accidentally keep a command open long after it printed its result. Conversely, a timer that allows natural exit cannot be a worker's only reason to stay alive.

| Process | Resource that owns its lifetime |
| --- | --- |
| Lookup command | The active lookup and output |
| HTTP service | The listening server and outstanding requests |
| Queue worker | A live subscription or explicitly managed polling loop |

A library may let its housekeeping timers run without keeping a process alive. Test that behavior in a child process with the actual options you use. For a service, verify the listener remains available after an idle interval. For the command, require a natural zero exit and use a timeout only to detect a hang.

Release any listeners and subscriptions explicitly on shutdown. A process that happens to exit cannot prove that every resource was closed correctly.


## Connect the client | Encode one segment at a time

The example route accepts two fixed team names. A general client may receive a team ID that includes a slash. If it simply joins raw strings, a single ID becomes two path segments.

```text
Team ID        North/South
Segment        North%2FSouth
Route suffix   /seasons/2026/players/0
```

The companion Node Lab has a `client-api` example that sends one real loopback request and records the observed path. It uses a contained Item API with declared parent kinds and checks that reversed parents never reach HTTP.

A proxy or server might decode an encoded slash before route matching. Test the full route through the stack you deploy. If that infrastructure cannot preserve a segment, choose an unambiguous encoding supported by both ends. Avoid letting each client invent its own escaping rules.

> Task for an agent | Record the address before encoding and after the server reconstructs it. Include a literal percent sign in a second case.

## Connect the client | Define the component's state

A screen that stores only an amount cannot tell a pending request from an absent record. Give it a small set of explicit states. Include the requested account and record in whatever identifies a pending load.

| State | What a user should see |
| --- | --- |
| Loading | A progress indicator for the selected account |
| Ready | An allowed amount, including zero |
| Unavailable | The product's missing or denied message |
| Failed | A recoverable error without private details |

The client may render a cached result only when both the identity and the visibility policy match the active request. Clearing a stale value on logout is useful. It still leaves the possibility of an older request arriving after logout.

Ask a coding agent for a component test with a delayed promise. Change accounts before resolving it. The old amount should never reappear under the new heading. Include a second case where a genuine zero is rendered successfully.

## Connect the client | Inspect a provider

If several React components need the same Fjell access, consider a provider that supplies a client or cache through the tree. Trace the lifetime of the provided object. A new instance on each render discards useful state. An instance shared between unrelated server requests can retain too much.

In server rendering, create any request-specific state within the request's lifetime. On the client, replace or reset state when the approved access context changes. Verify cleanup when the last subscriber disconnects.

### Ask for the smallest rendering test

Render two consumers under the same provider. Confirm they see the intended value. Then render a separate tree for another account and check its first visible output. Make the first request finish last.

The `providers` case in the Node Lab gives you a small initial rendering check. Extend it for your actual component tree before relying on account transitions, hydration or browser subscriptions.

## Connect the client | Keep diagnostics useful

A debugging agent may ask to log the entire incoming request or stored record. In the roster exercise that could reveal a team, a player's registration, a private path or implementation details. Choose a small diagnostic that answers a specific question.

```json
{"operation":"read","outcome":"unavailable"}
```

The child-process test runs the sample with trace logging and examines both output streams. It expects a validation message, checks that the advertised local URL works and searches the remaining messages for selected fixture fields and temporary paths.

This is a regression test for known output. A newly added sensitive field may require a new check. Prefer an allowlist of safe diagnostic fields when designing real logging.

> Prompt for a reviewer | Trace one failed lookup. Report which layers log it, whether any layer includes the raw record and which single message would help diagnose the failure without revealing the caller.

## Review | Run a clean consumer

A workspace build may succeed because a sibling checkout provides missing files. To verify what an external application gets, use an empty directory, the exact package archive and a minimal manifest that declares its intended peers.

Inspect the packed file list first. Check the exports and declaration targets, the guide entry point and all four Markdown files under `agent`. Compare the version in `FJELL_AGENT.json` with the installed manifest. For older releases, use a matching external reference and record the absence.

### A useful pair of checks

Compile a small consumer with strict NodeNext resolution and execute the emitted JavaScript. Compile the relevant imports under Bundler resolution when a browser build is supported. Test the published archive on both Node lines you support.

Ask the agent to return the archive integrity, dependency tree and exact failing import if a check fails. A link to a source file cannot establish that the file shipped.

## Review | Choose a stronger test

You can get high coverage of a route with one mocked success response. It may leave the difficult behavior untouched. Start by matching each claim to the cheapest test that can actually observe it.

| Claim | Suitable evidence |
| --- | --- |
| Parent order matters | A typed key and a reversed path rejected before I/O |
| Create preserves data | Real file read after a second create |
| Policy precedes storage | Call trace for denied and missing inputs |
| HTTP shape stays fixed | A second client comparing the full response |
| The process can exit | Strict child run, exit status and cleanup |

Ask the agent to name the next unsupported claim. An in-memory fake is suitable for deciding how to map a thrown error. A real directory is necessary to observe physical naming. A test that uses this local listener still leaves deployment proxies and real session handling unverified.

## Review | Prepare a handoff

Before accepting the implementation, ask for the version pins, the smallest useful call trace and a list of work intentionally left out. Keep the evidence short enough to inspect beside the diff.

> Handoff prompt | Report the Node and npm versions, Fjell package sources, build commands and exit statuses. Show the first permitted and denied response, the file value after the duplicate and the behavior of two callers on a failed shared read. Separate results you reproduced from requirements that still need a backend.

If the task changed a route, identify existing clients that consume it. If it changed storage, test an old file and describe how the old reader handles data written by the candidate. A source rollback alone cannot undo a new physical representation.

The best next step may be a narrow compatibility test in the application. Avoid changing the router, storage engine and data contract together when the observed problem concerns only one lookup.

## Field exercise | Implement an ordered batch

A page asks for A/0, B/0, A/1 and A/0 again. The current grant allows A. Return one amount or null for each position. Denied entries must never reach the reader. Preserve a real zero-cent amount and let a read error reach the caller.

Here is the example implementation, which receives an already validated list. Inspect the order of the checks before running it.

{{node-batch}}

> Agent task | Write a test that would fail if the grant check moved below the call to `get`. Also supply a second store where A/0 is worth zero. Keep the original fixture intact. Explain why checking only the returned array cannot prove the grant was applied early enough.

## Worked answer | Observe the reader

In `batch.ts`, a wrapper records each lookup and then delegates to the actual fixture reader. A late permission check would add a B call to the trace.

{{node-spy}}

Run `npm run build` and `node build/batch.js` in the Node example directory. The program also checks the B grant, an empty request list, malformed inputs and a zero-cent copy. The original entry should still be worth 1250.

The exact call count describes this simple loop. A later bulk reader may combine authorized duplicates. Keep the absence of B calls under the A grant as a separate invariant whenever you change the strategy.
