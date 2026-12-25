import { readFileSync } from "node:fs";
export function read(name: string): unknown {
  const path = new URL(
    `../../../fixtures/${name}.json`,
    import.meta.url,
  );
  return JSON.parse(readFileSync(path, "utf8"));
}
