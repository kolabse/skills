"""Install a source-bound documentation site in an existing Git project."""

import argparse
import json
import re
import stat
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ASSETS = Path(__file__).resolve().parents[1] / "assets"
SITE = Path(".docs-site")
WORKFLOW = Path(".github/workflows/documentation-site.yml")


def command_line():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="consumer Git root")
    parser.add_argument("--docs-root", default="docs", help="project-relative Markdown directory")
    parser.add_argument("--site-title", default="Documentation")
    parser.add_argument("--branch", default="main", help="source branch for the workflow")
    parser.add_argument("--source-url", help="HTTPS GitHub repository URL for source links")
    parser.add_argument("--source-path", action="append", default=[], help="approved project-relative file")
    parser.add_argument("--public-path", action="append", default=[], help="approved docs-relative Markdown file")
    parser.add_argument("--enable-pages", action="store_true", help="add a public Pages publication job")
    parser.add_argument("--pages-repo", "--site-repository", help="dedicated GitHub Pages OWNER/REPO")
    parser.add_argument("--pages-url", help="public HTTPS URL, defaults to the target's GitHub Pages URL")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="create missing files")
    mode.add_argument("--check", action="store_true", help="check all expected files and settings")
    mode.add_argument("--dry-run", action="store_true", help="show missing files (default)")
    return parser.parse_args()


def reject_link(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Link or reparse point in installation path: {path}")


def checked_path(root, relative):
    path = root
    for component in relative.parts:
        path /= component
        reject_link(path)
    return path


def relative_path(value):
    # Use one spelling on Windows, in Git, and in Actions path filters.
    if any(ord(char) < 32 or char in '<>:"\\|?*' for char in value):
        raise ValueError(f"Invalid relative path: {value!r}")
    for part in value.split("/"):
        if (not part or part in (".", "..") or part.endswith((" ", "."))
                or part.casefold() == ".git" or re.fullmatch(
                    r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part, re.I
                )):
            raise ValueError(f"Invalid relative path: {value!r}")
    return Path(value)


def https_url(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or parsed.query or parsed.fragment
            or re.search(r"[\s\\$<>'\"{}]", value) or any(ord(c) < 32 for c in value)):
        raise ValueError("Site and source URLs must be credential-free absolute HTTPS URLs")
    return value.rstrip("/")


def github_repository(remote_url):
    match = re.fullmatch(r"(?:[^/@]+@)?github\.com:(.+)", remote_url, re.I)
    if match:
        path = match[1]
    else:
        parsed = urlsplit(remote_url)
        if (parsed.hostname or "").lower() != "github.com":
            return None
        path = parsed.path
    return path.strip("/").removesuffix(".git").casefold()


def git(project, *args):
    return subprocess.run(["git", "-C", str(project), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False)


def pages_url(args, project, source_url):
    url = https_url(args.pages_url) + "/" if args.pages_url else None
    if not args.enable_pages:
        if args.pages_repo:
            raise ValueError("--pages-repo requires explicit --enable-pages")
        return url
    if not args.public_path:
        raise ValueError("--enable-pages requires explicitly approved --public-path files")
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.pages_repo or ""):
        raise ValueError("--enable-pages requires --pages-repo OWNER/REPO")
    owner, repo = args.pages_repo.split("/")
    if repo in (".", "..") or repo.lower().endswith(".git"):
        raise ValueError("Invalid Pages repository")
    remotes = git(project, "remote", "-v")
    if remotes.returncode:
        raise ValueError("Could not inspect consumer Git remotes")
    locations = [line.split("\t", 1)[1].rsplit(" ", 1)[0] for line in remotes.stdout.splitlines()]
    if any(github_repository(item) == args.pages_repo.casefold() for item in locations + [source_url or ""]):
        raise ValueError("Pages requires a dedicated repository distinct from the source")
    base = f"https://{owner.lower()}.github.io/"
    return url or (base if repo.casefold() == owner.casefold() + ".github.io" else base + repo + "/")


def configuration(args, project):
    docs = relative_path(args.docs_root)
    if (any(part.startswith(".") for part in docs.parts) or re.search(r"[\[\]!+$}{]", args.docs_root)
            or not checked_path(project, docs).is_dir()):
        raise ValueError("--docs-root requires an existing non-hidden directory with a literal Actions path")
    if (not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._/-]*", args.branch)
            or git(project, "check-ref-format", "refs/heads/" + args.branch).returncode):
        raise ValueError("--branch must be a literal Git branch name")
    if not args.site_title.strip() or any(ord(c) < 32 for c in args.site_title):
        raise ValueError("--site-title requires nonempty single-line text")
    source = https_url(args.source_url) if args.source_url else None
    if args.source_path and not source:
        raise ValueError("--source-path requires --source-url")
    for value in args.source_path:
        if not checked_path(project, relative_path(value)).is_file():
            raise ValueError(f"Missing approved source file: {value!r}")
    for value in args.public_path:
        path = checked_path(project / docs, relative_path(value))
        if path.suffix.lower() != ".md" or not path.is_file():
            raise ValueError(f"Missing approved Markdown file: {value!r}")
    if args.public_path and not {"README.md", "index.md"}.intersection(args.public_path):
        raise ValueError("Public selection requires --public-path README.md or --public-path index.md")
    return {
        "version": 1, "docs_root": docs.as_posix(), "site_title": args.site_title,
        "source_url": source, "pages_url": pages_url(args, project, source),
        "audience": "public" if args.public_path else "private",
        "public_paths": sorted(set(args.public_path)), "source_paths": sorted(set(args.source_path)),
    }


