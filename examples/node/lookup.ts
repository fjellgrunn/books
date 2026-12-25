import {
  type Domain,
  type Snapshot,
  identity,
  key,
  project,
  snapshot,
} from "@fjell/schema";

import type { ComKey } from "@fjell/types";
// lesson: node-key
export function entry(
  account: string,
  id: number,
): ComKey<"entry", "account"> {
  return {
    kt: "entry",
    pk: id,
    loc: [{ kt: "account", lk: account }],
  };
}
// end

export function reader(model: Domain, raw: unknown) {
  // lesson: node-index
  const rows = snapshot(model, raw);
  const index = new Map<string, Snapshot>();
  for (const row of rows) {
    index.set(identity(row.key), row);
  }
  // end

  // lesson: node-find
  return function find(account: string, id: number) {
    const wanted = key(model, entry(account, id));
    return index.get(identity(wanted));
  };
  // end
}

// lesson: node-view
export function publicFields(model: Domain, row: Snapshot) {
  return project(model, row, "amount").fields;
}
// end
