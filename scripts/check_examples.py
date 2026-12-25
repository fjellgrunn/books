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
    assert outputs.pop(("python", "task-6")) == run("python", sys.executable, "edit.py")
    assert outputs.pop(("rust", "task-7")) == run(
        "rust", "cargo", "run", "--quiet", "--locked", "--bin", "edits"
    )
    assert not outputs, outputs
    assert run("python", sys.executable, "history.py") == "before 1250\nafter 1300"
    duplicate = run("node", "npm", "run", "storage", "--silent")
    assert duplicate.splitlines()[-1] == "duplicate rejected, A = 1250, B = 900"
    print("SQL, conditional writes, rollback, reports and duplicate create verified")


if __name__ == "__main__":
    check()
