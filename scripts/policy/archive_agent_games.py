"""Keep everything an agent-piloted game produced, so nothing has to be replayed.

Copies, per game, into DEST/games/<game>/ the whole play directory (command files, every console reply the pilot saw
in out/, decisions.jsonl, the harness-format decisions/, NOTES.md) and into DEST/transcripts/<game>.jsonl.gz the
pilot agent's own transcript (its reasoning before every answer), looked up by agent id in MAP (a JSON object
{"g01": "<agent id>", ...}). Safe to rerun: a game still being played is copied again next time.

Usage: python scripts/policy/archive_agent_games.py SRC DEST MAP TRANSCRIPTS
"""

from __future__ import annotations

import gzip
import json
import shutil
import sys
from pathlib import Path


def main() -> None:
    src, dest, map_path, transcripts = (Path(a) for a in sys.argv[1:5])
    agents = json.loads(map_path.read_text(encoding="utf-8"))
    (dest / "games").mkdir(parents=True, exist_ok=True)
    (dest / "transcripts").mkdir(parents=True, exist_ok=True)
    report = []
    for game_dir in sorted(p for p in src.iterdir() if p.is_dir()):
        shutil.copytree(game_dir, dest / "games" / game_dir.name, dirs_exist_ok=True)
        agent = agents.get(game_dir.name)
        t = transcripts / f"agent-{agent}.jsonl" if agent else None
        size = 0
        if t is not None and t.is_file():
            out = dest / "transcripts" / f"{game_dir.name}.jsonl.gz"
            with t.open("rb") as a, gzip.open(out, "wb", 6) as b:
                shutil.copyfileobj(a, b)
            size = t.stat().st_size
        files = sum(1 for _ in (dest / "games" / game_dir.name).rglob("*"))
        report.append((game_dir.name, files, size, (game_dir / "stop").exists()))
    for f in src.iterdir():
        if f.is_file():
            shutil.copy2(f, dest / "games" / f.name)
    shutil.copy2(map_path, dest / "agents.json")
    for name, files, size, done in report:
        print(
            f"{name}: {files} files, transcript {size // 1024} KB{'' if size else ' (MISSING)'}, {'finished' if done else 'in play'}"
        )


if __name__ == "__main__":
    main()
