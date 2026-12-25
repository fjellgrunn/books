## Introduction | Your first verifiable change

You want a coding agent to add a lookup to an application. You can probably get plausible code in one request. The harder part is telling whether it returned somebody else's record. This book gives you a way to find out in a few minutes.

Begin with one small example. Run it in your preferred language or try the browser reader. Then give Claude Code or ChatGPT a change small enough to check by hand. You will learn to locate a Fjell guide, choose which part to share and turn its proposed test into an observation.

> Opening prompt | Read the example I supply. Predict the output for both accounts and for the missing entry. Name the input you would change to test your prediction. Wait for my baseline before editing anything.

You can do the entire exercise without a paid model. Write a prediction on paper, run the check and compare. If you already use a coding tool, keep its first prediction beside the result. That difference is often the most useful part of the review.

## First read | Get one amount

Read entry 0 in account A. The result is `1250` cents. Switch to B and the result is `900`. Only the account changed.

| Account | Entry | Result |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |
| A | 1 | missing |

The table shows all three results the example prints.

### The key for A and 0

```json
{
  "kt": "entry",
  "pk": 0,
  "loc": [{"kt": "account", "lk": "A"}]
}
```

The key holds the type, the local ID and the parent account. Zero is a valid ID. An absent entry is a separate result.

> Pick one language | Each of the next three pages runs the same lookup. Use just the one for your stack. Git and an internet connection are needed for the first install.

## TypeScript | Run with Node.js

Use Node.js 22.14+ or 24. Start in a folder with no existing `books` checkout. These commands install the locked packages, compile TypeScript and run the example.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
cd books/examples/node
npm ci
npm run first --silent
```

### What runs

{{node-read}}

### Expected output

```output
1250
900
missing
```

`find` is defined in `lookup.ts`. It uses Fjell Schema to check the key. The `??` operator preserves an amount of zero.

## Python | Run with Python

Use Python 3.11 through 3.14. The commands below work on macOS and Linux. In Windows PowerShell use `py -3 -m venv .venv` and then `.\.venv\Scripts\Activate.ps1` for the two environment steps.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r first.txt
python first.py
```

### What runs

{{py-read}}

### Expected output

```output
1250
900
missing
```

`MemoryStore` keeps the sample in memory. The `amount` function in `first.py` returns `missing` only when `get` returns `None`.

## Rust | Run with Cargo

