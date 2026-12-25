"""Read a task-specific route through the books without installing dependencies."""

import argparse
import copy
import json
from pathlib import Path

from library import GUIDE, OUT, ROOT, chapters, volumes


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def routes():
    return load(ROOT / "docs/routes.json")


def find(topic, include_text=False):
    catalog = load(OUT / "catalog.json")
    route = routes()[topic]
    books = {b["id"]: b for b in catalog["volumes"]}
    reading = []
    for ident in route["chapters"]:
        key, number = ident.split("/")
        book = books[key]
        index = int(number) - 1
        if not 0 <= index < len(book["chapters"]):
            raise ValueError("No such chapter")
        chapter = copy.deepcopy(book["chapters"][index])
        chapter.update(book=book["title"], focus=book["focus"], id=ident)
        chapter["url"] = GUIDE + "library/" + chapter.pop("href")
        if include_text:
            volume = next(b for b in volumes if b.id == key)
            page = chapters(volume)[index]
            if page.title != chapter["title"]:
                raise ValueError("Rebuild the catalog")
            chapter["blocks"] = [
                {"kind": kind, "values": data} for kind, *data in page.blocks
            ]
        reading.append(chapter)
    return {
        "topic": topic,
        "question": route["question"],
        "why": route["why"],
        "probe": route["probe"],
        "author": catalog["author"],
        "publisher": catalog["publisher"],
        "edition": catalog["edition"],
        "source": catalog["source"],
        "reading": reading,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="?", choices=sorted(routes()))
    parser.add_argument(
        "--include-text",
        action="store_true",
        help="Include chapter paragraphs, diagrams, tables and code",
    )
    args = parser.parse_args()
    answer = (
        find(args.topic, args.include_text)
        if args.topic
        else {k: r["question"] for k, r in routes().items()}
    )
    print(json.dumps(answer, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
