## Start | Read an entry

Read entry 0 in two accounts. A returns `1250` cents and B returns `900`. Asking for entry 1 in A returns `missing`.

Use Git and Node.js 22.14+ or 24. If you already ran the Quick Start, stay in `books/examples/node` and run just the last command.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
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
