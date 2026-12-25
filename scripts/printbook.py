"""Typeset the five 6-by-9-inch paperbacks. All displayed code is extracted at build time."""

import hashlib
import re
from io import BytesIO
from xml.sax.saxutils import escape

import pypdfium2
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from library import (
    ART,
    AUTHOR,
    FONTS,
    OUT,
    PUBLISHER,
    REPO,
    SERIES,
    VERSION,
    source_link,
)
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

W, H, M = 432, 648, 36
LINE = W - 2 * M
PAPER = "#fffaf0"
INK = "#182f32"
SOFT = "#47615d"
EDGE = "#cbd3c5"
WHITE = "#fff8e5"
MONO = "IBMBook"


def load_fonts():
    specs = [
        ("dm-sans.woff2", "DM", 505),
        ("dm-sans.woff2", "Strong", 730),
        ("fraunces.woff2", "Heading", 565),
        ("SourceSerif4.ttf", "Read", 408),
    ]
    cache = OUT.parent / "build"
    cache.mkdir(exist_ok=True)
    for f, name, weight in specs:
        token = hashlib.sha256(
            (FONTS / f).read_bytes() + str(weight).encode() + b"opsz14"
        ).hexdigest()[:12]
        static = cache / (name + "-" + token + ".ttf")
        if static.is_file():
            metrics.registerFont(TTFont(name, str(static)))
            continue
        font = Font(FONTS / f, recalcTimestamp=False)
        axes = {"wght": weight}
        if name == "Read":
            axes["opsz"] = 14
        instantiateVariableFont(font, axes, inplace=True, optimize=True)
        font.flavor = None
        tmp = BytesIO()
        font.save(tmp)
        static.write_bytes(tmp.getvalue())
        tmp.seek(0)
        metrics.registerFont(TTFont(name, tmp))
    metrics.registerFont(TTFont(MONO, str(FONTS / "IBMPlexMono-Regular.ttf")))


def width(text, font, size):
    return metrics.stringWidth(text, font, size)


