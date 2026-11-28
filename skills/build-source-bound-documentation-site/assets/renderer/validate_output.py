"""Inspect the complete rendered tree and check local links and anchors."""
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.ids.add(attrs["name"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append(attrs[key])


def validate_output(output):
    output = Path(output).resolve()
    files = []
    pages = {}
    extensions = {".html", ".js", ".css", ".svg", ".png", ".ico", ".woff", ".woff2", ".ttf", ".xml"}
    special_files = {"search/search_index.json", "sitemap.xml.gz"}
    for path in sorted(output.rglob("*")):
        relative = path.relative_to(output)
        if path.is_symlink() or any(part.startswith(".") for part in relative.parts):
            raise ValueError(f"Forbidden output path: {relative}")
        if path.is_dir():
            continue
        if not path.is_file() or (path.suffix not in extensions and relative.as_posix() not in special_files):
            raise ValueError(f"Forbidden output type: {relative}")
        files.append(path)
        if path.suffix in {".html", ".json", ".js", ".css", ".xml", ".svg"}:
            text = path.read_text(encoding="utf-8")
            if re.search(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|glpat-[A-Za-z0-9_-]{20,}|AKIA[A-Z0-9]{16}", text):
                raise ValueError(f"Potential secret in output: {relative}")
            if path.suffix == ".html":
                page = Page()
                page.feed(text)
                pages[path] = page
    if output / "index.html" not in pages:
        raise ValueError("No rendered index.html")
    known = set(files)
    for path, page in pages.items():
        for target in page.links:
            url = urlsplit(target)
            if url.scheme or url.netloc:
                if url.scheme not in {"https", "http", "mailto", "tel"}:
                    raise ValueError("Unsupported output URL scheme")
                continue
            destination = path
            if url.path:
                parent = output if url.path.startswith("/") else path.parent
                destination = (parent / unquote(url.path).lstrip("/")).resolve()
                if destination / "index.html" in known:
                    destination /= "index.html"
            if destination not in known:
                raise ValueError(f"Broken output link in {path.relative_to(output)}: {target}")
            if url.fragment and destination in pages and unquote(url.fragment) not in pages[destination].ids:
                raise ValueError(f"Broken output anchor in {path.relative_to(output)}: {target}")
    return files
