// Runs the book's TypeScript lookup locally. The four inputs are synthetic.
import { domain } from "@fjell/schema";
import { reader, entry } from "./lookup.ts";
import model from "../../fixtures/accounts.json";
import records from "../../fixtures/entries.json";

const find = reader(domain(model), records);
const demo = document.querySelector("[data-lookup]");
if (demo) {
  const owner = demo.querySelector("#owner");
  const id = demo.querySelector("#local-id");
  const key = demo.querySelector(".entry-key");
  const result = demo.querySelector("output");
  function lookup() {
    const account = owner.value;
    const number = Number(id.value);
    const value = find(account, number);
    key.textContent = JSON.stringify(
      entry(account, number),
      null,
      2,
    );
    result.textContent = value
      ? value.cents + " cents"
      : "missing";
  }
  lookup();
  demo.addEventListener("change", lookup);
  window.addEventListener("pageshow", lookup);
  demo.hidden = false;
}
