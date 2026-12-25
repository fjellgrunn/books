# Choose one check

Run `python3 scripts/lookup.py` in the checkout root. Pick one topic, for example `python3 scripts/lookup.py identity --include-text`. This reads local files and returns the matching pages and source lines.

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
