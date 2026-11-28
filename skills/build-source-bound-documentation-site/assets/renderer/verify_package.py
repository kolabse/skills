"""Verify and unpack an artifact for its exact source revision and CI run."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import sys
import tarfile
import tempfile

from site_config import git


def valid_name(name):
    path = PurePosixPath(name)
    windows = PureWindowsPath(name)
    return (bool(path.parts) and str(path) == name and not path.is_absolute()
            and not windows.drive and "\\" not in name and ":" not in name
            and not any(part.startswith(".") for part in path.parts)
            and not any(ord(ch) < 32 for ch in name))


def check_manifest(manifest):
    files = manifest["files"]
    if (not isinstance(files, dict) or "index.html" not in files or "build-manifest.json" in files
            or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", manifest["source_sha"])
            or manifest["audience"] not in {"public", "private"}
            or not isinstance(manifest["pipeline_id"], str)):
        raise ValueError("Invalid build manifest")
    for name, digest in files.items():
        if not valid_name(name) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("Invalid path or checksum in manifest")


def unpack(package, output):
    with tarfile.open(package, "r:gz") as archive:
        entries = {}
        for member in archive:
            if not member.isfile() or not valid_name(member.name) or member.name in entries:
                raise ValueError(f"Unexpected archive entry: {member.name}")
            entries[member.name] = member
        with archive.extractfile(entries["build-manifest.json"]) as source:
            manifest = json.load(source)
        check_manifest(manifest)
        expected = os.environ.get("GITHUB_SHA") or git("rev-parse", "HEAD").decode("ascii").strip()
        if (manifest["source_sha"] != expected
                or manifest["pipeline_id"] != os.environ.get("GITHUB_RUN_ID", "local")):
            raise ValueError("Manifest belongs to another revision or pipeline run")
        if set(entries) != set(manifest["files"]) | {"build-manifest.json"}:
            raise ValueError("Archive and manifest file lists differ")
        if output.exists() or output.is_symlink():
            raise FileExistsError(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=output.parent) as temp:
            staging = Path(temp) / "site"
            staging.mkdir()
            for name, member in entries.items():
                path = staging / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, path.open("xb") as target:
                    shutil.copyfileobj(source, target)
                if name != "build-manifest.json":
                    with path.open("rb") as saved:
                        if hashlib.file_digest(saved, "sha256").hexdigest() != manifest["files"][name]:
                            raise ValueError(f"Invalid checksum: {name}")
            staging.rename(output)


def check_destination(root):
    # Only replace a dedicated, initialized output tree or its verified previous build.
    names = {os.fsdecode(name) for name in git("ls-files", "-z", root=root).split(b"\0") if name}
    marker = root / ".nojekyll"
    if (not marker.is_file() or marker.is_symlink() or marker.stat().st_size
            or git("status", "--porcelain", "-z", root=root)):
        raise ValueError("Destination must be clean and contain an empty .nojekyll marker")
    if names == {".nojekyll"}:
        return
    manifest_file = root / "build-manifest.json"
    if not manifest_file.is_file() or manifest_file.is_symlink():
        raise ValueError("Destination contains files outside a previous site build")
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    check_manifest(manifest)
    if manifest["audience"] != "public" or names != set(manifest["files"]) | {".nojekyll", "build-manifest.json"}:
        raise ValueError("Destination contains files outside the previous public build")
    for name, digest in manifest["files"].items():
        file = root / name
        if file.is_symlink() or not file.is_file() or not file.resolve().is_relative_to(root.resolve()):
            raise ValueError("Destination contains a non-regular entry")
        with file.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != digest:
                raise ValueError(f"Destination has a modified generated file: {name}")


if __name__ == "__main__":
    if sys.argv[1] == "--check-destination":
        check_destination(Path(sys.argv[2]))
    else:
        unpack(Path(sys.argv[1]), Path(sys.argv[2]))
