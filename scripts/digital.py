"""Produce the network-independent web reader and the reflowable EPUB 3 editions."""

import hashlib
import json
import re
import shutil
import uuid
from datetime import date
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from library import (
    ART,
    AUTHOR,
    DATE,
    EDITION,
    EDITION_NAME,
    FIRST_VERSION,
    FONTS,
    GUIDE,
    OUT,
    PUBLISHER,
    REPO,
    RIGHTS,
    ROOT,
    SERIES,
    VERSION,
    chapters,
    source_link,
    volumes,
)

READER = ROOT / "assets" / "reader"
WEB = OUT / "html"
LABELS = {
    "text": "Example",
    "output": "Output",
    "sh": "Terminal",
    "sh-rust": "Rust terminal",
    "sh-python": "Python terminal",
    "json": "JSON",
    "sql": "SQL",
}


def quote(s):
    return escape(str(s), quote=False)


def anchor(target, label):
    return f'<a href="{escape(target)}">{quote(label)}</a>'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def identifier(book):
    return uuid.uuid5(uuid.NAMESPACE_URL, REPO + "/" + VERSION + "/" + book.id).urn


def format_text(s, pages, epub):
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", quote(s))

    def link(m):
        page = pages[int(m[1]) - 4]
        return anchor(page.id + ".xhtml" if epub else "#" + page.id, page.title)

    return re.sub(r"\b[Pp]age ([4-7])\b", link, text).replace(
        "Continue on <a", "Continue with <a"
    )


def render_block(b, pages, epub):
    def inline(s):
        return format_text(s, pages, epub)

    kind, *values = b
    if kind == "p":
        return f"<p>{inline(values[0])}</p>"
    if kind == "sub":
        level = "h2" if epub else "h3"
        return f"<{level}>{inline(values[0])}</{level}>"
    if kind == "code":
        code, path, first, last, _ = values
        caption = LABELS.get(path)
        if first:
            caption = anchor(source_link(b), f"{path} · L{first}–{last}")
        assert caption
        return f'<figure class="listing"><figcaption>{caption}</figcaption><pre><code>{quote(code)}</code></pre></figure>'
    if kind == "note":
        title, body = values
        attr = (
            ' data-prompt=""'
            if not epub
            and re.search(
                r"agent|paste|prompt|claude|chatgpt|brief|fresh chat",
                title,
                re.IGNORECASE,
            )
            else ""
        )
        return f'<div class="note"{attr}><strong>{inline(title)}</strong><p>{inline(body)}</p></div>'
    if kind == "art":
        name, alt, caption = values
        img = f"assets/{name}.jpg"
        dims = "" if epub else ' width="758" height="502" loading="lazy"'
        return f'<figure class="scene"><img src="{img}" alt="{escape(alt)}"{dims}/><figcaption>{inline(caption)}</figcaption></figure>'
    if kind == "flow":
        steps = "".join(
            f"<li><small>{inline(k)}</small> <strong>{inline(v)}</strong></li>"
            for k, v in values[0]
        )
        return f'<ol class="path">{steps}</ol>'
    if kind == "table":
        header, *rows = values[0]
        titles = "".join(f'<th scope="col">{inline(cell)}</th>' for cell in header)
        body = "".join(
            '<tr><th scope="row">'
            + inline(row[0])
            + "</th>"
            + "".join(f"<td>{inline(x)}</td>" for x in row[1:])
            + "</tr>"
            for row in rows
        )
        return f"<table><thead><tr>{titles}</tr></thead><tbody>{body}</tbody></table>"
    raise ValueError(kind)


def sources(book):
    entries = "".join(f"<li>{anchor(url, label)}</li>" for label, url in book.links)
    entries += (
        "<li>"
        + anchor(
            "https://github.com/fjellgrunn/agent-guides",
            "Component API and verification guides",
        )
        + "</li>"
    )
    repo = anchor(REPO + "/tree/" + VERSION, "books repository at " + VERSION)
    return f"""<p>All examples use synthetic data. Use the {repo} for the manuscripts, runnable examples and lockfiles. Listings cite the tagged versions of the unchanged examples.</p>
<ul class="links">{entries}</ul>
<p class="credit">{quote(AUTHOR)} · Published by {PUBLISHER} · {EDITION_NAME} · {DATE}</p>
<p>{RIGHTS}</p>"""


