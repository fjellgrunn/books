"""Run the programs and compare their actual output with every printed result."""

import subprocess
import sys

from library import ROOT, VERSION, chapters, volumes


def run(directory, *command):
    return subprocess.run(
        command,
        cwd=ROOT / "examples" / directory,
        capture_output=True,
        text=True,
        timeout=240,
        check=True,
    ).stdout.strip()


def check():
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    pages = {book.id: chapters(book) for book in volumes}
    outputs = {}
    commands = {}
    for name, lessons in pages.items():
        for page in lessons:
            for block in page.blocks:
                if block[0] != "code":
                    continue
                text, source = block[1:3]
                key = (name, page.id)
                if source == "output":
                    assert key not in outputs
                    outputs[key] = text
                if source == "sh":
                    assert key not in commands
                    commands[key] = text.splitlines()
    clone = f"git clone -b {VERSION} https://github.com/fjellgrunn/books"
    first = {
        "node": ["npm", "run", "first", "--silent"],
        "python": [sys.executable, "first.py"],
        "rust": ["cargo", "run", "--quiet", "--locked", "--bin", "first"],
    }
    for n, (stack, command) in enumerate(first.items(), 2):
        intro = ("quickstart", f"task-{n}")
        start = (stack, "task-1")
        assert commands[intro] == commands[start]
        assert commands[start][:2] == [clone, f"cd books/examples/{stack}"]
        printed = ["python", "first.py"] if stack == "python" else command
        assert commands[start][-1] == " ".join(printed)
        observed = run(stack, *command)
        assert (
            outputs.pop(intro) == outputs.pop(start) == observed == "1250\n900\nmissing"
        )
        print(stack, "first read verified")
    assert outputs.pop(("overview", "task-6")) == run(
        "python", sys.executable, "tables.py"
    )
    assert outputs.pop(("overview", "task-17")) == run(".", sys.executable, "roster.py")
    assert outputs.pop(("python", "task-6")) == run("python", sys.executable, "edit.py")
    assert outputs.pop(("rust", "task-7")) == run(
        "rust", "cargo", "run", "--quiet", "--locked", "--bin", "edits"
    )
    assert (
        run(".", sys.executable, "roster_answer.py")
        == "6 orders, 2 scopes and an empty season verified"
    )
    expected = (
        '{"A":[1250,null,null,1250],"B":[null,900,null,null],"zero":[0,null,null,0]}'
    )
    for variant in [
        run("node", "node", "build/batch.js"),
        run("python", sys.executable, "batch.py"),
        run("rust", "cargo", "run", "--quiet", "--locked", "--bin", "batch"),
    ]:
        assert variant == expected
        measured = subprocess.run(
            [sys.executable, "examples/check_answer.py", "-"],
            input=variant,
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=True,
        )
        assert measured.stdout.strip() == "All 12 public values match"
    assert (
        run(".", sys.executable, "check_answer.py")
        == "1 valid answer and 12 counterexamples checked"
    )
    rejected = subprocess.run(
        [sys.executable, "examples/check_answer.py", "-"],
        input=expected.replace("1250", "900", 1),
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert rejected.returncode and "Answer rejected" in rejected.stderr
    assert (
        run("node", "node", "--unhandled-rejections=strict", "build/sharing.js")
        == "Both callers failed, one retry succeeded, scopes stayed separate"
    )
    assert run("python", sys.executable, "policy.py").splitlines() == [
        "policy ok, zero preserved",
        "one commit, one conflict, B unchanged",
        "copy, retry and divergent destination checked",
    ]
    for number, example in ((20, "guarded"), (27, "transfer")):
        key = ("rust", f"task-{number}")
        cmd = ["cargo", "run", "--quiet", "--locked", "--bin", example]
        assert commands[key] == [" ".join(cmd)]
        assert outputs.pop(key) == run("rust", *cmd)
    assert not outputs, outputs
    assert run("python", sys.executable, "history.py") == "before 1250\nafter 1300"
    duplicate = run("node", "npm", "run", "storage", "--silent")
    assert duplicate.splitlines()[-1] == "duplicate rejected, A = 1250, B = 900"
    print("SQL, conditional writes, rollback, reports and duplicate create verified")


if __name__ == "__main__":
    check()
