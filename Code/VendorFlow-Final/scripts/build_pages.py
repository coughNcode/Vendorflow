"""Stage the academic archive and check links in the Pages entry point."""

import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.targets.append(value)


def build(destination):
    root = Path(__file__).resolve().parents[1]
    destination.mkdir(parents=True, exist_ok=False)
    for name in ("docs", "project-report-final"):
        shutil.copytree(root / name, destination / name)
    entry = destination / "docs" / "index.html"
    links = Links()
    links.feed(entry.read_text(encoding="utf-8"))
    for target in links.targets:
        url = urlsplit(target)
        if url.netloc or url.scheme or not url.path:
            continue
        actual = (entry.parent / unquote(url.path)).resolve()
        if not actual.is_relative_to(destination.resolve()) or not actual.is_file():
            raise ValueError(f"Unresolved Pages document: {target}")
    (destination / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>VendorFlow documentation</title>'
        '<meta http-equiv="refresh" content="0; url=./docs/">'
        '<a href="./docs/">Open the VendorFlow documentation</a></html>',
        encoding="utf-8",
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