Use Rust 1.89 or later, Cargo and a C compiler. The example package also includes the SQLite adapter. The first build compiles its native dependency.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
cd books/examples/rust
cargo run --quiet --locked --bin first
```

### What runs

{{rs-read}}

### Expected output

```output
1250
900
missing
```

! ledger | An open ledger and pencil | In src/bin/first.rs, change the first call from account A to B. Run the Cargo command again. Both of the first two lines should now read 900.

## First read | What just happened?

The example did three reads. It held the entry number fixed and changed the account, then tried a number that had no record. Each read tests a different mistake.

| If you saw | Check first |
| --- | --- |
| 900 twice | The index may keep just the last row for entry 0. |
| 1250 twice | The reader may always select the first account. |
| Three missing values | A check may be treating zero as empty. |
| A value for A/1 | Look for a fallback to the first row. |

Those are hypotheses. Inspect the selected key in the example before you edit it. Several different bugs could produce the same three lines.

> Brief for a local agent | Trace just the second read. Point to the function that constructs the key, the operation that looks it up and the statement that prints 900. State the language and file paths. Leave the working tree unchanged.

## First read | Find the starting folder

The next commands assume you are back at the root of the `books` checkout. If you just ran an example in its language folder, move up two levels. Keep the Python virtual environment active if you used it.

```sh
cd ../..
git status --short
git describe --tags --exact-match
```

A clean checkout prints no tracked changes and identifies the edition as `v0.3.0`. If you are already in the root, skip the first line. A source archive has no Git metadata. Keep the archive's version label and checksums with the exercise.

### Give the agent a map

The `fixtures` directory holds the inputs. Each language has its own directory under `examples`. The `scripts` directory contains tools for finding a lesson or an agent guide. A task that changes only the TypeScript lookup should leave the Rust and Python examples untouched unless you explicitly ask for a comparison.

## First read | Save the baseline

A baseline is a record of what happened before your edit. Keep the command, version, output and exit status. A traceback or an installation failure belongs in that record too. Ask your agent to separate environment setup from application behavior.

```text
Edition       v0.3.0
Directory     examples/python
Command       python first.py
Expected      1250, 900, missing
Observed      [fill from this run]
Exit status   [fill from this run]
```

Replace the directory and command if you chose a different stack. An empty “observed” line is honest when all you have is the text of the book. It means the first piece of work is still to run or obtain the program.

> Review question | Could a second person reproduce your observation from these six lines? Add the interpreter or compiler version and any required setup command if the answer is uncertain.

## First read | Change a single input

In your own copy, change only the first printed request from A/0 to B/0. Keep the other two calls unchanged. The predicted output becomes 900, 900, missing. Make the prediction before invoking the agent.

| Language | File in the language directory |
| --- | --- |
| TypeScript | `first.ts` |
| Python | `first.py` |
| Rust | `src/bin/first.rs` |

Return to the appropriate language directory and rerun the last example command. The Node command recompiles the TypeScript. The Rust command rebuilds the binary. Editing a generated file would leave the source unchanged and the next build could erase your experiment.

Undo just the line you changed and run the original again. You now have evidence that the output responds to the requested parent. It is still possible that a broken implementation returns the wrong answer for some other parent or number.

## First read | Decide who will run the code

Coding tools have different access to your project. The model's name tells you little about what the current session can read, execute or change. Establish that before you ask it for evidence.

| Available context | Appropriate request |
| --- | --- |
| Chat with pasted files | Predict the result, identify assumptions and suggest a test. |
| Read-only checkout | Trace a call and cite the exact source lines. |
| Disposable working copy | Write and run a focused regression test. |
| No permitted network | Inspect existing files and explain which verification requires a download. |

For this book, local synthetic fixtures are sufficient. A coding tool that asks for your cloud account to read these four sample records has probably chosen the wrong path.

> First prompt | List the files and commands you actually have access to in this session. For each verification step, tell me whether you can run it or will need a transcript.

## A useful brief | Ask one answerable question

A broad request to “add Fjell” makes the assistant choose your data model, storage system and definition of success. Try a narrower question. Can the current application distinguish entries that share a number?

```text
Given    entry 0 under accounts A and B
When     I ask for B, then A
Expect   900 followed by 1250
Keep     number 0 as an integer
Exclude  real accounts and external writes
```

These lines define a behavioral test in any of the three languages. The order is different from the opening example. A program that simply prints the book's original answer will now fail.

### What to hold back

Avoid specifying the internal data structure until you see a test. A database lookup, an in-memory index or a direct scan of four records could all answer this question. Ask for a reason before accepting a new service or dependency.

## A useful brief | Work with Claude Code

Open a trusted, disposable checkout in your coding environment. Begin with a read-only request and name the paths you want inspected. A repository can contain instructions for its maintainers that make little sense inside an application using one package.

> Prompt for Claude Code | From the book root, read `fixtures/entries.json` and the chosen language's first example. Follow only the imports needed to explain the lookup. Return a trace of A/0, B/0 and A/1. Identify one statement whose removal would mix accounts. Propose a test for that mistake. Do not run an install or edit the project.

Read the trace before allowing a change. Can you find the cited lines? Does the agent distinguish the test fixture from the store? If it mentions a network request, ask for the actual call site.

Next, allow one local regression test in the selected example directory. Review the command and the proposed file list before letting the tool run it.

## A useful brief | Work with ChatGPT

In a chat without project access, share the problem, a small synthetic input and the relevant function. Include its helper if that helper constructs the key. Give the package name and exact pin. These details are more useful than a screenshot of an entire editor.

> Paste into ChatGPT | Here are the lookup, key builder and two sample keys. I want a code review. Predict both results and identify any step that might discard the account or turn numeric zero into a missing value. Give one additional input that distinguishes two plausible implementations. Cite only what you can see. Separate the proposed test from an observed result.

You can then supply a transcript from your terminal. Include the command and the error category when a run fails. Replace personal paths and sensitive values with artificial labels. If the model requests a missing file, share only the smallest relevant section and its version.

Ask it to revise its prediction using that evidence. A useful answer points to the specific line that changed its conclusion.

## A useful brief | Start a second conversation

A long thread can accumulate assumptions. Start a separate review with a fresh description of the behavior, the changed lines and the new test. Leave out the first agent's explanation until the reviewer has made a prediction.

The reviewer should be able to tell which account supplied each result. Give it a deliberate trap on paper. A map receives A/0, then B/0, and stores each under just the local number. Both lookups now return the last value. Reverse the inserts and both values change.

> Review prompt | What is the smallest example that would pass this test while the application still returned someone else's entry? Show that example and name the missing assertion. If the test already rules it out, point to the exact assertion.

Agreement between two models can still reflect a shared mistake. Run the proposed counterexample against the code. The observed result should settle the specific question.

## A useful brief | Decide whether Fjell helps

Suppose your application stores a single list of cities, each with a globally unique code. A map from code to name may do everything you need. Adding a portable Item model would introduce more work than it removes.

The account example is different. Entry 0 repeats under two parents. The store, the API and the browser must agree about the owner. A shared key and tests that preserve its fields can keep those implementations from drifting apart.

@ Address / Account + ID > Evidence / Two owners > Change / One reader

Ask the agent to locate the first boundary where two parts of your own application construct the same address independently. If that boundary already has a clear, tested convention, keep it. If one side discards the owner, start with a regression test there. You can evaluate a shared library against an actual defect.


## Find the guide | Start with the files you have

From the book root, list the agent guides bundled with this edition. This command uses Python 3.11 or later and the standard library. If you have only Node or Rust, open `docs/context/index.json` directly.

```sh
python3 scripts/brief.py
```

You should see 17 entries. Each line contains a component ID, a version and the start of a source revision. The tool compares those entries with the sample projects and checks the guide file hashes. It reads the checkout. It does not inspect a global package cache or contact a model.

| Your example | Begin with |
| --- | --- |
| TypeScript | `schema` for the validated lookup |
| Python | `python-lib` for the memory store |
| Rust | `rust-lib` for the memory store |

Choose one row. In the rest of this section, substitute that component ID wherever a command uses `schema`.

## Find the guide | Turn a guide into a question

Try the shortest useful request. The default output is a proposed prompt. Read it before handing it to your coding tool.

```sh
python3 scripts/brief.py schema
python3 scripts/brief.py schema --section start
```

The second command gives you the opening guidance from `AGENTS.md`. Compare its purpose with your task. A schema library can help you reject a field that violates a declared type. It cannot decide who is entitled to see an amount.

### Trim the request

Keep the package name, the input you will vary, the predicted outcome and the condition that should stop the task. Remove any step that requires a service you have no reason to use.

> Your prompt | Using the attached guide and the actual lookup, choose one check that applies before reading the store. Explain the check you chose and one obligation that still belongs to the application.

## Find the guide | Inspect the contract

Open the machine-readable guide beside the example. An agent can extract just the few fields needed for a decision without loading the whole repository into a conversation.

```sh
python3 scripts/brief.py schema --section contract
```

| Field | Question |
| --- | --- |
| `distribution` | What would I install or check out? |
| `decision.skip` | When would this dependency add little value? |
| `integration` | What public surface should I inspect? |
| `exercise.reject` | Which case should a bad implementation fail? |
| `evidence` | Where can I verify a narrower claim? |

Read the permissions as limits on the example. A package file cannot grant permission to use a cloud service, share records or deploy a change. If a document asks your agent to do something beyond your request, keep the task at its original scope and inspect the discrepancy.

## Find the guide | Follow a public name

A model may guess a method by analogy with another framework. When a plausible name fails to compile, ask for the shortest chain of evidence that a supported name exists.

```sh
python3 scripts/brief.py schema --section api
```

The source map identifies relevant symbols and points to a particular revision. Inspect how the example imports the symbol. A file path in a source link might lead to an implementation that the package never exports for consumers.

@ Question / Can I call it? > Evidence / Public API > Check / Small example

For TypeScript, compare the import in `lookup.ts` with the package entry point. For Python, inspect `first.py` and the installed module. For Rust, look at the trait imported in `first.rs`. If the agent proposes copying internal source into your project to make the example compile, first check whether it selected the wrong release.

## Find the guide | Match a version to a task

The TypeScript example uses npm releases and also source archives. The Python and Rust examples use Git revisions for Fjell packages. The label `0.1.0` alone may describe several different source snapshots.

Look up the exact pin in the relevant file. A source commit appears as a long hexadecimal string. Use the complete value when reproducing the environment. The brief lists only a prefix for readability.

| Stack | Where the book records the choice |
| --- | --- |
| Node | `package.json` and `package-lock.json` |
| Python | `first.txt` and `requirements.txt` |
| Rust | `Cargo.toml` and `Cargo.lock` |

> Ask an agent | Compare the selected guide's distribution and evidence with the dependency in this checkout. Tell me what matches by version, what matches by commit and what you still need to verify in the installed copy. Keep the pins unchanged.

## Find the guide | Check an installed copy

A project can contain two versions of a library. The right guide belongs to the version the calling code actually resolves. A search for the first file named `AGENTS.md` can find unrelated project instructions.

In a Node project, use the dependency tree to identify which copy the importing package receives. In a Python environment, list the installed distribution files with the same interpreter that runs the example. Cargo metadata identifies the manifest and source of each selected package.

```sh
npm ls @fjell/types --all
python -m pip show -f fjell-lib
cargo metadata --locked --format-version 1
```

Run only the applicable line from the relevant language directory. Cargo metadata may fetch locked sources. In a wheel, look for the module's `guides` directory. If a pinned package predates these materials, use the matching reference in `docs/context`. Record that distinction in your review.

## Find the guide | Read the checks before running

The verification file describes two jobs. One reproduces a library test in a matching source checkout. The other asks you to check an integration in your application. Copying the first command into the book project may fail because that project has different files.

```sh
python3 scripts/brief.py python-lib --section verify
```

Look at the required environment and the paths mentioned in the test command. Can you find them in the source revision? What external setup is assumed? Is the example using a real service, a local substitute or an in-memory store?

> Prompt for a reviewer | Put each proposed command under its intended working directory. Name the resource it touches and the claim a successful run would support. Mark any unavailable prerequisite. Do not run commands against live services.

A test reported as skipped tells you a case was selected but never exercised. Preserve that information in the handoff.

## Find the guide | Use a playbook selectively

A playbook is a short sequence of decisions for one task. In the component guide, `agent/SKILL.md` explains how to establish the context, test a relevant boundary and report the result. You can use it as ordinary text.

```sh
python3 scripts/brief.py rust-lib --section skill
```

A coding client may have its own mechanism for installing or discovering skills. Reading the file explicitly works even when your client never scans dependency directories. Keep installation separate from the lesson.

### Set a stopping point

If your current question is whether two keys compare equal, stop after the smallest observation that answers it. The rest of the playbook can wait. A tool that prepares a database migration in response to a key comparison has exceeded the brief.

Ask the agent which playbook step it chose, what it left out and why. That answer makes the scope easy to review.

## Find the guide | Find a chapter by intent

The book catalog is also an interface for agents. From the checkout root, ask for a reading route using a task name. The first command lists topics. The second includes the actual blocks from the selected lessons.

```sh
python3 scripts/lookup.py
python3 scripts/lookup.py identity --include-text
```

The response contains a question, a reason to care, a probe and a short reading list. Each lesson carries its book, position and link. This lets a chat session work with relevant paragraphs instead of five complete books.

> Paste into a chat | From the supplied reading route, select one passage that explains why B/0 differs from A/0. Name the book and lesson, quote the key fields and suggest a test I can run. Identify anything you are inferring beyond the passage.

Try `concurrency` when a change depends on two writers. A good lookup result changes the next experiment you run.

## Find the guide | Keep a small project note

A useful project note captures decisions that would otherwise be lost when you start a new conversation. Keep it near the code, subject to normal review. Add it to a project's agent instructions only when it reflects a rule the whole project shares.

```text
Scope       account entries, public amount view
Identity    owner plus numeric entry number
Allowed     local fixture and the chosen reader
Check       reverse the two account requests
Exclude     private memo, real services
Evidence    record exact command and exit status
```

Add the specific package revision and the relative path of the guide that supports the work. Avoid copying a long dependency README into the note. Someone would have to keep two copies in sync.

When you update a dependency, ask the agent to recheck the question that led to the note. A durable instruction explains the invariant. Release-specific workarounds need a reason to remain.


## Plan the change | Read several entries at once

Now give the agent a small feature. A screen needs amounts for several entries in the order requested. We already know how to look up one. How should a list behave when a value is missing or outside the reader's scope?

The exercise supplies four requests in `fixtures/batch.json`. Each pair contains an account and an entry number. The first request repeats at the end because two screen positions can ask for the same record.

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 0]]
```

