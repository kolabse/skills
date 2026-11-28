"""Write a static HTML alias for a moved page and renamed heading."""

import argparse
from html import escape
from html.parser import HTMLParser
import os
from pathlib import Path
import posixpath
import re
import tempfile
from urllib.parse import quote


class HeadingLookup(HTMLParser):
    def __init__(self, fragment):
        super().__init__()
        self.fragment = fragment
        self.matches = []

    def handle_starttag(self, tag, attrs):
        self.matches.extend(tag for key, value in attrs if key == "id" and value == self.fragment)


def site_page(site, name):
    parts = name.split("/")
    if (not name.lower().endswith(".html")
            or any(not part or part.startswith(".") or part.endswith((" ", "."))
                   or re.fullmatch(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", part, re.I)
                   for part in parts)
            or any(char in name for char in '\\:?#<>"|*')
            or any(ord(char) < 32 for char in name)):
        raise ValueError(f"expected a site-relative .html path: {name!r}")
    page = site.joinpath(*parts)
    if page.resolve() != page:
        raise ValueError(f"page path traverses a link or does not resolve literally: {name!r}")
    return page


def alias_html(relative_url, old_id, new_id):
    fallback = escape(relative_url + "#" + quote(new_id, safe=""), quote=True)
    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Page moved</title></head>
<body>
<p>This page has moved. <a id="destination" data-old-id="{escape(old_id, quote=True)}" href="{fallback}">Continue to the moved section</a>.</p>
<script>
const link = document.getElementById("destination");
const target = new URL(link.href);
target.search = window.location.search;
let fragment;
try {{
  fragment = decodeURIComponent(window.location.hash.slice(1));
}} catch (error) {{
  // Keep malformed percent escapes in the incoming fragment verbatim.
}}
if (fragment !== link.dataset.oldId) {{
  target.hash = window.location.hash;
}}
window.location.replace(target.href);
</script>
</body>
</html>
"""


def write_alias(site, old_page, new_page, old_id, new_id):
    site = site.resolve(strict=True)
    if not site.is_dir():
        raise ValueError("site directory must be a built HTML site")
    for fragment in (old_id, new_id):
        if not fragment or any(ord(char) <= 32 for char in fragment):
            raise ValueError("expected a nonempty HTML id without spaces or control characters")

    alias = site_page(site, old_page)
    target = site_page(site, new_page)
    if alias == target:
        raise ValueError("old page and destination must be different")
    lookup = HeadingLookup(new_id)
    lookup.feed(target.read_text(encoding="utf-8"))
    lookup.close()
    if len(lookup.matches) != 1 or lookup.matches[0] not in {"h1", "h2", "h3", "h4", "h5", "h6"}:
        raise ValueError(f"{new_page}: expected one unique heading with id {new_id!r}")

    relative_url = quote(posixpath.relpath(new_page, posixpath.dirname(old_page)), safe="/")
    content = alias_html(relative_url, old_id, new_id).encode("utf-8")
    alias.parent.mkdir(parents=True, exist_ok=True)
    # Publish the complete file atomically without replacing a page from the build.
    with tempfile.TemporaryDirectory(dir=alias.parent) as staging:
        temporary = Path(staging) / "alias.html"
        temporary.write_bytes(content)
        try:
            os.link(temporary, alias)
        except FileExistsError:
            if not alias.is_file() or alias.read_bytes() != content:
                raise ValueError(f"alias path already contains different content: {old_page}") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-dir", type=Path, required=True)
    parser.add_argument("--old-page", required=True, help="old site-relative HTML filename")
    parser.add_argument("--new-page", required=True, help="destination site-relative HTML filename")
    parser.add_argument("--old-id", required=True, help="old heading id without the URL fragment marker")
    parser.add_argument("--new-id", required=True, help="destination heading id")
    args = parser.parse_args()
    try:
        write_alias(args.site_dir, args.old_page, args.new_page, args.old_id, args.new_id)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
