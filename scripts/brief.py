"""Read the exact reference guides used by this edition. No network or model needed."""

import argparse
import hashlib
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "docs/context"
EXAMPLES = ROOT / "examples"
FILES = {
    "contract": "FJELL_AGENT.json",
    "start": "AGENTS.md",
    "api": "agent/api.md",
    "use": "agent/use.md",
    "verify": "agent/verify.md",
    "skill": "agent/SKILL.md",
}


def declared():
    result = {}
    node = json.loads((EXAMPLES / "node/package.json").read_bytes())
    lock = json.loads((EXAMPLES / "node/package-lock.json").read_bytes())
    for package, pin in node["dependencies"].items():
        if package.startswith("@fjell/"):
            name = package.removeprefix("@fjell/")
            info = lock["packages"]["node_modules/" + package]
            if pin.startswith("https://"):
                if pin != info["resolved"]:
                    raise ValueError("Node tarball disagrees with lockfile")
                pin = pin.split("/")[-1]
            elif pin != info["version"]:
                raise ValueError("Node version disagrees with lockfile")
            result[name] = (package, pin)
    for name in ["first.txt", "requirements.txt"]:
        for line in (EXAMPLES / "python" / name).read_text().splitlines():
            if line.startswith("fjell-"):
                package, url = line.split(" @ ")
                source, pin = url.rsplit("@", 1)
                repo = source.rsplit("/", 1)[-1]
                result[repo] = (package, pin)
    manifest = tomllib.loads((EXAMPLES / "rust/Cargo.toml").read_text())
    locked = tomllib.loads((EXAMPLES / "rust/Cargo.lock").read_text())["package"]
    for package, row in manifest["dependencies"].items():
        if not package.startswith("fjell-"):
            continue
        repo = row["git"].rsplit("/", 1)[-1]
        pin = row["rev"]
        if not any(
            item["name"] == package
            and item["source"] == f"git+{row['git']}?rev={pin}#{pin}"
            for item in locked
        ):
            raise ValueError("Rust source disagrees with lockfile")
        result[repo] = (package, pin)
    return result


def verified():
    rows = json.loads((GUIDES / "index.json").read_bytes())["components"]
    pins = declared()
    if rows.keys() != pins.keys():
        raise ValueError("Guide list differs from the examples")
    for key, row in rows.items():
        if not re.fullmatch("[a-z0-9-]+", key) or set(row["files"]) != set(
            FILES.values()
        ):
            raise ValueError("Unexpected guide layout")
        folder = GUIDES / key
        for path, digest in row["files"].items():
            if hashlib.sha256((folder / path).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Guide differs from this edition: {key}/{path}")
        data = json.loads((folder / FILES["contract"]).read_bytes())
        expected = (
            row["version"]
            if data["distribution"]["channel"] == "npm"
            else row["revision"]
        )
        if (
            pins[key] != (row["package"], expected)
            or data["id"] != key
            or data["language"] != row["language"]
            or data["format"] != "fjell.agent/1"
            or data["distribution"]["name"] != row["package"]
            or data["distribution"]["version"] != row["version"]
            or data["evidence"]["revision"] != row["revision"]
        ):
            raise ValueError(f"Mismatched package: {key}")
    return rows


def excerpt(key, section="prompt"):
    if key not in verified():
        raise ValueError("Unknown component")
    if section == "prompt":
        text = (GUIDES / key / FILES["use"]).read_text()
        lines = [line[2:] for line in text.splitlines() if line.startswith("> ")]
        if len(lines) != 1:
            raise ValueError("Expected one task prompt")
        return lines[0]
    return (GUIDES / key / FILES[section]).read_text().strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    rows = verified()
    p.add_argument("component", nargs="?", choices=sorted(rows))
    p.add_argument("--section", choices=["prompt", *FILES], default="prompt")
    args = p.parse_args()
    if not args.component:
        for key, row in sorted(rows.items()):
            print(key, row["version"], row["revision"][:12])
        return
    print(excerpt(args.component, args.section))


if __name__ == "__main__":
    main()
