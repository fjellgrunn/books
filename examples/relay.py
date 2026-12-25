"""Exchange one synthetic packet across all nine ordered runtime pairs."""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
commands = {
    "Node.js": ("node", ["node", "build/quick.js"]),
    "Python": ("python", [sys.executable, "quick.py"]),
    "Rust": (
        "rust",
        ["cargo", "run", "--quiet", "--locked", "--offline", "--bin", "quick", "--"],
    ),
}
expected = {
    "entry": 0,
    "rows": 5,
    "amountMinor": -1250,
    "currency": "USD",
    "totalMinor": -3550,
}


def run(name, mode, body=None):
    folder, args = commands[name]
    result = subprocess.run(
        [*args, mode],
        cwd=HERE / folder,
        capture_output=True,
        input=body,
        timeout=90,
        check=True,
    )
    return result.stdout


for writer in commands:
    packet = run(writer, "--emit")
    if len(packet) > 4096:
        raise RuntimeError("Unexpected fixture size")
    for reader in commands:
        answer = json.loads(run(reader, "--receive", packet))
        if answer != expected:
            raise RuntimeError("Wrong receipt")
        print(f"{writer} -> {reader} | entry 0 | USD -1250 | total -3550")
