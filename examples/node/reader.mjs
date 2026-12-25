import { build } from "esbuild";
import { readFile, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";

const asset = new URL(
  "../../assets/reader/lookup.js",
  import.meta.url,
);
const result = await build({
  entryPoints: ["browser.mjs"],
  target: ["es2021"],
  platform: "browser",
  bundle: true,
  write: false,
  minify: true,
  metafile: true,
  banner: {
    js: "/* Generated from examples/node/browser.mjs and lookup.ts. Includes @fjell/schema, Apache-2.0. See schema-license.txt. */",
  },
});
const files = Object.keys(result.metafile.inputs);
assert(files.includes("lookup.ts"));
assert(
  files.includes(
    "node_modules/@fjell/schema/dist/profile.js",
  ),
);
const data = result.outputFiles[0].text;
assert(!data.includes("https://"));
const license = new URL(
  "../../assets/reader/schema-license.txt",
  import.meta.url,
);
const notice = await readFile(
  "./node_modules/@fjell/schema/LICENSE",
  "utf8",
);
if (process.argv.includes("--check")) {
  assert.equal(await readFile(asset, "utf8"), data);
  assert.equal(await readFile(license, "utf8"), notice);
} else {
  await writeFile(asset, data);
  await writeFile(license, notice);
}
console.log(
  "Verified the local browser lookup with the pinned Fjell Schema.",
);