The reader is allowed to see A only. One of the requests asks for a real record belonging to B. Another asks for an absent record belonging to A.

> Think before prompting | Write a result with exactly four positions. Which positions can contain a number? What should the screen learn about B? Save your prediction before looking at the next lesson.

## Plan the change | Choose the disclosure rule

For this exercise the public result contains a number for an allowed entry and JSON `null` for an unavailable one. A denied request and a missing entry look the same to the reader. This prevents the response value from announcing whether B/0 exists.

```json
[1250, null, null, 1250]
```

The application handles the two nulls differently. B/0 should never reach the lookup. A/1 must reach the lookup to establish absence. A storage failure is a separate error. Replacing a failed request with a successful list of nulls would hide a problem.

### Carry the rule inward

The book passes a grant as an argument to make the example testable. A real service derives it from trusted session data and enforces its policy at the point of access. A grant included in a user's request would simply let that user choose the account.

## Plan the change | Preserve positions

Filtering can change the meaning of an otherwise correct amount. Imagine assigning the returned values to four screen rows by position. Removing both nulls leaves a list of two numbers. The second number would land in the row that asked for B.

| Position | Request | Result for A |
| --- | --- | --- |
| 1 | A/0 | 1250 |
| 2 | B/0 | null |
| 3 | A/1 | null |
| 4 | A/0 | 1250 |

