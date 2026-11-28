"""Bind each published page to its selected Git source and commit."""
import os
import re
import sys
from pathlib import Path

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from site_config import git, read_config, resolve_link, select_documents, source_href, tracked_files

state = {}


class SourceLinks(Treeprocessor):
    def run(self, root):
        for element in root.iter():
            attribute = {"a": "href", "img": "src"}.get(element.tag)
            if attribute and element.get(attribute):
                element.set(attribute, resolve_link(
                    state["config"], state["revision"], state["tracked"], state["selected"],
                    state["page"], element.get(attribute),
                ))


class SourceLinkExtension(Extension):
    def extendMarkdown(self, md):
        # Resolve parsed destinations after Markdown inline processing and before
        # MkDocs converts selected .md links to the URL of the generated page.
        md.treeprocessors.register(SourceLinks(md), "source_links", 15)


def on_config(config):
    settings = read_config()
    revision = os.environ["DOCS_SITE_REVISION"]
    tracked = tracked_files(revision)
    state.clear()
    state.update(config=settings, revision=revision, tracked=tracked,
                 selected=select_documents(settings, tracked))
    config.markdown_extensions.append(SourceLinkExtension())
    config.site_name = settings["site_title"]
    if settings.get("pages_url"):
        config.site_url = settings["pages_url"].rstrip("/") + "/"
    return config


def on_page_markdown(markdown, page, config, files):
    state["page"] = page.file.src_uri


def on_page_content(html, page, config, files):
    # Preserve headings used by incoming anchors when moving the title to the header.
    first = re.match(r'^<h1\b[^>]*id="([^"]+)"', html)
    page.meta["title_anchor"] = first.group(1) if first else "page-title"
    return re.sub(r"^<h1\b[^>]*>.*?</h1>\s*", "", html, count=1, flags=re.S)


def on_page_context(context, page, config, nav):
    settings = state["config"]
    relative = settings["docs_root"] + "/" + page.file.src_uri
    revision = state["revision"]
    context.update(
        revision=revision,
        updated=git("log", "-1", "--format=%cs", revision, "--",
                    ":(literal)" + relative).decode("ascii").strip(),
        source_url=source_href(settings, revision, relative),
        audience=settings["audience"],
    )
    return context
