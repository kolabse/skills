"""Report whether the installed documentation restructuring skill is complete."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
required = (
    "SKILL.md",
    "scripts/write_alias.py",
    "collection-metadata.json",
    "agents/openai.yaml",
)
missing = [path for path in required if not (root / path).is_file()]
print(json.dumps({"skill": root.name, "configured": not missing, "missing": missing}))
raise SystemExit(bool(missing))
