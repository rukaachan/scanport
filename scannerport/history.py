import json
from pathlib import Path
from time import strftime


def save_history(path: str, target: str, ip: str, summary: str) -> None:
    file = Path(path)
    items = json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
    items.append({"time": strftime("%Y-%m-%d %H:%M:%S"), "target": target, "ip": ip, "summary": summary})
    file.write_text(json.dumps(items[-50:], indent=2), encoding="utf-8")


def load_history(path: str):
    file = Path(path)
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else []
