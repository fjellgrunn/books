import assert from "node:assert/strict";
import { domain, identity } from "@fjell/schema";
import { read } from "./fixture.js";
import { entry, reader, publicFields } from "./lookup.js";

// lesson: node-read
const model = domain(read("accounts"));
const find = reader(model, read("entries"));
console.log(find("A", 0)?.cents);
console.log(find("B", 0)?.cents);
console.log(find("A", 1)?.cents ?? "missing");
// end

// lesson: node-test
const a = find("A", 0);
const b = find("B", 0);
assert(a && b);
assert.equal(a.cents, 1250);
assert.equal(b.cents, 900);
assert.equal(find("A", 1), undefined);
// end

// lesson: node-scope
function amount(
  grant: string,
  account: string,
  id: number,
) {
  if (account !== grant) return undefined;
  const row = find(account, id);
  if (!row) return undefined;
  return publicFields(model, row);
}
// end

// lesson: node-grant
assert.deepEqual(amount("A", "A", 0), { cents: 1250 });
assert.equal(amount("A", "B", 0), undefined);
assert.equal(amount("A", "A", 1), undefined);
// end

// lesson: node-compare
const left = identity(entry("A", 0));
const right = identity(entry("B", 0));
assert.notEqual(left, right);
// end
assert.equal(identity(a.key), left);
assert.equal(identity(b.key), right);