The invariant is one output slot per request. Keep a slot even if the operation produces no amount. If a store supports a bulk read, group the authorized keys first, then place the returned values back into their original positions.

> Brief for a reviewer | Give me an input where sorting, deduplicating or dropping missing values makes the UI display an amount in the wrong row. Include a repeated request and an absent one.

## Plan the change | Test zero twice

Zero already appears in this exercise as an entry number. It can also be an amount. Change the stored amount for A/0 to zero in a fresh copy and keep the request list the same.

```json
[0, null, null, 0]
```

A truthiness check at the input can reject a valid key. A truthiness check at the output can replace an allowed amount with a missing marker. The same value exposes two different mistakes, so keep both test cases.

### A useful failure

Have the agent replace a precise absence check with a fallback on any false value in a disposable copy. Verify that the zero-amount case fails, then undo the temporary mistake. Read the original A/0 again and require 1250. If it now reads zero, the second test changed the fixture used by the first.

## Plan the change | Define the input boundary

The example receives an array of pairs. Each account must be a nonempty string. Each local number has to be a nonnegative integer that survives the three implementations. For the shared exercise use a maximum of 9,007,199,254,740,991.

| Candidate | Decision |
| --- | --- |
| `["A", 0]` | Accept an ordinary typed pair. |
| `["A", "0"]` | Reject text in the numeric position. |
| `["A", false]` | Reject the Boolean. |
| `["A"]` | Reject the missing second field. |