def make_assets():
    dest = WEB / "assets"
    dest.mkdir(exist_ok=True, parents=True)
    for name in [
        "reader.css",
        "reader.js",
        "fjell.svg",
        "lookup.js",
        "schema-license.txt",
    ]:
        shutil.copyfile(READER / name, dest / name)
    for name in [
        "dm-sans.woff2",
        "fraunces.woff2",
        "OFL.txt",
        "Fraunces-OFL.txt",
        "Source-OFL.txt",
        "IBM-OFL.txt",
    ]:
        shutil.copyfile(FONTS / name, dest / name)
    # Only change the font container. The variable serif and mono cuts retain the supplied names.
    from fontTools.ttLib import TTFont

    for name in ["IBMPlexMono-Regular", "SourceSerif4"]:
        font = TTFont(FONTS / f"{name}.ttf", recalcTimestamp=False)
        font.flavor = "woff2"
        font.save(dest / f"{name}.woff2")
    inks = "\n".join(
        f".{b.id} {{ --ink:{b.ink}; --accent:{b.accent}; --spot:{b.spot}; }}"
        for b in volumes
    )
    (dest / "reader.css").write_text(inks + "\n" + (READER / "reader.css").read_text())


def render_web(book, pages):
    toc = []
    content = []
    for i, p in enumerate(pages):
        toc.append(
            f'<li><a href="#{p.id}"><span>{str(i).zfill(2) if i else "i"}</span> {quote(p.title)}</a></li>'
        )
        body = "\n".join(render_block(b, pages, False) for b in p.blocks)
        if p.id == "task-1" and book.id in {"overview", "quickstart"}:
            demo = (READER / "lookup.html").read_text()
            if book.id == "quickstart":
                demo += (
                    '<nav aria-label="Run the example" class="languages">'
                    '<a href="#task-2">Node.js</a><a href="#task-3">Python</a>'
                    '<a href="#task-4">Rust</a></nav>'
                )
            body = body.replace("</p>", "</p>\n" + demo, 1)
        for b in p.blocks:
            if b[0] == "art":
                shutil.copyfile(ART / f"{b[1]}.jpg", WEB / "assets" / f"{b[1]}.jpg")
        content.append(f'''<section id="{p.id}" aria-labelledby="title-{i}" tabindex="-1">
<p class="kicker">{(str(i).zfill(2) + " / ") if i else ""}{quote(p.section)}</p>
<h2 id="title-{i}">{quote(p.title)}</h2>
{body}
<a class="return" href="#contents">Back to contents ↑</a></section>''')
    toc.append(
        '<li><a href="#sources"><span>+</span> Sources and further reading</a></li>'
    )
    other = "".join(
        f'<a href="{v.id}.html"><img width="120" height="180" loading="lazy" alt="" src="../cover/{v.id}.jpg?v={EDITION}"/><span>{quote(v.area)}</span>{quote(v.title)}</a>'
        for v in volumes
        if v != book
    )
    old = json.loads((ROOT / "docs/first-edition.json").read_bytes())["chapters"][
        book.id
    ]
    archive = "".join(
        f'<div class="old" id="chapter-{i}"><p>First edition · {quote(row["title"])} · page {row["page"]}. <a href="{REPO}/releases/download/{FIRST_VERSION}/{book.name}.pdf">Download the original PDF</a> or <a href="#task-1">start the new edition</a>.</p></div>'
        for i, row in enumerate(old, 1)
    )
    demo = book.id in {"overview", "quickstart"}
    script = '<script defer src="assets/lookup.js"></script>' if demo else ""
    path = GUIDE + "library/html/" + book.id + ".html"
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>{quote(book.title)} · {SERIES} · {PUBLISHER}</title>
<meta name="description" content="{escape(book.intro)}"/>
<meta name="author" content="{escape(AUTHOR)}"/>
<meta name="publisher" content="{PUBLISHER}"/>
<meta name="dcterms.identifier" content="{identifier(book)}"/>
<meta name="dcterms.issued" content="{DATE}"/>
<meta name="dcterms.rights" content="{escape(RIGHTS)}"/>
<link rel="canonical" href="{path}"/>
<meta property="og:title" content="{escape(book.title)}"/>
<meta property="og:description" content="{escape(book.subtitle)}"/>
<meta property="og:type" content="book"/>
<meta property="og:url" content="{path}"/>
<meta property="og:image" content="{GUIDE}library/cover/{book.id}.jpg"/>
<link rel="icon" type="image/svg+xml" href="assets/fjell.svg"/>
<link rel="stylesheet" href="assets/reader.css?v={EDITION}"/>
<script defer src="assets/reader.js"></script>{script}
</head>
<body class="{book.id}" id="top">
<a href="#introduction" class="skip">Skip to introduction</a>
<header class="mast"><div class="frame">
<a class="brand" href="{GUIDE}"><img src="assets/fjell.svg" width="38" height="38" alt=""/>Fjell</a>
<a class="back" href="{GUIDE}books.html">All books</a>
<a class="source" href="{REPO}/tree/{VERSION}">Code examples</a>
</div></header>
<main>
{archive}
<div class="front"><div class="frame">
<img class="cover" fetchpriority="high" width="864" height="1296" alt="" src="../cover/{book.id}.jpg?v={EDITION}"/>
<div class="title"><p class="kicker">{SERIES} <span>/</span> {book.number} <span>/</span> {quote(book.area)}</p>
<h1>{quote(book.title)}</h1>
<p class="subtitle">{quote(book.subtitle)}</p>
<p class="author">By <strong>{quote(AUTHOR)}</strong> · Published by <strong>{PUBLISHER}</strong> · {EDITION_NAME}</p>
<div class="actions"><a class="read" href="#introduction">Start reading ↓</a>
<a class="example" href="#task-1">First example ↓</a>
<a href="../pdf/{book.name}.pdf?v={EDITION}" download="">PDF ↓</a>
<a href="../epub/{book.name}.epub?v={EDITION}" download="">EPUB ↓</a></div></div></div></div>
<div class="frame spread">
<nav id="contents" aria-labelledby="toc-label">
<h2 id="toc-label">Contents</h2>
<a class="quick" href="#introduction">Read introduction ↓</a>
<ol>{"".join(toc)}</ol>
<a href="#top" class="up">Back to cover ↑</a>
</nav>
<article aria-label="{escape(book.title)}">

