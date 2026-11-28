"""Check command preservation and reviewer-selected labelled facts, without executing Markdown."""
import argparse
import json
from pathlib import Path
import re
import sys


FENCE = re.compile(rb"^[ \t]*(`{3,}|~{3,})([^\r\n]*)$")
SHELLS = {b"", b"sh", b"shell", b"bash", b"zsh", b"console", b"powershell", b"ps1", b"cmd", b"bat"}


def commands(data):
    blocks = []
    marker = None
    for line in data.splitlines(keepends=True):
        content = line.rstrip(b"\r\n")
        if marker is None:
            match = FENCE.fullmatch(content)
            if match:
                marker, info = match.groups()
                language = info.strip().lower().split()
                keep = not language or language[0] in SHELLS
                block = [line]
        else:
            block.append(line)
            tail = content.strip(b" \t")
            if len(tail) >= len(marker) and tail.strip(marker[:1]) == b"":
                if keep:
                    blocks.append(b"".join(block))
                marker = None
    if marker is not None:
        raise ValueError("unclosed fenced block")
    return blocks


def check_facts(contract, document, templates):
    if not isinstance(contract, dict):
        raise ValueError("expected a JSON object")
    for template in templates:
        parts = re.split(r"\{([A-Za-z_]\w*)\}", template)
        if len(parts) < 3 or not parts[0] or any("{" in literal or "}" in literal for literal in parts[::2]):
            raise ValueError("expected a literal prefix followed by {field} placeholders")
        for i in range(1, len(parts), 2):
            field = parts[i]
            value = contract.get(field)
            if type(value) not in (str, int, float, bool):
                raise ValueError(f"missing or non-scalar field: {field}")
            parts[i] = value if isinstance(value, str) else json.dumps(value, allow_nan=False)
        lines = [line for line in document.splitlines() if line.startswith(parts[0])]
        if lines != ["".join(parts)]:
            raise ValueError("missing, ambiguous or inconsistent contract statement")



def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    preserve = sub.add_parser("commands")
    preserve.add_argument("before", type=Path)
    preserve.add_argument("after", type=Path)
    facts = sub.add_parser("facts")
    facts.add_argument("contract", type=Path)
    facts.add_argument("document", type=Path)
    facts.add_argument("--line", action="append", required=True)
    args = parser.parse_args(argv)
    try:
        if args.mode == "commands":
            if commands(args.before.read_bytes()) != commands(args.after.read_bytes()):
                raise ValueError("command blocks differ in bytes, order or count")
        else:
            check_facts(json.loads(args.contract.read_text(encoding="utf-8")),
                        args.document.read_text(encoding="utf-8"), args.line)
    except (ValueError, OSError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
