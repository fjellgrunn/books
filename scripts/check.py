"""Check print, web, agent and EPUB outputs against the editorial sources."""

import hashlib
import json
import re
import uuid
import xml.etree.ElementTree as ET
from textwrap import dedent
from urllib.parse import urlparse
from zipfile import ZIP_STORED, ZipFile

import brief
from bs4 import BeautifulSoup
from digital import identifier, render_block
from library import (
    AUTHOR,
    DATE,
    EDITION,
    EDITION_NAME,
    EXAMPLE_VERSION,
    FIRST_VERSION,
    OUT,
    PUBLISHER,
    REPO,
    RIGHTS,
    ROOT,
    VERSION,
    chapters,
    excerpts,
    source_link,
    volumes,
)
from lookup import find, routes
from pypdf import PdfReader


def compact(text):
    return re.sub(r"\s+", "", text)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local_links(path, soup):
    ids = [el["id"] for el in soup.select("[id]")]
    assert len(ids) == len(set(ids))
    for tag in soup.select("[href],[src]"):
        link = urlparse(tag.get("href", tag.get("src")))
        if link.scheme:
            assert link.scheme == "https" and link.netloc in {
                "github.com",
                "getfjell.com",
            }, link
        elif link.path:
            target = (path.parent / link.path).resolve()
            assert target.is_relative_to(OUT.resolve()) and target.is_file(), target
        else:
            assert link.fragment in ids, link.fragment
    assert all(tag.has_attr("alt") for tag in soup.select("img"))


def check_epub(book, pages):
    with ZipFile(OUT / "epub" / (book.name + ".epub")) as z:
        names = z.namelist()
        assert len(names) == len(set(names))
        assert names[0] == "mimetype" and z.infolist()[0].compress_type == ZIP_STORED
        assert z.read("mimetype") == b"application/epub+zip"
        assert z.testzip() is None
        package = ET.fromstring(z.read("EPUB/package.opf"))
        assert package.findtext(".//{*}creator") == AUTHOR
        assert package.findtext(".//{*}publisher") == PUBLISHER
        assert package.findtext(".//{*}identifier") == identifier(book)
        assert package.findtext(".//{*}title") == book.title
        assert package.findtext(".//{*}date") == DATE
        assert package.findtext(".//{*}rights") == RIGHTS
        assert package.findtext(".//{*}meta[@property='dcterms:modified']") == (
            DATE + "T00:00:00Z"
        )
        assert (
            z.read("EPUB/cover.jpg")
            == (OUT / "cover" / (book.id + ".jpg")).read_bytes()
        )
        mf = {el.get("id"): el.get("href") for el in package.findall(".//{*}item")}
        paths = [mf[el.get("idref")] for el in package.findall(".//{*}itemref")]
        assert paths == [
            "cover.xhtml",
            "title.xhtml",
            "nav.xhtml",
            *[p.id + ".xhtml" for p in pages],
            "sources.xhtml",
        ]
        assert set(names) == {
            "mimetype",
            "META-INF/container.xml",
            "EPUB/package.opf",
            *("EPUB/" + p for p in mf.values()),
        }
        nav = ET.fromstring(z.read("EPUB/nav.xhtml"))
        toc = nav.find(".//{*}nav[@id='toc']")
        assert toc is not None
        assert [(a.get("href"), a.text) for a in toc.iterfind(".//{*}a")] == [
            *((p.id + ".xhtml", p.title) for p in pages),
            ("sources.xhtml", "Sources and further reading"),
        ]
        assert EDITION_NAME in z.read("EPUB/title.xhtml").decode()
        for href in paths:
            doc = ET.fromstring(z.read("EPUB/" + href))
            for el in doc.iter():
                if el.tag.endswith("}img"):
                    assert el.get("alt")
                for key in ("href", "src"):
                    link = el.get(key)
                    if link and not link.startswith("https://"):
                        assert "EPUB/" + link in names
        for page in pages:
            data = z.read("EPUB/" + page.id + ".xhtml").decode()
            assert all(render_block(b, pages, True) in data for b in page.blocks)


