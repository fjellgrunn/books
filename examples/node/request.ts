import assert from "node:assert/strict";
import { once } from "node:events";
import { mkdtemp, rm, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { createInterface } from "node:readline";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createContainedFilesystemLibrary2 } from "@fjell/lib-fs";
import {
  domain,
  identity,
  project,
  snapshot,
  type Snapshot,
  type Projection,
} from "@fjell/schema";
import type {
  ComKey,
  Coordinate,
  Item,
} from "@fjell/types";
import { validateComKey } from "@fjell/validation";
import { read } from "./fixture.js";

const model = domain(read("cup"));
const rows = snapshot(model, read("cup-items"));

// book: type
type RegKey = ComKey<"registration", "season", "team">;
type Registration = Item<
  "registration",
  "season",
  "team"
> & {
  key: RegKey;
  shirt: number;
  position: string;
  start: string;
  end: string | null;
};
// end
const coordinate: Coordinate<
  "registration",
  "season",
  "team"
> = {
  kta: ["registration", "season", "team"],
  scopes: [],
  toString: () => "cup/season/registration",
};

// book: route
function registration(
  team: string,
  id: number,
): RegKey {
  const key: RegKey = {
    kt: "registration",
    pk: id,
    loc: [
      { kt: "season", lk: "2026" },
      { kt: "team", lk: team },
    ],
  };
  validateComKey(key, coordinate, "cup");
  return key;
}
// end

// book: hydrate
function signing(
  key: RegKey,
  row: Snapshot,
): Registration {
  assert.equal(identity(key), identity(row.key));
  const { created, updated, deleted } = row.events;
  assert.equal(deleted.at, null);
  const events = {
    created: { at: new Date(created.at) },
    updated: { at: new Date(updated.at) },
    deleted: { at: null },
  };
  // end
  const player = row.refs?.player?.key;
  assert(
    player?.kt === "player" &&
      typeof player.pk === "string",
  );
  assert(typeof row.shirt === "number");
  assert(typeof row.position === "string");
  assert(typeof row.start === "string");
  assert(
    typeof row.end === "string" || row.end === null,
  );
  return {
    key,
    events,
    shirt: row.shirt,
    position: row.position,
    start: row.start,
    end: row.end,
    refs: {
      player: { key: { kt: "player", pk: player.pk } },
    },
  };
}

// book: view
function card(row: Registration) {
  const { key, events, shirt, position } = row;
  const { start, end, refs } = row;
  const wire = JSON.parse(
    JSON.stringify({
      key, events, shirt, position, start, end, refs,
    }),
  );
  return project(model, wire, "roster");
}
// end

async function exercise(folder: string) {
  // book: fs
  const library = createContainedFilesystemLibrary2<
    Registration,
    "registration",
    "season",
    "team"
  >(
    "registration",
    ["season", "team"],
    ["registrations", "seasons", "teams"],
    {
      globalDirectory: folder,
      autoCreateDirectories: true,
    },
  );
  const store = library.operations;
  // end
  const key = registration("harbor", 0);
  const raw = rows.find(
    (r) => identity(r.key) === identity(key),
  );
  assert(raw);
  const row = signing(key, raw);
  // book: only
  await store.create(row, { key });
  await assert.rejects(
    store.create({ ...row, shirt: 99 }, { key }),
    (e: unknown) =>
      e instanceof Error &&
      e.cause instanceof Error &&
      "code" in e.cause &&
      e.cause.code === "EEXIST",
  );
  assert.equal((await store.get(key))?.shirt, 7);
  // end

  const stored = "seasons/2026/teams/harbor/registrations/0.json";
  assert((await stat(join(folder, stored))).isFile());
  const allowedTeam = "harbor"; // fixed, synthetic practice grant
  let reads = 0;
  const cache = new Map<string, Projection>();
  // book: lookup
  async function roster(team: string, id: number) {
    if (team !== allowedTeam) return null;
    const key = registration(team, id);
    const token = identity(key);
    const hit = cache.get(token);
    if (hit) return hit;
    reads++;
    const item = await store.get(key);
    if (!item) return null;
    const view = card(item);
    assert.equal(identity(view.key), token);
    cache.set(token, view);
    return view;
  }
  // end

  const route =
    /^\/teams\/(harbor|summit)\/seasons\/2026\/registrations\/(0|[1-9][0-9]{0,5})$/;
  const server = createServer(async (req, res) => {
    const send = (status: number, data: unknown) => {
      res.writeHead(status, {
        "Content-Type": "application/json",
        "Cache-Control": "private, no-store",
      });
      res.end(JSON.stringify(data));
    };
    try {
      if (req.method !== "GET") {
        res.setHeader("Allow", "GET");
        return send(405, {});
      }
      // book: reply
      const parts = route.exec(req.url ?? "");
      if (!parts) return send(400, {});
      const [, team, id] = parts;
      assert(team && id !== undefined);
      const view = await roster(team, Number(id));
      if (!view) return send(404, {});
      send(200, view);
      // end
    } catch {
      send(500, {});
    }
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  try {
    const address = server.address();
    assert(address && typeof address !== "string");
    const base = "http://127.0.0.1:" + address.port;
    async function request(
      team: string,
      pk: string,
      expected: number,
      method = "GET",
    ) {
      const path = `/teams/${team}/seasons/2026/registrations/${pk}`;
      const result = await fetch(base + path, {
        method,
      });
      assert.equal(result.status, expected);
      assert.equal(
        result.headers.get("cache-control"),
        "private, no-store",
      );
      assert.equal(
        result.headers.get("content-type"),
        "application/json",
      );
      if (expected === 405)
        assert.equal(result.headers.get("allow"), "GET");
      const payload: unknown = await result.json();
      if (expected >= 400) assert.deepEqual(payload, {});
      return payload;
    }
    // book: contract
    const answer = await request("harbor", "0", 200);
    assert.deepEqual(
      answer,
      project(model, raw, "roster"),
    );
    assert.deepEqual(
      await request("harbor", "0", 200),
      answer,
    );
    assert.equal(reads, 1);
    await request("summit", "0", 404);
    await request("harbor", "00", 400);
    await request("harbor", "0", 405, "POST");
    assert.equal(reads, 1);
    // end
    await request("harbor", "99", 404);
    // book: edit
    await store.update(key, { shirt: 17 });
    cache.delete(identity(key));
    const next = await request("harbor", "0", 200);
    assert.deepEqual(
      next,
      project(model, { ...raw, shirt: 17 }, "roster"),
    );
    assert.equal(reads, 3);
    // end
    console.log(
      "GET 200 | shirt 7 to 17 | scope 404 | malformed 400",
    );
    if (process.argv.includes("--serve")) {
      const path = "/teams/harbor/seasons/2026/registrations/0";
      const input = createInterface({ input: process.stdin });
      try {
        console.log("Read " + base + path);
        console.log("Press Enter to close.");
        await input[Symbol.asyncIterator]().next();
      } finally {
        input.close();
      }
    }
  } finally {
    server.close();
    await once(server, "close");
  }
}
// book: cleanup
const folder = await mkdtemp(
  join(tmpdir(), "fjell-book-"),
);
try {
  await exercise(folder);
} finally {
  await rm(folder, { recursive: true });
}
// end
