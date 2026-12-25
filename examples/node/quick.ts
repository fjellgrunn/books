import assert from "node:assert/strict";
import {
  domain,
  project,
  identity,
  parent,
} from "@fjell/schema";
import { StoreCodec } from "@fjell/store-codec";
import { read } from "./fixture.js";

const model = domain(read("ledger"));
// book: quick.ts
const codec = new StoreCodec(model, "travel");
const rows = codec.snapshot(read("ledger-items"));
const key = {
  kt: "entry",
  pk: 0,
  loc: [
    { kt: "statement", lk: "2026-11" },
    { kt: "account", lk: "acct-7" },
  ],
};
const first = rows.find(
  (row) => identity(row.key) === identity(key),
);
assert(first);
const packet = codec.pack(first);
const entry = codec.unpack(packet.body, key);
// end
assert.deepEqual(entry, first);
const view = project(model, entry, "summary");
const owner = identity(parent(key));
let totalMinor = 0;
for (const row of rows) {
  if (
    row.key.kt !== "entry" ||
    identity(parent(row.key)) !== owner
  )
    continue;
  assert.equal(row.currency, "USD");
  assert(typeof row.amountMinor === "number");
  totalMinor += row.amountMinor;
  assert(Number.isSafeInteger(totalMinor));
}
assert.throws(() =>
  codec.unpack(packet.body, { ...key, pk: 1 }),
);
assert.throws(() => codec.snapshot(rows.slice(0, 4)));
const result = {
  entry: key.pk,
  rows: rows.length,
  ...view.fields,
  totalMinor,
};
assert.deepEqual(result, {
  entry: 0,
  rows: 5,
  currency: "USD",
  amountMinor: -1250,
  totalMinor: -3550,
});
const mode = process.argv[2];
if (mode === "--emit") {
  console.log(packet.body);
} else {
  if (mode === "--receive") {
    const { readFileSync } = await import("node:fs");
    const body = readFileSync(0, "utf8").trimEnd();
    assert.deepEqual(codec.unpack(body, key), first);
    assert.throws(() => codec.unpack(body, { ...key, pk: 1 }));
    const other = {
      ...key,
      loc: key.loc.map((parent) =>
        parent.kt === "account"
          ? { ...parent, lk: "acct-8" }
          : parent,
      ),
    };
    assert.throws(() => codec.unpack(body, other));
  }
  console.log(JSON.stringify(result));
}
