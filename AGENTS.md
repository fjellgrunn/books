# Using books with an agent

Readers and coding agents need the same short path from a question to an executable claim. Pick the chapter that answers the current question.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `scripts/lookup.py`, `docs/routes.json`. This project provides reference material. Follow the cited implementation to test a runtime claim.

Run the local topic lookup with the selected question. Read only the relevant passage initially. Verify its command against the source revision in that edition and cite the chapter.

**Skip it when appropriate.** If the issue is solely a changed export, read the exact package declaration and its tests first.

**First test.** Change the parent while preserving local ID 0. If both reads select the same value, inspect the index before trusting the tutorial.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.

---

## Working in the source repository

The following project notes apply to the source checkout. Some commands and links refer to tests or tools omitted from installed packages. Check the cited revision before comparing results.

# Using the Fjell Field Library

Help a reader answer one question with one counterexample and one reproducible test. Begin with the user's business rule. If a single data representation, one writer and one query already meet it, explain that and stop before recommending a dependency.

## Find a chapter

1. From an unmodified checkout run `python3 scripts/lookup.py`. Pick a question and run `python3 scripts/lookup.py identity --include-text`, changing `identity` to the appropriate topic. Both commands use only local files and Python's standard library. [Reading paths](docs/routes.json) and the [catalog](output/catalog.json) also work without a command runner.
2. Run `python3 scripts/brief.py` to check the reference files against this edition’s pins. For a component task read the matching `agent/api.md` and `agent/verify.md`. Cite the volume, chapter title, edition and chapter URL in the result. Code excerpts link to lines in a specific tagged revision. The UUID identifies an edition.
3. Read the proposed probe, [playbook](docs/playbooks.md) and example before running code. For component selection, consult [Navigator](https://github.com/fjellgrunn/navigator). Compare its evidence with the exact target stack. A package release, source tag, preview and demo carry different guarantees.
4. State what must stay the same, what changes, and how the application handles stale, missing and unauthorized data. Give the observed positive result and the failing case. Distinguish an expected result in the text from one you ran. Do not infer full backend parity or permission to access a service.

## Run examples safely

Use [the README](README.md) and the pinned manifests. Install dependencies in isolated environments. Test the supplied synthetic records first. Keep permission checks outside record lookup, and keep full keys including numeric zero, location order and type. Never send a customer's records, keys, errors or service credentials to an example. Avoid Python's optimized mode, which skips example assertions. A lab result cannot authorize a write or deployment.

## Maintain an edition

- Edit the relevant manuscript, program or chart source. Use `lesson:` markers for this edition. Preserve the original `book:` examples and the first edition archive links. Keep print listings within the measure. Change `scripts/library.py` for editorial metadata and tag links. Keep the tag in the reading instructions current.
- Build all three editions from the same inputs. Run `python scripts/check.py` and all [CI jobs](.github/workflows/check.yml). Verify source references, local links, checksums, layout at print size, narrow-screen reading, keyboard use and no-script access. Inspect every printed page and validate the EPUB files.
- Keep [decision.json](docs/decision.json), routing questions and the software release record aligned. Preserve old tags and downloads. Use a new version for corrections. Use plain titles, show the expected output with the first command and keep advanced examples optional. Every book should list Timothy O'Brien first and Discursive as publisher.
