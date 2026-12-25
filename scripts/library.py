"""One editorial source for print, web and reflowable editions."""

import re
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
ART = ROOT / "assets/art"
FONTS = ROOT / "assets/fonts"
AUTHOR = "Timothy O'Brien"
PUBLISHER = "Discursive"
SERIES = "Fjell Field Library"
REPO = "https://github.com/fjellgrunn/books"
GITHUB = "https://github.com/fjellgrunn/"
GUIDE = "https://getfjell.com/"
VERSION = "v0.3.0"
EDITION = 3
DATE = "2026-12-25"


@dataclass(frozen=True)
class Volume:
    id: str
    number: str
    area: str
    title: str
    lines: tuple[str, ...]
    subtitle: str
    intro: str
    ink: str
    accent: str
    spot: str
    links: tuple[tuple[str, str], ...]

    @property
    def name(self):
        return "fjell-" + self.id


volumes = [
    Volume(
        "overview",
        "01",
        "Overview",
        "Fjell Basics",
        ("Fjell", "Basics"),
        "Design data contracts with a coding agent",
        "Follow one record from SQL to a browser. Decide which promises travel with the data and give an agent a test for each.",
        "#123f39",
        "#08645a",
        "#f1ca67",
        (
            ("Item model and containment", GUIDE + "items.html"),
            ("Storage and the Item contract", GUIDE + "item-bridge.html"),
            ("Portable profile and fixtures", GITHUB + "specification"),
            ("Cross-language conformance", GITHUB + "conformance"),
            ("Business answer checks", GITHUB + "contracts"),
            ("Run the table example", REPO + f"/tree/{VERSION}/examples/python"),
        ),
    ),
    Volume(
        "quickstart",
        "02",
        "Quick Start",
        "Fjell Quick Start",
        ("Fjell", "Quick Start"),
        "Your first verified change with a coding agent",
        "Run one lookup, ask Claude Code or ChatGPT for a small change and prove it worked. Pick any one of the three languages.",
        "#71341e",
        "#9d421c",
        "#ffce6c",
        (
            (
                "Runnable examples",
                REPO + f"/tree/{VERSION}/examples",
            ),
            ("Four sample records and their model", REPO + f"/tree/{VERSION}/fixtures"),
            ("TypeScript keys and queries", GITHUB + "schema"),
            ("Python memory store", GITHUB + "python-lib"),
            ("Rust memory store", GITHUB + "rust-lib"),
            ("Portable Items", GUIDE + "portable.html"),
        ),
    ),
    Volume(
        "node",
        "03",
        "Node.js",
        "Fjell for Node.js",
        ("Fjell for", "Node.js"),
        "Build and test a TypeScript API with an agent",
        "Trace a request through TypeScript, a file store and a client cache. Give a coding agent precise work at each boundary.",
        "#182f49",
        "#275878",
        "#ffb86b",
        (
            ("Runnable TypeScript project", REPO + f"/tree/{VERSION}/examples/node"),
            ("Key and Item declarations", GITHUB + "types"),
            ("Validation library", GITHUB + "validation"),
            ("Filesystem adapter", GITHUB + "lib-fs"),
            ("Portable projections", GITHUB + "schema"),
            ("16 Node.js examples", GUIDE + "example-node.html"),
        ),
    ),
    Volume(
        "python",
        "04",
        "Python",
        "Fjell for Python",
        ("Fjell for", "Python"),
        "Guide an agent through storage and reporting",
        "Start in a clean environment. Test a stale edit, keep a history in DuckDB and decide what a reporting user may see.",
        "#174950",
        "#0a6267",
        "#f8cb77",
        (
            ("Runnable Python project", REPO + f"/tree/{VERSION}/examples/python"),
            ("Python domain library", GITHUB + "python-lib"),
            ("Schema and projections", GITHUB + "python-schema"),
            ("DuckDB archive", GITHUB + "python-lib-duckdb"),
            ("Streamlit panels", GITHUB + "python-streamlit"),
            ("Python keys and records", GITHUB + "python-types"),
        ),
    ),
    Volume(
        "rust",
        "05",
        "Rust",
        "Fjell for Rust",
        ("Fjell for", "Rust"),
        "Agent-assisted design from keys to transactions",
        "Read the types before asking an agent to write code. Follow a conflict through memory, SQLite, a transaction and an API.",
        "#55282a",
        "#983927",
        "#ffb164",
        (
            ("Runnable Rust project", REPO + f"/tree/{VERSION}/examples/rust"),
            ("Key and Item types", GITHUB + "rust-types"),
            ("Reader and Store contracts", GITHUB + "rust-core"),
            ("In-memory implementation", GITHUB + "rust-lib"),
            ("SQLite and PostgreSQL adapter", GITHUB + "rust-lib-sql"),
            ("Storage envelope", GITHUB + "rust-store-codec"),
        ),
    ),
]


