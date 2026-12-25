import assert from "node:assert/strict";
import { setImmediate } from "node:timers/promises";
import { domain, identity } from "@fjell/schema";
import { read } from "./fixture.js";
import { entry, reader } from "./lookup.js";

type View = number | undefined;
type Load = (owner: string, id: number) => Promise<View>;

// A tiny in-flight reader for one authorized scope and one immutable view.
// It holds no completed responses. It is not a general cache.
function forAccount(grant: string, load: Load) {
  // lesson: node-share
  const live = new Map<string, Promise<View>>();
  return function get(owner: string, id: number) {
    if (owner !== grant) return Promise.resolve(undefined);
    const key = identity(entry(owner, id));
    const existing = live.get(key);
    if (existing) return existing;
    const pending = Promise.resolve().then(
      () => load(owner, id),
    );
    live.set(key, pending);
    const clear = () => {
      if (live.get(key) === pending) live.delete(key);
    };
    void pending.then(clear, clear);
    return pending;
  };
  // end
}

const find = reader(domain(read("accounts")), read("entries"));
const fault = new Error("temporary read failure");
let count = 0;
const get = forAccount("A", async (owner, id) => {
  count++;
  if (count === 1) throw fault;
  const row = find(owner, id);
  if (row === undefined) return undefined;
  assert(typeof row.cents === "number");
  return row.cents;
});

// lesson: node-failure
const both = await Promise.allSettled([
  get("A", 0), get("A", 0),
]);
assert.equal(count, 1);
for (const outcome of both) {
  assert(outcome.status === "rejected");
  assert.equal(outcome.reason, fault);
}
await setImmediate();
assert.equal(await get("A", 0), 1250);
assert.equal(count, 2);
// end
assert.equal(await get("B", 0), undefined);
assert.equal(count, 2);
assert.deepEqual(await Promise.all([get("A", 0), get("A", 1)]), [1250, undefined]);
assert.equal(count, 4);
assert.deepEqual(await Promise.all([get("A", 0), get("A", 0)]), [1250, 1250]);
assert.equal(count, 5);
const fresh = forAccount("B", async () => 900);
assert.deepEqual(await Promise.all([get("A", 0), fresh("B", 0)]), [1250, 900]);
assert.equal(count, 6);
console.log("Both callers failed, one retry succeeded, scopes stayed separate");
