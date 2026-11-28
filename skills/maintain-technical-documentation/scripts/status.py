"""Report availability of the installed documentation skill."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
missing = [name for name in ("SKILL.md", "scripts/check_docs.py", "collection-metadata.json", "agents/openai.yaml")
           if not (root / name).is_file()]
print(json.dumps({"skill": "maintain-technical-documentation", "configured": not missing, "missing": missing}))
raise SystemExit(bool(missing))
