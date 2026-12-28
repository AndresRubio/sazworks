"""Check the built site: HTML, local links and anchors, domain, EN/ES parity."""

import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE_URL = "https://sazworks.com/"
LANGUAGE_PAIRS = [
    ("index.html", "es/index.html"),
    ("legal/index.html", "es/legal/index.html"),
]
VOID = set("area base br col embed hr img input link meta source track wbr".split())


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.errors, self.outline = set(), [], [], []
        self.open_tags, self.json_ld = [], None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()
        self.errors += [f"<{tag}> is never closed" for tag in self.open_tags]

    def handle_starttag(self, tag, attrs):
        self._record(tag, dict(attrs))
        if tag not in VOID:
            self.open_tags.append(tag)

    def handle_startendtag(self, tag, attrs):
        self._record(tag, dict(attrs))

    def handle_endtag(self, tag):
        if not self.open_tags or self.open_tags[-1] != tag:
            self.errors.append(f"line {self.getpos()[0]}: unexpected </{tag}>")
            return
        self.open_tags.pop()
        if tag == "script" and self.json_ld is not None:
            self._read_json_ld()

    def handle_data(self, data):
        if self.json_ld is not None:
            self.json_ld += data

    def _record(self, tag, attrs):
        # <meta> is left out of the outline: og:locale exists only in Spanish.
        if tag != "meta":
            self.outline.append((tag, attrs.get("id"), attrs.get("class")))
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.errors.append(f"duplicate id '{attrs['id']}'")
            self.ids.add(attrs["id"])
        self.links += [attrs[name] for name in ("href", "src") if name in attrs]
        self.links += [part.split()[0] for part in attrs.get("srcset", "").split(",") if part.strip()]
        if attrs.get("content", "").startswith(SITE_URL):
            self.links.append(attrs["content"])
        if attrs.get("type") == "application/ld+json":
            self.json_ld = ""

    def _read_json_ld(self):
        try:
            data = json.loads(self.json_ld)
        except ValueError as error:
            self.errors.append(f"JSON-LD does not parse: {error}")
        else:
            self.links += [url for url in strings(data) if url.startswith(SITE_URL)]
        self.json_ld = None


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from strings(item)


def link_error(root, source, link, pages):
    if link.startswith(SITE_URL):
        base, link = root, link[len(SITE_URL):] or "./"
    else:
        base = source.parent
    url = urlsplit(link)
    if url.scheme or url.netloc:
        return None
    if url.path.startswith("/"):
        return f"root-absolute link '{link}' breaks under a project path"
    target = (base / unquote(url.path)).resolve() if url.path else source
    if target.is_dir():
        target = target / "index.html"
    if not target.is_relative_to(root) or not target.is_file():
        return f"'{link}' points at a file that is not published"
    if url.fragment and target in pages and url.fragment not in pages[target].ids:
        return f"'{link}' points at a missing anchor"
    return None


def check(root):
    pages = {path: Page(path) for path in sorted(root.rglob("*.html"))}
    errors = []
    for path, page in pages.items():
        found = page.errors + [link_error(root, path, link, pages) for link in page.links]
        errors += [f"{path.relative_to(root)}: {error}" for error in found if error]
    for path in sorted(root.rglob("*.css")):
        for link in re.findall(r"url\(\s*['\"]?([^'\")]+)", path.read_text(encoding="utf-8")):
            error = link_error(root, path, link, pages)
            if error:
                errors.append(f"{path.relative_to(root)}: {error}")
    for path in sorted(root.rglob("*")):
        if path.suffix in (".html", ".svg", ".css", ".js"):
            text = path.read_text(encoding="utf-8")
            for domain in sorted(set(re.findall(r"\bsazworks\.(?:ai|io|es|net|org|dev)\b", text, re.I))):
                errors.append(f"{path.relative_to(root)}: wrong domain '{domain}'")
        if path.suffix == ".svg":
            try:
                ET.parse(path)
            except ET.ParseError as error:
                errors.append(f"{path.relative_to(root)}: does not parse: {error}")
    for english, spanish in LANGUAGE_PAIRS:
        first, second = pages.get(root / english), pages.get(root / spanish)
        if not first or not second:
            errors.append(f"{english} and {spanish} must both exist")
        elif first.outline != second.outline:
            errors.append(f"{english} and {spanish} differ in structure (tags, ids or classes)")
    return len(pages), errors


def main():
    pages, errors = check(Path(sys.argv[1]).resolve())
    for error in errors:
        print(error)
    print(f"site: {pages} pages, {len(errors)} problems")
    return 1 if errors or not pages else 0


if __name__ == "__main__":
    sys.exit(main())