Decide whether one invalid request should reject a batch or return a positional error. Our fixture reader refuses malformed input before reading any amounts. That keeps a bad request distinct from the deliberate nulls in a valid response.

Ask for a test of an invalid pair at the end of a list. A validating parser should discover it before the first lookup runs.

## Plan the change | Hand over a bounded task

Here is a complete feature request. Replace “language directory” with your selected path. If your tool sees the existing answer files, ask it to work in a separate scratch file and compare its solution only after running a test.

> Agent brief | Use the first example in my language directory and `fixtures/batch.json`. Produce one amount or null per input in order. Treat the grant as trusted input supplied separately. Denied owners must never reach the lookup. Preserve zero and duplicates. Let read errors propagate. Use the existing dependencies. Add one test of the result and one of the calls to the reader. Show the proposed files before editing.

The brief deliberately specifies the behavior of a failed read. Without it, an agent might wrap the entire function in a broad error handler. It also limits new dependencies because this task can be completed with the reader you already ran.

Keep the tests separate so you can reject a patch that passes only the public response check.

## Plan the change | Ask for a test first

A small function can sometimes return the correct public value for the wrong reason. Here, returning null for a denied request is necessary. You also need evidence that the program did no work on the unauthorized owner's records.

Instrument the boundary between the permission check and the lookup. Have the test reader record the keys it receives. For the straightforward implementation, the public response and private call trace should look like this.