{chr(10).join(content)}
<section id="sources" tabindex="-1"><p class="kicker">Notes / {book.number}</p>
<h2>Sources and further reading</h2>{sources(book)}
<a class="return" href="#contents">Back to contents ↑</a></section>
</article></div>
<nav aria-label="Other volumes" class="frame more"><h2>More from the Field Library</h2>
<div>{other}</div></nav>
</main>
<footer><div class="frame"><strong>{PUBLISHER}</strong><a href="#top">Back to cover ↑</a></div></footer>
<div class="meter" aria-hidden="true"></div>
<div id="notice" aria-live="polite" role="status"></div>
</body></html>'''
    (WEB / f"{book.id}.html").write_text(html + "\n")


def xhtml(title, body):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">
<head><title>{quote(title)}</title><link rel="stylesheet" type="text/css" href="book.css"/></head>
<body>{body}</body>
</html>"""


def put(z, path, source, method=ZIP_DEFLATED):
    data = source if isinstance(source, bytes) else source.encode()
    issued = date.fromisoformat(DATE)
    item = ZipInfo(path, (issued.year, issued.month, issued.day, 0, 0, 0))
    item.create_system = 3
    item.external_attr = 0o100644 << 16
    z.writestr(item, data, compress_type=method, compresslevel=9)


def render_epub(book, pages):
    path = OUT / "epub" / (book.name + ".epub")
    path.parent.mkdir(exist_ok=True, parents=True)
    images = sorted({b[1] for p in pages for b in p.blocks if b[0] == "art"})
    cover = f'''<section epub:type="cover" class="cover"><img src="cover.jpg" alt="{escape(book.title)}. {escape(AUTHOR)}. Published by {PUBLISHER}."/></section>'''
    title = f"""<section epub:type="titlepage"><p class="over">{SERIES} / {book.number} / {quote(book.area)}</p>
<h1>{quote(book.title)}</h1><p class="subtitle">{quote(book.subtitle)}</p>
<p>By {quote(AUTHOR)}</p>
<p>{EDITION_NAME} · Published by {PUBLISHER} · {DATE}</p>
<p>{quote(book.intro)}</p></section>"""
    entries = [(p.id + ".xhtml", p.title) for p in pages] + [
        ("sources.xhtml", "Sources and further reading")
    ]
    toc = "".join("<li>" + anchor(url, label) + "</li>" for url, label in entries)
    nav = f"""<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>{toc}</ol></nav>
<nav epub:type="landmarks" hidden="hidden"><h2>Reading order</h2><ol>
<li><a epub:type="cover" href="cover.xhtml">Cover</a></li>
<li><a epub:type="toc" href="nav.xhtml">Contents</a></li>
<li><a epub:type="bodymatter" href="introduction.xhtml">Start reading</a></li>
</ol></nav>"""
    spine = [
        ("cover", "Cover", cover),
        ("title", book.title, title),
        ("nav", "Contents", nav),
    ]
    for i, p in enumerate(pages):
        body = "\n".join(render_block(b, pages, True) for b in p.blocks)
        chapter = f"""<section epub:type="chapter"><p class="over">{(str(i).zfill(2) + " / ") if i else ""}{quote(p.section)}</p>
<h1>{quote(p.title)}</h1>
{body}</section>"""
        spine.append((p.id, p.title, chapter))
    spine.append(
        (
            "sources",
            "Sources and further reading",
            '<section epub:type="bibliography"><h1>Sources and further reading</h1>'
            + sources(book)
            + "</section>",
        )
    )
    mp = []
    for key, _, _ in spine:
        prop = ' properties="nav"' if key == "nav" else ""
        mp.append(
            f'<item id="{key}" href="{key}.xhtml" media-type="application/xhtml+xml"{prop}/>'
        )
    for img in images:
        mp.append(
            f'<item id="art-{img}" href="assets/{img}.jpg" media-type="image/jpeg"/>'
        )
    items = "".join(f'<itemref idref="{key}"/>' for key, _, _ in spine)
    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="uid">{identifier(book)}</dc:identifier>
<dc:title>{quote(book.title)}</dc:title>
<dc:language>en</dc:language>
<dc:creator id="writer">{quote(AUTHOR)}</dc:creator>
<meta refines="#writer" property="role" scheme="marc:relators">aut</meta>
<meta refines="#writer" property="file-as">O'Brien, Timothy</meta>
<dc:publisher>{PUBLISHER}</dc:publisher>
<dc:description>{quote(book.intro)}</dc:description>
<dc:subject>Fjell · {quote(book.area)}</dc:subject>
<dc:date>{DATE}</dc:date>
<dc:rights>{RIGHTS}</dc:rights>
<meta property="dcterms:modified">{DATE}T00:00:00Z</meta>
<meta property="belongs-to-collection" id="s">{SERIES}</meta>
<meta refines="#s" property="collection-type">series</meta>
<meta refines="#s" property="group-position">{int(book.number)}</meta>
<meta property="schema:accessMode">textual</meta>
<meta property="schema:accessMode">visual</meta>
<meta property="schema:accessModeSufficient">textual</meta>
<meta property="schema:accessibilityFeature">tableOfContents</meta>
<meta property="schema:accessibilityFeature">readingOrder</meta>
<meta property="schema:accessibilityFeature">alternativeText</meta>
<meta property="schema:accessibilityFeature">structuralNavigation</meta>
<meta property="schema:accessibilityHazard">none</meta>
<meta property="schema:accessibilitySummary">Reflowable text with a linked contents list. Code samples, diagrams and tables are text. Illustrations have descriptions.</meta>
</metadata>
<manifest>
<item id="css" href="book.css" media-type="text/css"/>
<item id="jacket" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>
{chr(10).join(mp)}
</manifest>
<spine>{items}</spine>
</package>"""
    with ZipFile(path, "w") as z:
        put(z, "mimetype", "application/epub+zip", ZIP_STORED)
        put(
            z,
            "META-INF/container.xml",
            """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles>
</container>""",
        )
        put(z, "EPUB/package.opf", opf)
        css = (
            (READER / "book.css")
            .read_text()
            .replace("INK", book.ink)
            .replace("ACCENT", book.accent)
        )
        put(z, "EPUB/book.css", css)
        put(
            z,
            "EPUB/cover.jpg",
            (OUT / "cover" / (book.id + ".jpg")).read_bytes(),
            ZIP_STORED,
        )
        for img in images:
            put(
                z,
                f"EPUB/assets/{img}.jpg",
                (ART / f"{img}.jpg").read_bytes(),
                ZIP_STORED,
            )
        for key, page_title, body in spine:
            put(z, "EPUB/" + key + ".xhtml", xhtml(page_title, body))


def reading_list():
    entries = []
    for book in volumes:
        pages = chapters(book)
        base = f"html/{book.id}.html"
        sections = []
        for i, p in enumerate(pages):
            links = [
                {"title": b[2], "url": source_link(b), "sha256": sha(b[1].encode())}
                for b in p.blocks
                if b[0] == "code" and b[3]
            ]
            sections.append(
                {
                    "number": i,
                    "title": p.title,
                    "part": p.section,
                    "href": base + "#" + p.id,
                    "page": i + 4,
                    "excerpts": links,
                }
            )
        files = {}
        for f in [
            base,
            f"pdf/{book.name}.pdf",
            f"epub/{book.name}.epub",
            f"cover/{book.id}.jpg",
        ]:
            data = (OUT / f).read_bytes()
            files[Path(f).suffix[1:]] = {
                "href": f,
                "bytes": len(data),
                "sha256": sha(data),
            }
        entries.append(
            {
                "id": book.id,
                "identifier": identifier(book),
                "title": book.title,
                "number": book.number,
                "focus": book.area,
                "subtitle": book.subtitle,
                "summary": book.intro,
                "pages": len(pages) + 4,
                "files": files,
                "chapters": sections,
            }
        )
    catalog = {
        "series": SERIES,
        "author": AUTHOR,
        "publisher": PUBLISHER,
        "edition": EDITION,
        "language": "en",
        "published": DATE,
        "source": REPO + "/tree/" + VERSION,
        "volumes": entries,
    }
    (OUT / "catalog.json").write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    )
    hashes = [
        sha(p.read_bytes()) + "  " + p.name
        for f in ("epub", "pdf")
        for p in sorted((OUT / f).glob("fjell-*"))
    ]
    (OUT / "SHA256SUMS").write_text("\n".join(hashes) + "\n")
