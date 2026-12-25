import assert from "node:assert/strict";
import { domain } from "@fjell/schema";
import { read } from "./fixture.js";
import { publicFields, reader } from "./lookup.js";

const model = domain(read("accounts"));
const rows = read("entries");
const find = reader(model, rows);
type Finder = typeof find;
type Query = readonly [string, number];

function queries(value: unknown): Query[] {
  if (!Array.isArray(value)) throw new TypeError("list");
  return value.map((q: unknown): Query => {
    if (
      !Array.isArray(q) || q.length !== 2 ||
      typeof q[0] !== "string" || !q[0] ||
      !Number.isSafeInteger(q[1]) || q[1] < 0
    ) throw new TypeError("query");
    return [q[0], q[1]];
  });
}

// lesson: node-batch
function batch(
  grant: string,
  requested: Query[],
  get: Finder,
) {
  return requested.map(([account, id]) => {
    if (account !== grant) return null;
    const row = get(account, id);
    if (!row) return null;
    return publicFields(model, row).cents;
  });
}
// end

const input = queries(read("batch"));
// lesson: node-spy
const calls: Query[] = [];
const observed: Finder = (account, id) => {
  calls.push([account, id]);
  return find(account, id);
};
const a = batch("A", input, observed);
assert.deepEqual(a, [1250, null, null, 1250]);
assert.deepEqual(calls, [
  ["A", 0], ["A", 1], ["A", 0],
]);
// end
calls.length = 0;
const b = batch("B", input, observed);
assert.deepEqual(b, [null, 900, null, null]);
assert.deepEqual(calls, [["B", 0]]);
const modified = structuredClone(rows);
assert(Array.isArray(modified));
const first = find("A", 0);
assert(first);
const slot = modified.find(r => r.key.kt === "entry" && r.key.pk === 0 && r.key.loc[0].lk === "A");
assert(slot);
slot.cents = 0;
const zero = batch("A", input, reader(model, modified));
assert.deepEqual(zero, [0, null, null, 0]);
assert.equal(first.cents, 1250);
assert.deepEqual(batch("A", [], find), []);
for (const bad of [false, "0", null, -1, 1.5]) {
  assert.throws(() => queries([["A", bad]]), TypeError);
}
console.log(JSON.stringify({ A: a, B: b, zero }));
