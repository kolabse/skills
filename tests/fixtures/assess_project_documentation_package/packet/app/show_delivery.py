from pathlib import Path

print(Path(__file__).with_name("redelivery.json").read_text(encoding="utf-8"), end="")
