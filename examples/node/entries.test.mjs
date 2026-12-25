import assert from "node:assert/strict";
import { test } from "node:test";
import { domain, Invalid } from "@fjell/schema";
import { read } from "./build/fixture.js";
import { reader, publicFields } from "./build/lookup.js";

const model = domain(read("accounts"));
const rows = read("entries");
const find = reader(model, rows);
test("the same local number can identify two entries", () => {
  assert.equal(find("B", 0).cents, 900);
  assert.equal(find("A", 0).cents, 1250);
  assert.equal(find("A", 1), undefined);
  assert.equal(find("C", 0), undefined);
});
test("a string never falls back to number zero", () => {
  for (const id of ["0", null, false, NaN, 0.5]) {
    assert.throws(
      () => find("A", id),
      (error) =>
        error instanceof Invalid && error.code === "KEY",
    );
  }
});
test("a duplicate entry and absent owner fail before indexing", () => {
  assert.throws(
    () => reader(model, [...rows, rows.at(-1)]),
    { code: "DUPLICATE" },
  );
  assert.throws(() => reader(model, rows.slice(1)), {
    code: "MISSING",
  });
});
test("an amount of zero survives the response filter", () => {
  const copy = structuredClone(rows);
  copy[2].cents = 0;
  const row = reader(model, copy)("A", 0);
  assert.deepEqual(publicFields(model, row), { cents: 0 });
  assert.equal(find("A", 0).cents, 1250);
});
