import assert from "node:assert/strict";
import { mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createContainedFilesystemLibrary } from "@fjell/lib-fs";
import type { ComKey, Item } from "@fjell/types";
import { entry } from "./lookup.js";

// lesson: node-type
type EntryKey = ComKey<"entry", "account">;
type Entry = Item<"entry", "account"> & {
  key: EntryKey;
  cents: number;
  memo: string;
};
// end

function record(key: EntryKey, cents: number): Entry {
  const date = new Date("2026-01-01T00:00:00.000Z");
  return {
    key,
    events: {
      created: { at: date },
      updated: { at: date },
      deleted: { at: null },
    },
    cents,
    memo: "internal",
  };
}

const dir = await mkdtemp(join(tmpdir(), "entries-"));
try {
  // lesson: node-files
  const library = createContainedFilesystemLibrary<
    Entry,
    "entry",
    "account"
  >(["entry", "account"], ["entries", "accounts"], dir);
  const store = library.operations;
  // end

  // lesson: node-create
  const a: EntryKey = entry("A", 0);
  const b: EntryKey = entry("B", 0);
  await store.create(record(a, 1250), { key: a });
  await store.create(record(b, 900), { key: b });
  assert.equal((await store.get(a))?.cents, 1250);
  assert.equal((await store.get(b))?.cents, 900);
  // end

  // lesson: node-duplicate
  await assert.rejects(
    store.create(record(a, 1), { key: a }),
    (err: unknown) =>
      err instanceof Error &&
      err.cause instanceof Error &&
      "code" in err.cause &&
      err.cause.code === "EEXIST",
  );
  assert.equal((await store.get(a))?.cents, 1250);
  // end
  assert.equal((await store.get(b))?.cents, 900);
  console.log("duplicate rejected, A = 1250, B = 900");
} finally {
  await rm(dir, { recursive: true, force: true });
}