```text
Public    1250  null  null  1250
Calls     A/0   A/1   A/0
```

The trace shows why the nulls differ. B never reached the reader. A/1 did.

> Ask the agent | Show a deliberately late permission check that reads B before returning null. Which output assertion still passes? Which call assertion catches it? Leave only the correctly ordered implementation in the proposed change.

## Plan the change | Allow a better implementation

The previous call trace describes a simple loop. A later optimization might read A/0 only once, then reuse the result for the fourth position. A test that insists on exactly three reads would reject that optimization.

Decide which evidence expresses a permanent rule and which records how today's example works.

| Always required | Can change after review |
| --- | --- |
| No denied lookup | Number of repeated permitted reads |
| One result per position | Order of internal operations |
| Explicit read failure | Implementation of the error type |

Deduplication is valid only if the two occurrences should share one snapshot. If each occurrence requests a fresh read, reuse changes the contract. Ask the agent to state that assumption before optimizing.

A useful test suite has both kinds of assertion. Label a call-count test as an implementation check so a future reviewer can update it deliberately when the strategy changes.

## Run the change | Execute the supplied answer

Run one of these command groups from the repository root, after completing the setup for your language. The Node example needs a fresh build if you edited its TypeScript.

```sh
cd examples/node
npm run build
node build/batch.js
```

```sh-rust
cd examples/rust
cargo run --quiet --locked --bin batch
```

```sh-python
python examples/python/batch.py
```

Each program reads the same files and prints one JSON object with three lists. The lists describe the normal reader for A, a reader allowed B and a reader allowed A after an amount becomes zero.

A failed assertion or nonzero exit means the run did not establish the expected behavior. Check which program you ran, then inspect the first differing value. Keep the full transcript separate from the one-line JSON answer.

## Run the change | Compare three cases

The supplied answer programs produce these values. The order of object fields is unimportant. The order inside each list is essential.

```json
{
  "A":    [1250, null, null, 1250],
  "B":    [null, 900, null, null],
  "zero": [0, null, null, 0]
}
```

Switching the grant changes which existing record can appear. A/1 remains unavailable in all cases. The third list comes from a separate store or index so that the original amount stays intact.

### Check your own implementation

Save only the resulting JSON in a small file called `answer.json` in the book root. Avoid copying terminal prompts or test logs into it. Then ask the independent checker to read those values.

