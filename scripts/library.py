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
VERSION = "v0.4.0"
EDITION = 4
EDITION_NAME = "Fourth edition"
DATE = "2026-12-26"
RIGHTS = "Books and illustrations published by Discursive. No additional license is granted."
FIRST_VERSION = "v0.1.0"
EXAMPLE_VERSION = "v0.3.0"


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
        "Item identity, SQL mappings and data contracts",
        "Map full Item keys to SQL and document storage. Verify write conditions, authorized views and data migration.",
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
        "Keyed lookups and scoped batch reads",
        "Read Items by key in Node.js, Python or Rust. Validate batch inputs and verify the ordered response and reader calls.",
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
        "TypeScript keys, filesystem stores and HTTP",
        "Validate contained keys, call the filesystem adapter and test HTTP projections, cache invalidation and shared reads.",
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
        "Conditional writes, SQL and archived reports",
        "Read and replace Items, map SQLite rows and query named DuckDB captures under explicit access rules.",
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
        "Store traits and SQL transactions",
        "Call the Reader and Store traits, verify SQLite conflicts and rollbacks, and scope work to a PostgreSQL transaction.",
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
    _, _, path, first, last, tag = block
    if first is None:
        return None
    # The examples are unchanged. Link to their published revisions so citations
    # work before the new edition is tagged and preserve first-edition line links.
    version = FIRST_VERSION if tag.startswith("original-") else EXAMPLE_VERSION
    return f"{REPO}/blob/{version}/{path}#L{first}-L{last}"
