"""Build all editions from the same manuscripts and marked source lines."""

from digital import make_assets, reading_list, render_epub, render_web
from library import OUT, chapters, volumes
from printbook import Press, load_fonts


def build():
    for folder in ["pdf", "cover", "epub", "html"]:
        (OUT / folder).mkdir(exist_ok=True, parents=True)
    make_assets()
    load_fonts()
    for volume in volumes:
        pages = chapters(volume)
        Press(volume).produce(pages)
        render_web(volume, pages)
        render_epub(volume, pages)
        print(volume.title, len(pages), "chapters", len(pages) + 4, "print pages")
    reading_list()


if __name__ == "__main__":
    build()