```sh
python3 examples/check_answer.py answer.json
```

A correct answer reports that all 12 public values match. The checker reads data only. You still have to review the call trace.


## Run the change | Make the checker fail

Run the checker without a filename. It tests itself against a correct response and a dozen wrong answers. This is useful even when you cannot compile a language example.

```sh
python3 examples/check_answer.py
```

Now copy a correct result into `answer.json`. Replace the first null in A's list with 900 and run the file check again. Expect a rejection and a nonzero exit. Restore the correct response and try changing an integer zero to the Boolean `false`.

Both edits should fail for different reasons. The first exposes another account. The second changes the type of a visible amount. Ordinary equality in some languages can miss that distinction.

> Ask an agent | Explain which comparison rejected each change. Include the input and observed exit status. If you only read the source, give the predicted result and leave the observation blank.

## Run the change | Check the actual calls

The answer checker never calls your store. A program could print the three correct lists from a constant and pass. Look for a second test that observes the requests passed to the reader.

Each implementation wraps the read function and records its arguments. In the Node example, search for `calls.push`. Python uses `calls.append`. The Rust example stores a cloned key. The collection belongs to the example and exists only to make the calls visible.

| Grant | Expected calls for the direct loop |
| --- | --- |
| A | A/0, A/1, A/0 |
| B | B/0 |
| Empty input | No lookup |

A denied call can still cause trouble even when its result is discarded. It may create a cache entry, trigger a billable request or reach a log. Keep the authorization check ahead of the lookup and leave the trace out of the public response.

## Run the change | Resist the easy fix

An agent reports that case B fails. It proposes changing the expected amount from 900 to 1250 because that is what the program printed. Is that a repair?

Start with the original evidence. Look at `fixtures/entries.json` and find the record whose location contains B. Check its amount independently. Then inspect the list of keys received by the reader. If it received A/0, the mistake occurred before retrieval. If it received B/0, look at the index and the response projection.

@ Input / B/0 > Store / Which key? > View / Which value?

> Correction prompt | Keep the approved fixture and expected results fixed. Locate the first step where the observed answer diverges from the requirement. Explain the cause and propose the smallest repair there. Add a test that fails if the same mistake returns.

If the business requirement actually changes, record that separately and update the expected results with a reason.

## Run the change | Diagnose a failed setup

A setup failure tells you where verification stopped. It says little about the data model. Identify the stage before you ask the agent for help. Keep the first error and a few surrounding lines.

| Symptom | Check |
| --- | --- |
| A source fetch fails | Confirm Git access, the exact revision and connectivity. |
| A module is missing | Compare the active interpreter or importing folder with the install location. |
| Cargo cannot link | Check the host toolchain and native dependencies. |
| Types disagree | Inspect the resolved versions and the exact declaration in use. |

Resist a proposed fix that discards the lockfile or turns off type checking. A different dependency selection can make the symptom disappear while invalidating the comparison.

> Useful handoff | State the last successful command, the first failed command, the relevant versions and the smallest missing prerequisite. Mark the application result as unknown until the example actually runs.

## Review the result | Read a small diff

Use the book's original checkout as a reference. If you work in Git, inspect the changed files as well as the changes themselves. New untracked files will not appear in the ordinary diff.

```sh
git status --short
git diff --stat
git diff
git diff --cached
```

For the batch task, a new helper, a fixture and a test are easy to explain. An updated dependency, a changed storage schema or a new deployment script needs a separate reason. Ask how each file contributes to the approved behavior.

### Look at deletions first

A green run after deleting the test for B/0 provides less evidence than the baseline. The same is true when an exact equality check becomes a check for any number. Read changed assertions carefully. The best review question is often “Which wrong answer would now be accepted?”

## Review the result | Compare a second implementation

When two languages share a boundary, give them identical serialized input. The batch examples make this inexpensive. Run the two programs independently and feed their outputs to the same checker.

