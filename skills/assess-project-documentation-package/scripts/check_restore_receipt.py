"""Read a package's receipt for one configuration-file restore."""
import argparse
import hashlib
import json
from pathlib import Path


def package_path(root, name):
    path = Path(name)
    if path.anchor or ".." in path.parts:
        raise ValueError("expected a relative path within the package")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("path resolves outside the package")
    return resolved


def check(args):
    root = args.package.resolve()
    result = {"scope": args.scope, "receipt": args.receipt}
    try:
        if not root.is_dir():
            raise ValueError("package directory is unavailable")
        path = package_path(root, args.receipt)
        scope = package_path(root, args.scope)
        source = package_path(root, args.source)
        if source == scope:
            raise ValueError("source and scoped configuration must be distinct")
        try:
            contents = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return {**result, "status": "missing"}
        receipt = json.loads(contents)
        if not isinstance(receipt, dict):
            raise ValueError("expected a receipt object")
        for field in ("scope", "source", "command"):
            expected = getattr(args, field)
            if not expected.strip() or receipt.get(field) != expected:
                raise ValueError(f"{field} does not match the expected value")
        environment = receipt.get("environment")
        if not isinstance(environment, str) or not environment.strip():
            raise ValueError("execution environment is missing")
        exit_code = receipt.get("exit_code")
        if type(exit_code) is not int or exit_code != 0:
            raise ValueError("receipt lacks a successful command exit code")
        for field in ("hash_matches_source", "output_matches_reference"):
            if receipt.get(field) is not True:
                raise ValueError(f"receipt lacks a successful {field} comparison")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        restored = receipt.get("restored_sha256")
        if not isinstance(restored, str) or restored.lower() != digest:
            raise ValueError("restored digest differs from the packaged source")
        if hashlib.sha256(scope.read_bytes()).hexdigest() != digest:
            raise ValueError("scoped file digest differs from the packaged source")
        return {
            **result, "status": "recorded", "source": args.source,
            "environment": environment, "restored_sha256": digest, "command": args.command,
        }
    except (OSError, ValueError) as error:
        return {**result, "status": "invalid", "reason": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--scope", required=True, help="package-relative configuration path")
    parser.add_argument("--source", required=True, help="package-relative backup path")
    parser.add_argument("--command", required=True, help="expected command in the receipt")
    parser.add_argument("--receipt", default="evidence/restore-receipt.json")
    result = check(parser.parse_args())
    print(json.dumps(result))
    return 0 if result["status"] == "recorded" else 1


if __name__ == "__main__":
    raise SystemExit(main())
