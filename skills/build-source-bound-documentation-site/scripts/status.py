"""Report whether the installed site skill has its required entry points."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
required = (
    "SKILL.md",
    "scripts/configure_site.py",
    "assets/renderer/build_site.py",
    "assets/renderer/verify_package.py",
    "collection-metadata.json",
    "agents/openai.yaml",
)
missing = [path for path in required if not (root / path).is_file()]
print(json.dumps({"skill": root.name, "configured": not missing, "missing": missing}))
raise SystemExit(bool(missing))