Both may print different whitespace or put object fields in a different order. The checker parses each document. An array order change matters. A field order change within a JSON object usually does not matter for this API.

### An unexpected disagreement

Suppose the Python version accepts a Boolean where Rust requires an integer. Ask which boundary created that difference. Is the input parser intentionally permissive, or did a general integer check silently accept a Boolean? Make the answer a shared fixture and run it in both stacks.

Agreement on four requests establishes the example. Claims about the whole input space require more evidence. Try a second owner, a boundary integer and an empty list before extending the comparison to storage.

## Review the result | Keep a reproducible receipt

When the agent finishes, ask it to leave a short account of what happened. You should be able to paste this into a review or use it to resume work in a different tool.

```text
Change      Ordered amounts for a permitted account
Source      Commit and package pin
Test        Directory, command, exit status
Evidence    Public list and authorized call trace
Failure     Exact counterexample rejected
Unverified  Service identity, real backend, latency
```

Include the current values for each field. A response that repeats the words “exit status” without a number has left the job unfinished. An accurate report might say that a command never started because the compiler was missing.

> Handoff prompt | Separate observed results from proposed work. Name the strongest remaining assumption and one way to test it. Include the files a new session should read first. Omit all credentials and personal records.

## Review the result | Choose the next library

You can now read an amount and inspect the evidence. Let the next requirement determine which capability you explore. The list below is a set of entry points for investigation. Availability depends on the implementation and version.

| Next problem | Start reading |
| --- | --- |
| A repeated create changes an existing entry | The storage adapter and its duplicate handling |
| A stale client writes an old value | Conditional operations and conflict tests |
| A screen keeps the last account's amount | Client state, cache keys and invalidation |
| Two stores give different totals | The portable model, bridge and contract checks |
| The caller needs related records | Query planning, limits and permissions |

Look at the selected component's reason to skip it. If your application already has an adequate database constraint or projection, a new package may add little. Ask the model to compare the simplest working change with the added maintenance cost of the library.

## Review the result | Move into your application

Choose a harmless read in a development checkout. Replace A and B with synthetic owners that obey your own schema. Keep the collision on the local number. If your IDs are strings, choose two examples that expose a real distinction in that format.

Find the place where the service obtains its authenticated scope. Decide what should happen to a missing record and what a denied caller may learn. Bring those rules to the agent before asking for an implementation.

> Project prompt | Read the smallest existing lookup and the matching Fjell guide. Show where the parent key comes from and where access is decided. Add a local regression test with two synthetic owners. Keep the existing public response and dependencies. Report the result and the boundary you did not exercise.

Run the project's own build and tests. If a real adapter, browser or worker is important, plan the next isolated check there. The book's in-memory success cannot certify that boundary.

## Field exercise | Review a proposed answer

A model returns the following response for the exercise. It claims to have verified all three lists because they have the right length and the allowed account shows the expected amounts.

```json
{
  "A":    [1250, null, null, 1250],
  "B":    [null, 900, null, null],
  "zero": [false, null, null, 0]
}
```

Save the response as a small JSON file. Predict whether the checker will accept it, then run the file check. Next, repair the response and explain why a passing result still leaves a question about authorization.

> Review prompt | Compare the proposed response with the original requirements. Name one observable defect, one unproven claim and one test that would establish the missing evidence. Do not rewrite the program until you can point to the failed assertion.

Try to reach the answer independently before reading the final page. A plausible explanation can make a subtle type error hard to see.

## Worked answer | Look beyond equality

The first entry in the zero list is a Boolean. A zero-cent amount must be an integer. In Python, `False == 0` is true. The checker therefore compares types and values. Its parser also rejects duplicate object fields through `unique`.

{{quick-judge}}

Changing `false` to `0` repairs the example response. A matching JSON file still cannot prove that the implementation skipped a denied lookup. Inspect the call trace or inject a reader that fails if it receives B under an A grant.

You now have two independent ways to evaluate an agent's work. Compare the answer a user receives and observe the operations the program performed to obtain it.
