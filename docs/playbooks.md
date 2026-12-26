# Reference and verification routes

Run `python3 scripts/lookup.py` from the fourth-edition checkout root. Use `python3 scripts/lookup.py identity --include-text` to return chapter text and cited source lines for the identity route. Substitute a topic below to locate other operations and tests.

| Question | Topic | What to check |
| --- | --- | --- |
| Is a shared key useful? | `adoption` | List the places that have to agree on a record. A single database constraint may be enough. |
| Which record did I read? | `identity` | Change account A to B. The same entry number must give a different amount. |
| Can I move the record? | `migration` | Run [tables.py](../examples/python/tables.py). Compare the complete documents, including keys and timestamps. |
| Do all languages agree? | `relay` | Use the [first examples](../README.md). Each reads one file and prints 1250, 900 and missing. |
| Can I repeat a create? | `create` | Run [storage.ts](../examples/node/storage.ts) with `npm run storage`. Require the file-exists error and both original amounts. |
| Can I share a response? | `api` | Check the caller's account first. Verify that the memo stays out of the returned fields. |
| Can I reuse a result? | `cache` | In your application, try a different account after warming the cache. Repeat the authorized read after an edit. |
| Can an old value overwrite a change? | `concurrency` | Run [edit.py](../examples/python/edit.py) and [edits.rs](../examples/rust/src/bin/edits.rs). Check for conflicts on both replace and delete. |
| Can I reproduce a past amount? | `report` | Run [history.py](../examples/python/history.py). Compare the values in both saved versions. |
| What should the screen show? | `frontend` | Show zero cents for a stored zero. Show a separate message for an absent entry. |

Cite the book, edition and page. Say which checks you actually ran. Use the [optional exercises](advanced.md) for cross-language exchange, HTTP caching and two independent SQLite writers. The short examples use synthetic data and do not establish production permissions, cache coherence or database isolation.

## Integration and optional agent exercises

Use Python 3.11 or later. `python3 scripts/lookup.py agents --include-text` returns sections for optional coding-agent exercises. Run `python3 scripts/brief.py` to list the pinned component references. Use `python3 scripts/brief.py rust-core --section api` or select another component and section to check its API.

| Topic | Question | Independent check |
| --- | --- | --- |
| `agents` | What should I give Claude Code or ChatGPT? | Ask for a prediction about entry zero and one failure case before editing. Check both on synthetic data. |
| `discovery` | Where are the agent files for my installed component? | Read the contract, find the public declaration and name a reason to skip the dependency. |
| `batch` | Can an ordered batch preserve zero and avoid unauthorized reads? | Run two grants against the same four requests. Compare the amount vectors and the complete call logs, then inject a failed read. |
| `roster` | How do I distinguish a current registration from a historical appearance? | Correct Harbor to 17. Verify Summit and the recorded match remain at 7. Recheck the player references. |
| `portability` | How do I prove SQL and documents preserve complete keys? | Run examples/roster.py and reconstruct the parent locations. Compare types, order and every reference. |
| `transfer` | Can a failed copy leave a write behind? | Run the Rust transfer binary. Check inside the transaction, roll it back, replay an identical copy and reject divergent content. |
| `service` | How can I compare REST, GraphQL and a React view? | Use the isolated ledger project. Check an old revision through both transports and read back the winning value. |
| `review` | How can another agent independently review this work? | Give the reviewer a narrow diff, input and command. Require one falsifiable counterexample and list checks that did not run. |
| `sharing` | What happens after a shared GET fails? | Use the Node sharing example in strict rejection mode. Require two observed failures, a fresh successful retry and a separate scope. |
| `reproducibility` | Why did a working example fail in the application? | Capture the installed path or revision first. Compare an actual consumer with the checkout before proposing a dependency change. |

In a chat, attach the packet with a small synthetic input and the relevant public interface. Ask which fact is still missing. A plan or proposed command can be helpful before running a test. Record the result separately when you actually run it.