def verify():
    if not __debug__:
        raise RuntimeError("Run these checks with Python assertions enabled")
    assert AUTHOR == "Timothy O'Brien" and PUBLISHER == "Discursive"
    docs = json.loads((OUT / "catalog.json").read_text())
    assert (docs["author"], docs["publisher"]) == (AUTHOR, PUBLISHER)
    assert EDITION == 4 and VERSION == "v0.4.0"
    assert (docs["edition"], docs["published"], docs["source"]) == (
        EDITION,
        DATE,
        f"{REPO}/tree/{VERSION}",
    )
    assert [b.id for b in volumes] == [
        "overview",
        "quickstart",
        "node",
        "python",
        "rust",
    ]
    assert len(docs["volumes"]) == 5
    ids = {v["identifier"] for v in docs["volumes"]}
    assert len(ids) == 5
    assert not ids & {
        uuid.uuid5(uuid.NAMESPACE_URL, f"{REPO}/{prior}/{book.id}").urn
        for prior in ("v0.1.0", "v0.2.0", "v0.3.0")
        for book in volumes
    }
    sums = (OUT / "SHA256SUMS").read_text().splitlines()
    assert len(sums) == 10
    snippets = excerpts()
    cited = set()
    arts = set()
    covers = set()
    count = 0
    for book, record in zip(volumes, docs["volumes"], strict=True):
        pages = chapters(book)
        count += len(pages)
        assert (
            record["identifier"] == identifier(book) and record["title"] == book.title
        )
        assert len(pages) == 46 and record["pages"] == len(pages) + 4
        assert pages[0].section == "Introduction"
        assert set(record["files"]) == {"html", "jpg", "epub", "pdf"}
        for fmt, item in record["files"].items():
            path = OUT / item["href"]
            assert (
                path.stat().st_size == item["bytes"] and digest(path) == item["sha256"]
            )
            if fmt in {"pdf", "epub"}:
                assert digest(path) + "  " + path.name in sums
            if fmt == "jpg":
                covers.add(digest(path))
        html_path = OUT / record["files"]["html"]["href"]
        html = html_path.read_text()
        soup = BeautifulSoup(html, "html.parser")
        local_links(html_path, soup)
        assert soup.h1.get_text() == book.title
        assert soup.select_one("meta[name=author]")["content"] == AUTHOR
        assert soup.select_one("meta[name=publisher]")["content"] == PUBLISHER
        for key, value in {
            "identifier": record["identifier"],
            "issued": DATE,
            "rights": RIGHTS,
        }.items():
            assert soup.select_one(f"meta[name='dcterms.{key}']")["content"] == value
        assert EDITION_NAME in soup.select_one(".author").text
        assert len(soup.select("#contents li")) == len(pages) + 1
        assert not soup.select("[onclick],[onload],script:not([src])")
        pdf = PdfReader(OUT / record["files"]["pdf"]["href"])
        meta = pdf.metadata
        assert meta is not None and meta.author == AUTHOR and meta.creator == PUBLISHER
        assert PUBLISHER in (meta.subject or "") and book.title in (meta.title or "")
        assert EDITION_NAME in (meta.subject or "") and RIGHTS in (meta.subject or "")
        assert meta.creation_date is not None and meta.creation_date.date().isoformat() == DATE
        assert len(pdf.pages) == len(pdf.outline) == record["pages"]
        expected = [
            book.title,
            "Contents",
            "Continue reading",
            *[p.title for p in pages],
            "Sources and further reading",
        ]
        assert [o.title for o in pdf.outline] == expected
        assert [pdf.get_destination_page_number(o) for o in pdf.outline] == list(
            range(len(expected))
        )
        assert sum(len(pdf.pages[k]["/Annots"]) for k in (1, 2)) >= len(pages) + 1
        for n, page in enumerate(pdf.pages):
            assert tuple(page.mediabox) == (0, 0, 432, 648)
            raw = page.extract_text()
            assert "\ufffd" not in raw
            assert compact(expected[n]) in compact(raw), (book.id, n)
            if n in {0, len(pdf.pages) - 1}:
                assert AUTHOR in raw and PUBLISHER in raw
        for i, (page, info) in enumerate(zip(pages, record["chapters"], strict=True)):
            assert (
                info["href"] == record["files"]["html"]["href"] + "#" + page.id
                and info["page"] == i + 4
            )
            assert info["title"] == page.title
            section = soup.select_one("section#" + page.id)
            assert section.h2.get_text() == page.title
            paper = pdf.pages[i + 3]
            text = compact(paper.extract_text())
            links = {
                annotation.get_object().get("/A", {}).get("/URI")
                for annotation in paper["/Annots"]
            }
            refs = []
            for block in page.blocks:
                assert render_block(block, pages, False) in html
                if block[0] == "art":
                    arts.add(block[1])
                if block[0] in {"p", "sub", "note", "art"}:
                    phrase = compact(block[-1].replace("`", ""))
                    assert phrase in text, (book.id, page.id, phrase[:60])
                if block[0] == "table":
                    for row in block[1]:
                        for value in row:
                            assert compact(value.replace("`", "")) in text, (
                                book.id,
                                page.id,
                                value,
                            )
                if block[0] == "flow":
                    for name, value in block[1]:
                        assert compact(name.upper()) in text and compact(value) in text
                if block[0] != "code":
                    continue
                code, path, first, last, tag = block[1:]
                assert compact(code) in text, (book.id, page.id, path)
                if path == "json":
                    json.loads(code)
                if first:
                    cited.add(tag)
                    original = (ROOT / path).read_text().splitlines()[first - 1 : last]
                    assert code == dedent("\n".join(original)).strip("\n")
                    link = source_link(block)
                    tag_version = (
                        FIRST_VERSION if tag.startswith("original-") else EXAMPLE_VERSION
                    )
                    assert link == f"{REPO}/blob/{tag_version}/{path}#L{first}-L{last}"
                    assert link in links and section.find("a", href=link)
                    refs.append(
                        {"title": path, "url": link, "sha256": hashlib.sha256(code.encode()).hexdigest()}
                    )
            assert refs == info["excerpts"]
        check_epub(book, pages)
        print(book.title, "passed all three editions")
    assert len(snippets) == 65
    assert set(snippets) <= cited and len(cited) == 95
    assert cited - set(snippets) <= {"original-" + key for key in excerpts("book")}
    guides = brief.verified()
    assert len(guides) == 17
    for key in guides:
        for section in ("prompt", *brief.FILES):
            assert brief.excerpt(key, section).strip()
    assert count == 230
    early = json.loads((ROOT / "docs/first-edition.json").read_bytes())
    assert len(early["excerpts"]) == 43
    assert {
        f"https://github.com/fjellgrunn/books/blob/v0.1.0/{path}#L{first}-L{last}": hashlib.sha256(
            code.encode()
        ).hexdigest()
        for code, path, first, last in excerpts("book").values()
    } == early["excerpts"]
    for book in volumes:
        html = BeautifulSoup(
            (OUT / "html" / (book.id + ".html")).read_bytes(), "html.parser"
        )
        old = early["chapters"][book.id]
        assert len(html.select(".old")) == len(old)
        for i, page in enumerate(old, 1):
            prev = html.select_one("#chapter-" + str(i))
            assert page["title"] in prev.text and f"page {page['page']}." in prev.text
            assert prev.a["href"].endswith("/v0.1.0/" + book.name + ".pdf")
        assert len(html.select("[data-lookup]")) == int(
            book.id in {"quickstart", "overview"}
        )
        assert len(html.select("script[src='assets/lookup.js']")) == len(
            html.select("[data-lookup]")
        )
    assert len(routes()) >= 10
    for topic in routes():
        route = find(topic)
        expanded = find(topic, True)
        assert route["why"] and route["probe"] and route["reading"]
        assert route["author"] == AUTHOR and route["publisher"] == PUBLISHER
        seen = set()
        for chapter, full in zip(route["reading"], expanded["reading"], strict=True):
            assert full.pop("blocks") and full == chapter
            assert chapter["url"].endswith(
                "#task-" + str(chapter["number"])
                if chapter["number"]
                else "#introduction"
            )
            assert chapter["id"] not in seen
            seen.add(chapter["id"])
        assert len(seen) >= 2
    assert len(arts) == len(covers) == 5
    print(count, "chapters and", len(cited), "source excerpts verified")


if __name__ == "__main__":
    verify()