class Press:
    def __init__(self, book):
        self.b = book
        self.path = OUT / "pdf" / (book.name + ".pdf")
        self.c = Canvas(
            str(self.path), pagesize=(W, H), pageCompression=1, invariant=1, lang="en"
        )
        self.c.setTitle(book.title + " | " + SERIES + " " + book.number)
        self.c.setAuthor(AUTHOR)
        self.c.setCreator(PUBLISHER)
        self.c.setSubject(book.subtitle + ". Published by " + PUBLISHER + ".")
        self.c.setKeywords("Fjell, " + book.area + ", " + PUBLISHER + ", " + AUTHOR)
        self.c.setViewerPreference("DisplayDocTitle", "true")
        self.live = True
        self.heights = []

    def box(self, x, top, w, h, fill, r=0):
        if self.live:
            self.c.setFillColor(HexColor(fill))
            self.c.roundRect(x, H - top - h, w, h, r, fill=1, stroke=0)

    def line(self, x, top, x2, yt, c=EDGE, weight=0.6):
        if self.live:
            self.c.setLineWidth(weight)
            self.c.setStrokeColor(HexColor(c))
            self.c.line(x, H - top, x2, H - yt)

    def text(
        self, x, y, s, font="DM", size=11, col=INK, align="left", tracking=0, maxw=None
    ):
        w = width(s, font, size) + tracking * max(0, len(s) - 1)
        if maxw and w > maxw + 0.3:
            raise AssertionError(f"text too wide {s!r} {w:.1f} > {maxw:.1f}")
        if align == "right":
            x -= w
        if align == "center":
            x -= w / 2
        if self.live:
            t = self.c.beginText(x, H - y)
            t.setFont(font, size)
            t.setCharSpace(tracking)
            t.setFillColor(HexColor(col))
            t.textOut(s)
            t.setCharSpace(0)
            self.c.drawText(t)

    def link(self, url, x, top, w, h):
        if self.live:
            bounds = (x, H - top - h, x + w, H - top)
            if url.startswith("#"):
                self.c.linkRect("", url[1:], bounds, relative=0, thickness=0)
            else:
                self.c.linkURL(url, bounds, relative=0, thickness=0)

    def paragraph(
        self, text, x, top, w, font="Read", size=12.6, lead=16.8, color=INK, dry=False
    ):
        mapped = re.sub(
            r"`([^`]+)`",
            lambda m: (
                '<font name="IBMBook" color="'
                + self.b.accent
                + '" size="'
                + str(round(size * 0.87, 2))
                + '">'
                + m[1]
                + "</font>"
            ),
            escape(text),
        )
        style = ParagraphStyle(
            "body",
            fontName=font,
            fontSize=size,
            textColor=HexColor(color),
            leading=lead,
            splitLongWords=False,
            allowWidows=False,
            allowOrphans=False,
        )
        p = Paragraph(mapped, style=style)
        _, height = p.wrap(w, H)
        if self.live and not dry:
            p.drawOn(self.c, x, H - top - height)
        return height

    def image(self, path, x, y, w, h):
        if self.live:
            # Embed by content so a checkout's absolute path cannot affect the PDF.
            self.c.drawImage(
                ImageReader(BytesIO(path.read_bytes())), x, H - y - h, w, h
            )

    def mark(self, x, top, size, contrast, detail):
        self.c.saveState()
        self.c.translate(x, H - top)
        self.c.scale(size / 120, -size / 120)
        self.c.setFillColor(HexColor(detail))
        self.c.circle(82, 31, 13, fill=1, stroke=0)
        for color, pts in [
            (
                contrast,
                [
                    (10, 77),
                    (50, 21),
                    (77, 58),
                    (88, 43),
                    (111, 77),
                    (96, 77),
                    (88, 64),
                    (77, 79),
                    (50, 42),
                    (25, 77),
                ],
            ),
            (detail, [(34, 77), (50, 54), (59, 66), (51, 77)]),
            (detail, [(26, 86), (92, 86), (82, 96), (36, 96)]),
        ]:
            self.c.setFillColor(HexColor(color))
            p = self.c.beginPath()
            p.moveTo(*pts[0])
            for pt in pts[1:]:
                p.lineTo(*pt)
            p.close()
            self.c.drawPath(p, stroke=0, fill=1)
        self.c.restoreState()

    def heading(self, key, label):
        self.c.bookmarkPage(key)
        self.c.addOutlineEntry(label, key)

    def cover(self):
        b = self.b
        self.heading("cover", b.title)
        self.box(0, 0, W, H, b.ink)
        self.mark(28, 18, 41, WHITE, b.spot)
        self.text(76, 42, "FJELL FIELD LIBRARY", "Strong", 10.7, WHITE, tracking=1.5)
        self.text(
            W - M,
            42,
            b.number + "  /  " + b.area.upper(),
            "Strong",
            10.5,
            b.spot,
            "right",
            0.85,
        )
        self.line(M, 65, W - M, 65, b.spot, 0.75)
        for i, title in enumerate(b.lines):
            size = min(63, LINE / width(title, "Heading", 1))
            self.text(
                M - 2,
                126 + i * 66,
                title,
                "Heading",
                size,
                WHITE,
                tracking=-1.8,
                maxw=LINE + 4,
            )
        w = width(b.subtitle, "DM", 14.5)
        self.text(
            M, 228, b.subtitle, "DM", min(14.5, 14.5 * LINE / w), WHITE, maxw=LINE
        )
        self.image(ART / (b.id + ".jpg"), 0, 256, W, 286)
        self.box(0, 542, W, 4, b.spot)
        self.text(M, 588, AUTHOR, "Heading", 24, WHITE, tracking=-0.5)
        self.text(
            M, 617, "SECOND EDITION     /     2026", "Strong", 9, b.spot, tracking=1.2
        )
        self.text(W - M, 615, PUBLISHER, "Strong", 15.5, WHITE, "right", -0.4)
        self.link("#contents", 0, 0, W, H)
        self.c.showPage()

    def start(self, n, anchor, title):
        self.heading(anchor, title)
        self.box(0, 0, W, H, PAPER)
        self.mark(M - 3, 19, 25, self.b.ink, self.b.accent)
        self.text(
            M + 28,
            35,
            "FJELL   /   " + self.b.area.upper(),
            "Strong",
            9.3,
            self.b.accent,
            tracking=1,
        )
        self.text(W - M, 35, self.b.title, "DM", 10.4, SOFT, "right", maxw=203)
        self.line(M, 50, W - M, 50)
        self.line(M, 602, W - M, 602)
        self.text(M, 623, "DISCURSIVE", "Strong", 8.7, self.b.accent, tracking=1.15)
        self.text(W / 2, 623, "CONTENTS", "Strong", 8.3, SOFT, "center", 1.1)
        self.link("#contents", W / 2 - 42, 607, 84, 26)
        self.text(W - M, 624, str(n), "Strong", 11.4, self.b.ink, "right")
        self.link("#cover", M, 12, 140, 33)

    def contents(self, pages):
        self.start(2, "contents", "Contents")
        self.text(M, 96, "Contents", "Heading", 34, self.b.ink, tracking=-0.85)
        h = self.paragraph(self.b.intro, M, 109, LINE, size=12.4, lead=16.1)
        y = 109 + h + 26
        items = [(p.id, p.title) for p in pages] + [
            ("sources", "Sources and further reading")
        ]
        step = min(28.5, (571 - y) / (len(items) - 1))
        assert step >= 19
        for i, (anchor, title) in enumerate(items):
            self.line(M, y - 15, W - M, y - 15)
            self.text(
                M,
                y,
                str(i + 1).zfill(2) if i < len(pages) else "+",
                "Strong",
                9,
                self.b.accent,
            )
            self.text(M + 29, y, title, "DM", 11.8, INK, maxw=LINE - 57)
            self.text(W - M, y, str(i + 3), "Strong", 10, self.b.accent, "right")
            self.link("#" + anchor, M, y - 15, LINE, step)
            y += step

        # A direct link from the contents page works in print, too.
        from reportlab.graphics import renderPDF
        from reportlab.graphics.barcode.qr import QrCodeWidget
        from reportlab.graphics.shapes import Drawing

        target = "https://getfjell.com/library/html/" + self.b.id + ".html#task-1"
        qr = QrCodeWidget(target, barWidth=84, barHeight=84, barLevel="M")
        assert y < 468, (self.b.id, y)
        self.box(M, 478, LINE, 102, "#e8efe6", 6)
        self.box(M + 9, 487, 84, 84, "#ffffff")
        self.text(
            M + 106,
            506,
            "Try it online"
            if self.b.id in {"quickstart", "overview"}
            else "Open the code",
            "Strong",
            13.3,
            self.b.ink,
        )
        self.paragraph(
            "Scan or click to change the account and see the result in your browser."
            if self.b.id in {"quickstart", "overview"}
            else "Scan or click for the commands, expected output and source files.",
            M + 106,
            516,
            228,
            "DM",
            11.65,
            15,
        )
        self.text(
            M + 106, 564, "getfjell.com/books.html", "Strong", 10.3, self.b.accent
        )
        d = Drawing(84, 84)
        d.add(qr)
        renderPDF.draw(d, self.c, M + 9, H - 571)
        self.link(target, M, 478, LINE, 102)
        self.c.showPage()

    def table(self, y, rows, scale):
        widths = (0.34, 0.66) if len(rows[0]) == 2 else (0.32, 0.34, 0.34)
        for i, row in enumerate(rows):
            font = "Strong" if i == 0 else "DM"
            col = WHITE if i == 0 else INK
            size = (10.5 if i else 10) * scale
            lead = 13.3 * scale
            height = (
                max(
                    self.paragraph(
                        t, 0, 0, w * LINE - 18, font, size, lead, col, dry=True
                    )
                    for t, w in zip(row, widths)
                )
                + 12 * scale
            )
            self.box(
                M,
                y,
                LINE,
                height,
                self.b.ink if i == 0 else ("#f1ecdb" if i % 2 else "#f9f5e9"),
            )
            x = M
            for t, w in zip(row, widths):
                self.paragraph(
                    t, x + 9, y + 6 * scale, w * LINE - 18, font, size, lead, col
                )
                x += w * LINE
            y += height
        return y

    def body(self, page, n, scale, extra):
        b = self.b
        self.text(
            M,
            76,
            f"{n - 2:02}   /   {page.section.upper()}",
            "Strong",
            9.3,
            b.accent,
            tracking=1.1,
            maxw=LINE,
        )
        size = min(31, LINE / width(page.title, "Heading", 1))
        assert size >= 20, (page.title, size)
        self.text(
            M - 1,
            111,
            page.title,
            "Heading",
            size,
            b.ink,
            tracking=-0.65,
            maxw=LINE + 3,
        )
        y = 130
        for block in page.blocks:
            kind = block[0]
            if kind == "p":
                y += self.paragraph(
                    block[1], M, y, LINE, size=12.65 * scale, lead=16.85 * scale
                )
            elif kind == "sub":
                self.text(M, y + 13, block[1], "Strong", 13.5, b.accent, maxw=LINE)
                y += 14
            elif kind == "art":
                ah = 104 * scale
                aw = ah * 758 / 502
                self.image(ART / (block[1] + ".jpg"), M, y, aw, ah)
                x = M + aw + 15
                self.text(x, y + 14, "TIP", "Strong", 8.7, b.accent, tracking=0.8)
                h = self.paragraph(
                    block[3], x, y + 23, W - x - M, "DM", 10.9 * scale, 14 * scale, SOFT
                )
                assert h + 23 <= ah + 1, (block, h)
                y += ah
            elif kind == "flow":
                steps = block[1]
                gap = 17
                w = (LINE - (len(steps) - 1) * gap) / len(steps)
                h = 57 * scale
                for i, (cap, value) in enumerate(steps):
                    x = M + i * (w + gap)
                    bg = b.ink if i == 0 else "#e4ebdf"
                    self.box(x, y, w, h, bg, 4)
                    self.text(
                        x + w / 2,
                        y + 20 * scale,
                        cap.upper(),
                        "Strong",
                        8.6 * scale,
                        b.spot if i == 0 else b.accent,
                        "center",
                        0.48,
                        maxw=w - 9,
                    )
                    size = min(12.7 * scale, (w - 11) / width(value, "Strong", 1))
                    assert size > 9, (value, size)
                    self.text(
                        x + w / 2,
                        y + 39 * scale,
                        value,
                        "Strong",
                        size,
                        WHITE if i == 0 else b.ink,
                        "center",
                        maxw=w - 9,
                    )
                    if i > 0:
                        ty = y + h / 2
                        for a, c in [(10, 0), (7, -3), (7, 3)]:
                            self.line(x - a - 4, ty + c, x - 3, ty, b.accent, 1.05)
                y += h
            elif kind == "code":
                _, txt, source, first, last, _ = block
                code = txt.splitlines()
                size = min(
                    9.85 * scale, (LINE - 25) / max(width(t, MONO, 1) for t in code)
                )
                assert size >= 8.75, (page.title, size)
                lead = size * 1.323
                h = 31 + lead * len(code)
                self.box(M, y, LINE, h, b.ink, 5)
                caption = {
                    "sh": "Terminal",
                    "json": "JSON",
                    "output": "Output",
                    "text": "Output",
                }.get(source, source)
                if first:
                    caption += f"    /    {first}-{last}"
                self.text(
                    M + 12,
                    y + 15,
                    caption,
                    "Strong",
                    8.55,
                    b.spot,
                    tracking=0.22,
                    maxw=LINE - 24,
                )
                for j, line in enumerate(code):
                    self.text(
                        M + 12,
                        y + 31 + j * lead,
                        line,
                        MONO,
                        size,
                        WHITE,
                        maxw=LINE - 22,
                    )
                if first:
                    self.link(source_link(block), M, y, LINE, h)
                y += h
            elif kind == "table":
                y = self.table(y, block[1], scale)
            elif kind == "note":
                kwargs = {
                    "font": "DM",
                    "size": 11.2 * scale,
                    "lead": 14.3 * scale,
                    "color": INK,
                }
                h = self.paragraph(block[2], 0, 0, LINE - 33, dry=True, **kwargs) + 38
                self.box(M, y, LINE, h, "#f0ecda", 2)
                self.box(M, y, 3, h, b.accent)
                self.text(
                    M + 15,
                    y + 17,
                    block[1].upper(),
                    "Strong",
                    9.15,
                    b.accent,
                    tracking=0.7,
                    maxw=LINE - 30,
                )
                self.paragraph(block[2], M + 15, y + 24, LINE - 33, **kwargs)
                y += h
            else:
                raise ValueError(kind)
            y += 10.5 * scale + extra
        return y - 10.5 * scale - extra

    def chapter(self, page, n):
        self.start(n, page.id, page.title)
        self.live = False
        for scale in (1.025, 1, 0.98, 0.96, 0.945, 0.93, 0.915, 0.90):
            end = self.body(page, n, scale, 0)
            if end <= 587:
                break
        self.live = True
        if end > 588:
            raise ValueError(f"Edit {page.title}, bottom at {end:.1f} of 588")
        extra = min(5, max(0, (572 - end) / (len(page.blocks) - 1)))
        y = self.body(page, n, scale, extra)
        self.heights.append((page.title, round(y), scale))
        self.c.showPage()

    def sources(self, n):
        self.start(n, "sources", "Sources and further reading")
        self.text(
            M,
            76,
            "NOTES   /   " + self.b.number,
            "Strong",
            9.3,
            self.b.accent,
            tracking=1.1,
        )
        self.text(
            M,
            111,
            "Sources and further reading",
            "Heading",
            25,
            self.b.ink,
            tracking=-0.7,
            maxw=LINE,
        )
        y = 133
        for label, url in self.b.links:
            self.line(M, y, W - M, y)
            self.text(M, y + 17, label, "Strong", 11.5, self.b.ink, maxw=LINE)
            self.text(
                M,
                y + 33,
                url.removeprefix("https://"),
                "DM",
                9.7,
                self.b.accent,
                maxw=LINE,
            )
            self.link(url, M, y, LINE, 44)
            y += 45
        self.line(M, y, W - M, y)
        y += 17
        blurb = f"The examples use synthetic data. Run them from the books repository at tag {VERSION}. Check its manifests and lockfiles for exact package versions. Source releases and previews require a separate adoption decision."
        y += self.paragraph(blurb, M, y, LINE, "DM", 10.85, 14.3, SOFT)
        self.text(
            M, y + 25, "github.com/fjellgrunn/books", "Strong", 11.6, self.b.accent
        )
        self.link(REPO, M, y + 7, LINE, 25)
        self.text(M, 533, self.b.title, "Heading", 18, self.b.ink, tracking=-0.45)
        self.text(M, 554, AUTHOR + "   /   Published by " + PUBLISHER, "DM", 11, INK)
        self.text(
            M,
            575,
            "Fjell Field Library   /   Second edition   /   2026",
            "DM",
            10.6,
            SOFT,
        )
        self.c.showPage()

    def produce(self, pages):
        self.cover()
        self.contents(pages)
        for n, page in enumerate(pages, 3):
            self.chapter(page, n)
        self.sources(len(pages) + 3)
        self.c.save()
        # Rasterize the finished vector cover once for EPUB and the web shelf.
        with pypdfium2.PdfDocument(str(self.path)) as doc:
            img = doc[0].render(scale=2).to_pil()
            img.save(OUT / "cover" / (self.b.id + ".jpg"), quality=90, subsampling=0)
        return self.heights