@dataclass
class Page:
    section: str
    title: str
    blocks: list
    id: str


def excerpts(marker="lesson"):
    if marker not in {"book", "lesson"}:
        raise ValueError("Unknown edition")
    result = {}
    for path in sorted((ROOT / "examples").rglob("*")):
        if (
            not path.is_file()
            or any(
                part in {"node_modules", "build", "target", ".venv"}
                for part in path.parts
            )
            or path.suffix not in (".ts", ".py", ".rs")
        ):
            continue
        lines = path.read_text().splitlines()
        for i, line in enumerate(lines):
            match = re.fullmatch(rf"\s*(?://|#|--) {marker}: (\S+)", line)
            if not match:
                continue
            tag = match[1]
            assert tag not in result, tag
            end = next(
                j
                for j in range(i + 1, len(lines))
                if re.fullmatch(r"\s*(?://|#|--) end", lines[j])
            )
            code = dedent("\n".join(lines[i + 1 : end])).strip("\n")
            result[tag] = (code, str(path.relative_to(ROOT)), i + 2, end)
    return result


def chapters(book):
    snippets = {
        **excerpts(),
        **{"original-" + k: v for k, v in excerpts("book").items()},
    }
    pages = []
    body = (ROOT / "manuscripts" / (book.id + ".md")).read_text()
    for part in re.split(r"^## ", body, flags=re.MULTILINE):
        if not part.strip():
            continue
        header, rest = part.strip().split("\n", 1)
        section, title = header.split(" | ", 1)
        blocks = []
        for b in rest.strip().split("\n\n"):
            b = b.strip()
            if b.startswith("{{") and b.endswith("}}"):
                tag = b[2:-2]
                text, path, first, last = snippets[tag]
                blocks.append(("code", text, path, first, last, tag))
            elif b.startswith("```"):
                assert b.endswith("```")
                kind, code = b[3:-3].strip("\n").split("\n", 1)
                blocks.append(("code", code, kind, None, None, None))
            elif b.startswith("> "):
                key, text = b[2:].split(" | ", 1)
                blocks.append(("note", key, text))
            elif b.startswith("! "):
                asset, desc, caption = b[2:].split(" | ")
                assert (ART / (asset + ".jpg")).exists()
                blocks.append(("art", asset, desc, caption))
            elif b.startswith("@ "):
                steps = [tuple(x.split(" / ")) for x in b[2:].split(" > ")]
                assert len(steps) in (2, 3) and all(len(t) == 2 for t in steps), steps
                blocks.append(("flow", steps))
            elif b.startswith("|"):
                rows = [
                    [c.strip() for c in line.strip("|").split("|")]
                    for line in b.splitlines()
                ]
                assert 2 <= len(rows[0]) <= 3 and all(
                    len(row) == len(rows[0]) for row in rows
                )
                blocks.append(("table", [rows[0], *rows[2:]]))
            elif b.startswith("### "):
                blocks.append(("sub", b[4:]))
            else:
                assert "\n" not in b, b
                blocks.append(("p", b))
        pages.append(
            Page(
                section,
                title,
                blocks,
                f"task-{len(pages)}" if pages else "introduction",
            )
        )
    assert pages[0].section == "Introduction"
    return pages


def source_link(block):
    _, _, path, first, last, _ = block
    return f"{REPO}/blob/{VERSION}/{path}#L{first}-L{last}" if first else None
