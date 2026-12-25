import { spawn } from "node:child_process";
import assert from "node:assert/strict";
import test from "node:test";
import { once } from "node:events";
import { mkdtemp, readdir, rm } from "node:fs/promises";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { createInterface } from "node:readline";

test("a second client can read just the team sheet before clean shutdown", async (t) => {
  const dir = await mkdtemp(join(tmpdir(), "fjell-request-test-"));
  const service = spawn(process.execPath, ["build/request.js", "--serve"], {
    env: { ...process.env, LOG_LEVEL: "TRACE", TMPDIR: dir, TEMP: dir, TMP: dir },
    timeout: 15000,
  });
  const closing = once(service, "close");
  t.after(async () => {
    if (service.exitCode === null) service.kill();
    await closing;
    await rm(dir, { recursive: true, force: true });
  });
  const lines = createInterface({ input: service.stdout });
  let diagnostics = "";
  let stdout = "";
  service.stdout.on("data", (chunk) => (stdout += chunk));
  service.stderr.on("data", (chunk) => (diagnostics += chunk));
  let url;
  for await (const line of lines) {
    if (line.startsWith("Read ")) {
      url = line.slice(5);
      break;
    }
  }
  assert.ok(url);
  const endpoint = new URL(url);
  assert.equal(endpoint.hostname, "127.0.0.1");
  assert.equal(endpoint.protocol, "http:");
  assert.equal(endpoint.pathname, "/teams/harbor/seasons/2026/registrations/0");
  const get = await fetch(endpoint);
  assert.equal(get.status, 200);
  assert.deepEqual(await get.json(), {
    format: "fjell.view/1",
    key: {
      kt: "registration",
      pk: 0,
      loc: [
        { kt: "season", lk: "2026" },
        { kt: "team", lk: "harbor" },
      ],
    },
    view: "roster",
    fields: { position: "Forward", shirt: 17 },
  });
  const denied = await fetch(url.replace("harbor", "summit"));
  assert.equal(denied.status, 404);
  assert.deepEqual(await denied.json(), {});
  service.stdin.end("\n");
  assert.deepEqual(await closing, [0, null]);
  assert.deepEqual(await readdir(dir), []);
  assert.match(diagnostics + stdout, /Key validation passed/);
  assert.doesNotMatch(
    diagnostics + stdout.replace("Read " + url, ""),
    /harbor|summit|Forward|position|locations|events|registrations|fjell-book-|at file:/i,
  );
});
