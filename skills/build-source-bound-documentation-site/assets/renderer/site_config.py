"""Select committed documentation and resolve source links for one build."""
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent


def git(*args, root=ROOT):
    return subprocess.check_output(["git", "-C", str(root), *args])


def relative_path(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Expected a nonempty relative path")
    path = PurePosixPath(value)
    if (path.is_absolute() or str(path) != value or "\\" in value or ":" in value
            or any(part.startswith(".") for part in path.parts)
            or path == PurePosixPath(".") or any(ord(ch) < 32 for ch in value)):
        raise ValueError(f"Unsafe relative path: {value!r}")
    return value


def read_config():
    config = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
    if config["version"] != 1 or config["audience"] not in {"public", "private"}:
        raise ValueError("Unsupported documentation configuration")
    relative_path(config["docs_root"])
    for field in ("source_url", "pages_url"):
        if config.get(field):
            url = urlsplit(config[field])
            if (url.scheme != "https" or not url.hostname or url.username or url.password
                    or url.query or url.fragment):
                raise ValueError(f"Expected an HTTPS URL for {field}")
    return config


def tracked_files(revision, root=ROOT):
    entries = {}
    for record in git("ls-tree", "-rz", "--full-tree", revision, root=root).split(b"\0"):
        if record:
            metadata, name = record.split(b"\t", 1)
            mode, _, oid = metadata.decode("ascii").split()
            entries[name.decode("utf-8")] = (mode, oid)
    return entries


def select_documents(config, tracked):
    prefix = relative_path(config["docs_root"]) + "/"
    eligible = {}
    for path, (mode, oid) in tracked.items():
        if not path.startswith(prefix) or not path.endswith(".md"):
            continue
        name = path[len(prefix):]
        if mode in {"100644", "100755"} and not any(p.startswith(".") for p in name.split("/")):
            eligible[relative_path(name)] = oid
    if config["audience"] == "public":
        names = config.get("public_paths")
        if not isinstance(names, list) or not names:
            raise ValueError("Public output requires an explicit list of approved Markdown files")
        if any(relative_path(name) not in eligible for name in names):
            raise ValueError("A public document is missing or is not a tracked regular Markdown file")
        eligible = {name: eligible[name] for name in names}
    if not {"index.md", "README.md"}.intersection(eligible):
        raise ValueError("Select a root index.md or README.md for the site home page")
    destinations = set()
    for name in eligible:
        path = PurePosixPath(name)
        output = path.with_name("index.html") if path.name == "README.md" else path.with_suffix(".html")
        if output in destinations:
            raise ValueError(f"Multiple documents generate {output}")
        destinations.add(output)
    return eligible


def source_href(config, revision, relative, kind="blob"):
    base = config.get("source_url")
    if not base:
        return None
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision):
        raise ValueError("Invalid source commit")
    return f"{base.rstrip('/')}/{kind}/{revision}/{quote(relative, safe='/')}"


def resolve_link(config, revision, tracked, selected, page, target):
    url = urlsplit(target)
    if url.scheme or url.netloc:
        if url.scheme.lower() not in {"https", "http", "mailto", "tel"}:
            raise ValueError("Unsupported document URL scheme")
        return target
    if not url.path:
        return target
    path = unquote(url.path)
    if "\\" in path or path.startswith("/"):
        raise ValueError("Use a document-relative link")
    relative = posixpath.normpath(posixpath.join(config["docs_root"], posixpath.dirname(page), path))
    relative_path(relative)
    prefix = config["docs_root"] + "/"
    if relative.startswith(prefix) and relative.endswith(".md"):
        if relative[len(prefix):] not in selected:
            raise ValueError(f"Document links to a page outside the selected audience: {target}")
        return target
    if relative == config["docs_root"] or relative.startswith(prefix):
        directory = "" if relative == config["docs_root"] else relative[len(prefix):] + "/"
        for homepage in ("index.md", "README.md"):
            index = directory + homepage
            if index in selected:
                destination = posixpath.relpath(index, posixpath.dirname(page) or ".")
                return url._replace(path=quote(destination, safe="/")).geturl()
    allowed = config.get("source_paths", [])
    if relative not in allowed or any(
        part.lower() in {"secrets", "terraform.tfstate", "terraform.tfstate.backup"}
        or part.lower().endswith((".tfvars", ".tfstate", ".pem", ".key", ".env"))
        for part in relative.split("/")
    ):
        raise ValueError(f"Source path has not been approved: {target}")
    if relative in tracked and tracked[relative][0] in {"100644", "100755"}:
        kind = "blob"
    elif any(name.startswith(relative + "/") for name in tracked):
        kind = "tree"
    else:
        raise ValueError(f"Source path is not a tracked regular file or directory: {target}")
    href = source_href(config, revision, relative, kind)
    if not href:
        raise ValueError("Approved source links require a configured source_url")
    return href + ("?" + url.query if url.query else "") + ("#" + url.fragment if url.fragment else "")