def install_files(args, config):
    renderer = ASSETS / "renderer"
    files = {}
    for path in sorted(renderer.rglob("*")):
        relative = path.relative_to(renderer)
        if "__pycache__" in relative.parts or path.suffix == ".pyc":
            continue
        reject_link(path)
        if path.is_file():
            files[SITE / relative] = path.read_bytes()
    if SITE / "build_site.py" not in files or SITE / "verify_package.py" not in files:
        raise ValueError("Renderer package is incomplete")
    files[SITE / "config.json"] = (json.dumps(config, indent=2, ensure_ascii=False) + "\n").encode("utf-8")

    workflow = (ASSETS / "build.yml.in").read_text(encoding="utf-8")
    if args.enable_pages:
        workflow = workflow.rstrip() + "\n" + (ASSETS / "publish.yml.in").read_text(encoding="utf-8")
    values = {
        "@DOCS_ROOT@": config["docs_root"], "@DOCS_GLOB@": config["docs_root"] + "/**",
        "@BRANCH@": args.branch, "@PAGES_REPO@": args.pages_repo, "@PAGES_URL@": config["pages_url"],
    }

    def substitute(match):
        value = values.get(match[0])
        if value is None:
            raise ValueError(f"Missing workflow template value for {match[0]}")
        return json.dumps(value, ensure_ascii=False)

    files[WORKFLOW] = re.sub(r"@[A-Z_]+@", substitute, workflow).encode("utf-8")
    return files


def missing_files(project, files):
    missing = []
    for relative, content in files.items():
        path = checked_path(project, relative)
        if not path.exists():
            missing.append(relative)
        elif not path.is_file() or path.read_bytes().replace(b"\r\n", b"\n") != content.replace(b"\r\n", b"\n"):
            raise ValueError(f"Existing file differs; preserving {relative.as_posix()}")
    return missing


def create_file(project, relative, content):
    path = checked_path(project, relative)
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open("xb")
    try:
        with stream:
            stream.write(content)
    except OSError:
        # A retry can safely reuse every file completed before this one.
        path.unlink()
        raise


def main():
    args = command_line()
    try:
        reject_link(args.project)
        project = args.project.resolve(strict=True)
        actual = git(project, "rev-parse", "--show-toplevel")
        if actual.returncode or Path(actual.stdout.strip()).resolve() != project:
            raise ValueError("--project must be the root of an existing Git working tree")
        files = install_files(args, configuration(args, project))
        missing = missing_files(project, files)
        for relative in missing:
            if args.apply:
                create_file(project, relative, files[relative])
            print(f"{'Created' if args.apply else 'Missing'} {relative.as_posix()}")
        if not missing:
            print("Documentation site configuration is current.")
        return int(bool(args.check and missing))
    except (OSError, ValueError) as exc:
        print(f"Configuration failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
