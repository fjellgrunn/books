## The assignment | One shirt, two readers

It is five minutes before the team walkout. Harbor’s kit manager has replaced a torn number seven with a spare seventeen. The stadium display needs the new number. The team office still needs the original signing date and a link to the player. Which facts should leave the server?

! kit | Folded shirts lie on a bench in a kit room that opens onto the pitch. | A shirt change affects a single registration. A player can have many registrations across seasons.

We will build a read path for one contained Item. A TypeScript program loads a checked fixture, creates a real file and serves a roster card over HTTP. A test client reads the card twice. The office makes a correction through the storage API, and a second client checks the answer.

The hardest line in this program may look like a minor optimization. When we get to the cache, move the team check below the lookup in your head. Consider what a warm cache could reveal to a reader whose access has changed.

## The assignment | Run the route

Use Git, npm and Node.js 22.14 or newer in the 22 or 24 series. The first install fetches packages from npm and two pinned GitHub archives. Start in an empty working directory.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/books.git
cd books/examples/node
npm ci
npm test
```

This builds the ledger from Five Records and the server in `request.ts`. The server binds to an unused loopback port. A duplicate create is deliberate. You may see error messages naming the operation. Look for the following receipt and a passing client test.

```text
GET 200 | shirt 7 to 17 | scope 404 | malformed 400
```

> Try the service | Run `node build/request.js --serve` and open the printed URL in another window. You enter after the correction. Look for shirt 17, then press Enter in the terminal to shut down.

## TypeScript | Three different jobs

A roster card starts life in `cup-items.json`, a complete set of 27 synthetic Items. Each arrives as unknown data. The domain in `cup.json` supplies the field types, ownership rules, reference targets and named views.

| Package | Job in this request |
| --- | --- |
| @fjell/types | Express a composite key and Item in TypeScript. |
| @fjell/validation | Check the key against a coordinate at runtime. |
| @fjell/lib-fs | Create, fetch and edit a contained record on disk. |
| @fjell/schema | Check the portable snapshot and build a named projection. |

The first three packages are published Fjell 5 dependencies. Schema is a separate source release pinned by commit. The lockfile also records the archive’s integrity. Keep these two tracks visible in a design review.

NodeNext resolution lets the emitted project run as native ES modules. A relative import such as `./fixture.js` in TypeScript already names the JavaScript file Node will load. The compiler checks declarations with strict settings before our first read.

## TypeScript | Say what can vary

{{type}}

The literal arguments fix the order of kinds. An editor can flag code that puts the team directly above the registration. The type still permits many actual teams and numeric values for different registrations. It cannot decide who is allowed to read a particular one.

A registration contains facts about playing for this side this season. The player’s enduring identity is a reference. If the player moves on, the old registration remains useful. It tells us which number the player wore for Harbor.

> Try a type error | In a scratch checkout, swap the two literal kinds in `RegKey` and run `npm run build`. Inspect the first incompatible location. Restore the original order before continuing.

## Routing | Keep zero alive

The URL starts with the team because people browse a team, a season and then a roster. At the storage boundary we start with the leaf. Read the locations from nearest to furthest.

{{route}}

The route accepts one zero or a nonzero decimal of at most six digits. Only then does it convert the capture to a number. A truthiness check on `pk` would discard zero. Converting first would quietly accept aliases such as `00`.

The season stays a string. The domain, rather than a guess about the characters in a URL, determines the type of each identifier.

## Input | Check the entire set

Read `domain(read("cup"))` as a request to validate the model itself. Then `snapshot` checks the records against that model. A correct record by itself says very little about the completeness of this particular export.

@ Team / Harbor > Season / 2026 > Entry / Registration 0

Suppose we copy the registration and lose player p7. The key still fits the coordinate. Shirt 7 is still an integer. The registration even has a well-formed reference. The missing target is visible only when we examine the set.

A closed snapshot makes that check possible. A paged results list usually cannot promise that all its targets are present. Give a page a different contract and a way for its reader to fetch another page.

> An experiment | Work on a copy of the fixture. Remove the player with primary value p7 and run `npm run request`. Expect the snapshot check to stop the program before a server starts.

## Input | Cross the date boundary

{{hydrate}}

The portable profile represents an instant as text. The installed library’s Item declarations expect dates for lifecycle instants. We convert only the two live event values after validation. The program accepts an active registration and rejects a deletion marker at this boundary.

The signing date is a domain field named `start`. We keep its prescribed string representation. A blanket conversion of every date-shaped field could silently change the API.

The rest of `signing` checks the player key and each field before constructing a new object. It copies only fields this adapter needs.

## Persistence | Name the directories

{{fs}}

The 2 in the factory name counts parent levels. The directory names correspond to the three kinds in the coordinate. In this adapter the relative file path follows the location array, then the record itself.

```text
seasons/2026/teams/harbor/registrations/0.json
```

A path is a storage choice. Keep it behind the library. An HTTP client that saves paths would need updating if the same service moved to PostgreSQL.

## Persistence | Win the first write

{{only}}

A duplicate with a different shirt is a stronger test than a byte-for-byte retry. A store that simply replaced the file could appear to handle the identical retry correctly. Here, rereading number seven proves that number 99 never took its place.

This particular wrapper retains the filesystem error as the cause. An unexpected failure still fails the test. Checking for any rejected promise would also accept a broken directory or an unavailable disk.

> After a timeout | Read the expected key in the authorized scope. Compare the stored intent with the original request. Treat a divergent record as a conflict. Never assume that a timeout means the first write failed.

## Output | Construct a small answer

{{view}}

Dates turn into their JSON representation here. We enumerate the fields needed for a complete portable registration. Schema validates that object again, looks up the named roster view and returns a small envelope.

That envelope includes the format, full key, view name and exactly two fields, shirt and position. The player reference and signing date stay in the office. Even the lifecycle events stay there.

> Change the model | Imagine adding an emergency contact field. A roster view that lists its public fields remains small by construction. Review any change to that list as an API change.

## Output | Grant before lookup

{{lookup}}

There is a single practice grant for Harbor, a single public view and a single model in this process. Those restrictions make an identity token a sufficient cache key here. A miss increments the read counter. An unauthorized request never reaches that counter.

For a real service, authenticate the caller on every request. Bind a grant to the requested team and season. Partition cached values by tenant, projection, policy version and any caller-specific visibility, or skip shared caching. Test a warm cache after a grant is revoked.

## HTTP | Decide the status

{{reply}}

The method check runs first. The route then matches the entire path, including an allowlist of two team slugs and exactly one season. It rejects extra query text. That narrow grammar is useful for this exercise.

| Request | Result |
| --- | --- |
| Harbor, zero | 200 and the public card |
| Summit, zero | 404 and an empty object |
| Harbor, 99 | 404 and an empty object |
| Harbor, 00 | 400 and an empty object |
| POST | 405 with GET in the Allow header |

A known team outside the grant and a missing record share the same response shape. Matching statuses alone gives no guarantee about response times. A production service needs its own disclosure policy.

## Verification | Count the reads

{{contract}}

The first comparison covers the entire JSON value, including the scoped key. A test that checked shirt alone would happily accept the wrong number seven.

The second successful request must cost no additional filesystem read. After that, the denied team, malformed number and unsupported method must cost none either. Count work where the store is called. A stopwatch would confuse disk caching, test runner load and the actual application cache.

## Verification | Retire a cached answer

{{edit}}

There are three reads by this point. The first fetched Harbor’s registration, the second established that 99 was absent, and this one returns the new shirt. The duplicate check ran outside the measured read path.

The write completes before invalidation. That works for a single sequential exercise. In a busy service, another reader might have started loading the old version before the write and fill the cache after invalidation.

@ Reader A / Starts read > Office / Saves 17 > Reader A / Returns 7

For that race, attach a generation to the load. Invalidate by advancing the generation. Accept a fill only if its generation is still current. Coordinate the generation across workers if they share a cache.

## Operations | Handle the failed path

A rejected promise has two audiences. The caller may need a machine-readable reason to decide whether to retry. A person operating the service needs to know which operation failed and how often.

The example deliberately triggers a duplicate write. It checks the error cause in process and checks that neither output stream contains the synthetic record or a local path. The HTTP handler sends a generic object if an unexpected exception crosses its boundary.

### Failure after a write

A post-create hook might send a message. Suppose the file is written and the notification fails. Retrying the entire operation could duplicate the message, hit the existing file or both. Keep a durable operation identifier and reconcile the committed record before attempting delivery again. Use a transactional outbox where the authoritative database supports it.

> A useful drill | Make your test Item’s `toJSON` throw during error reporting. The original storage failure must still be available to the caller. Diagnostic code should never need to serialize a record to report an operation.

## Operations | Leave a clean field

{{cleanup}}

The server also owns a resource. Its own `finally` closes the listener and waits for the close event before the enclosing scope removes the test directory. The external client test gives the process a fresh temporary root and verifies it is empty after shutdown.

Now visit the interactive URL again. Change the team, try 00, read the original path, and finish with Enter. Which requests reached the store? Predict the number before adding a counter to your own copy.

### Where to take this

Carry the same HTTP tests to a service with a different adapter. Keep the public JSON and ownership checks fixed. Translate the duplicate outcome at the adapter boundary. A new backing store can report a conflict without ever producing a filesystem error code.
