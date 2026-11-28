"""Build a verified Markdown site from the consumer's clean Git checkout."""
import hashlib
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import venv

from site_config import BASE, ROOT, git, read_config, select_documents, tracked_files
from validate_output import validate_output

WEB = BASE / "web"
OUT = BASE / "out"


def state():
    return git("rev-parse", "HEAD").decode("ascii").strip(), git("status", "--porcelain", "-z")


def build_assets():
    interpreter = OUT / "env" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not interpreter.exists():
        venv.EnvBuilder(with_pip=True).create(OUT / "env")
    subprocess.run([interpreter, "-m", "pip", "install", "-r", WEB / "requirements.txt"], check=True)
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise RuntimeError("Node.js 24.12+ and npm are required")
    subprocess.run([npm, "ci", "--ignore-scripts", "--no-fund"], cwd=WEB, check=True)
    subprocess.run([npm, "run", "build"], cwd=WEB, check=True)
    return interpreter


def write_licenses(output):
    notices = [("Documentation renderer", BASE / name) for name in ("LICENSE", "NOTICE.md", "THIRD_PARTY.md")]
    packages = json.loads((WEB / "package-lock.json").read_text(encoding="utf-8"))["packages"]
    for name in sorted(packages):
        if not name:
            continue
        directory = WEB / name
        if directory.is_dir():
            for file in sorted(directory.iterdir()):
                if file.is_file() and file.name.upper().startswith(("LICENSE", "LICENCE", "COPYING", "OFL", "NOTICE")):
                    notices.append((name, file))
    parts = ["<!doctype html><html><head><meta charset=utf-8><title>Licenses</title></head><body>"]
    for name, file in notices:
        parts.append(f"<h2>{html.escape(name)} / {html.escape(file.name)}</h2>")
        parts.append("<pre>" + html.escape(file.read_text(encoding="utf-8", errors="replace")) + "</pre>")
    (output / "licenses.html").write_text("\n".join(parts) + "</body></html>\n", encoding="utf-8")


def build():
    if Path(os.fsdecode(git("rev-parse", "--show-toplevel").strip())).resolve() != ROOT:
        raise RuntimeError("Install the renderer in .docs-site at the consumer Git root")
    initial = state()
    revision, changes = initial
    if changes:
        raise RuntimeError("Commit the selected documentation and renderer before building")
    config = read_config()
    selected = select_documents(config, tracked_files(revision))
    if git("ls-files", "--", ".docs-site/out", ".docs-site/web/node_modules", ".docs-site/web/theme/assets"):
        raise RuntimeError("Generated directories must contain no tracked files")
    OUT.mkdir(exist_ok=True)
    interpreter = build_assets()
    site = OUT / "site"
    with tempfile.TemporaryDirectory(prefix="markdown-", dir=OUT) as temp:
        for name, oid in selected.items():
            path = Path(temp) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(git("cat-file", "blob", oid))
        environment = dict(os.environ, DOCS_SITE_REVISION=revision,
                           DOCS_SITE_INPUT=temp, DOCS_SITE_OUTPUT=str(site))
        subprocess.run([interpreter, "-m", "mkdocs", "build", "--strict", "-f", WEB / "mkdocs.yml"],
                       env=environment, cwd=ROOT, check=True)
    if (site / "licenses.html").exists():
        raise ValueError("licenses.html is reserved for the renderer notices")
    write_licenses(site)
    files = validate_output(site)
    manifest = {
        "source_sha": revision,
        "pipeline_id": os.environ.get("GITHUB_RUN_ID", "local"),
        "audience": config["audience"],
        "files": {file.relative_to(site).as_posix(): hashlib.sha256(file.read_bytes()).hexdigest()
                  for file in files},
    }
    manifest_file = site / "build-manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if state() != initial:
        raise RuntimeError("The Git checkout changed during the documentation build")
    archive_path = OUT / "documentation-site.tar.gz"
    with tarfile.open(archive_path, "w:gz") as archive:
        for file in [*files, manifest_file]:
            archive.add(file, arcname=file.relative_to(site).as_posix(), recursive=False)
    print(f"Built {len(selected)} pages at {revision}: {archive_path}")


if __name__ == "__main__":
    build()
