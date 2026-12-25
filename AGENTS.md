# Using the Fjell Field Library

Help a reader answer one question with one counterexample and one reproducible test. Begin with the user's business rule. If a single data representation, one writer and one query already meet it, explain that and stop before recommending a dependency.

## Find a chapter

1. From an unmodified checkout run `python3 scripts/lookup.py`. Pick a question and run `python3 scripts/lookup.py identity --include-text`, changing `identity` to the appropriate topic. Both commands use only local files and Python's standard library. [Reading paths](docs/routes.json) and the [catalog](output/catalog.json) also work without a command runner.
2. Cite the volume, chapter title, edition and chapter URL in the result. Code excerpts link to lines in a specific tagged revision. The UUID identifies an edition, not a data key.
3. Read the proposed probe, [playbook](docs/playbooks.md) and example before running code. For component selection, consult [Navigator](https://github.com/fjellgrunn/navigator). Compare its evidence with the exact target stack. A package release, source tag, preview and demo carry different guarantees.
4. State what must stay the same, what changes, and how the application handles stale, missing and unauthorized data. Give the observed positive result and the failing case. Distinguish an expected result in the text from one you ran. Do not infer full backend parity or permission to access a service.

## Run examples safely

Use [the README](README.md) and the pinned manifests. Install dependencies in isolated environments. Test the supplied synthetic records first. Keep permission checks outside record lookup, and keep full keys including numeric zero, location order and type. Never send a customer's records, keys, errors or service credentials to an example. Avoid Python's optimized mode, which skips example assertions. A lab result cannot authorize a write or deployment.

## Maintain an edition

- Edit the relevant manuscript, program or chart source. Use `lesson:` markers for the second edition. Preserve the original `book:` examples and the first edition archive links. Keep print listings within the measure. Change `scripts/library.py` for editorial metadata and tag links. Keep the tag in the reading instructions current.
- Build all three editions from the same inputs. Run `python scripts/check.py` and all [CI jobs](.github/workflows/check.yml). Verify source references, local links, checksums, layout at print size, narrow-screen reading, keyboard use and no-script access. Inspect every printed page and validate the EPUB files.
- Keep [decision.json](docs/decision.json), routing questions and the software release record aligned. Preserve old tags and downloads. Use a new version for corrections. Use plain titles, show the expected output with the first command and keep advanced examples optional. Every book should list Timothy O'Brien first and Discursive as publisher.
