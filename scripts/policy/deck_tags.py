"""Per-deck effect-tag profile from data/card_effect_tags.json.

Each card in the ten standard decks carries hand-assigned effect tags (multi-label,
with the card or skill words that justify each one). This counts, per deck, the
cards carrying each tag (copies counted) and the cards of each type.

    python scripts/policy/deck_tags.py      # prints the markdown tables
"""

import json
import os
from pathlib import Path

ROOT = Path(os.path.abspath(__file__)).parents[2]
TAGS_JSON = ROOT / "data" / "card_effect_tags.json"


def load() -> dict:
    return json.loads(TAGS_JSON.read_text(encoding="utf-8"))


def profile_counts(data: dict | None = None) -> dict[str, dict[str, dict[str, int]]]:
    """{deck: {"tags": {tag: copies}, "types": {card_type: copies}}}."""
    data = data or load()
    cards = data["cards"]
    out = {}
    for deck, lst in sorted(data["decks"].items()):
        tags = dict.fromkeys(data["tags"], 0)
        types: dict[str, int] = {}
        for name, copies in lst.items():
            card = cards[name]
            for t in card["tags"]:
                tags[t] += copies
            types[card["type"]] = types.get(card["type"], 0) + copies
        out[deck] = {"tags": tags, "types": types}
    return out


def table(rows: dict[str, dict[str, int]], cols: list[str]) -> str:
    lines = ["| deck | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for deck, vals in rows.items():
        lines.append(f"| {deck} | " + " | ".join(str(vals.get(c, 0)) for c in cols) + " |")
    return "\n".join(lines)


def distinctive(prof: dict, n: int = 5) -> dict[str, list[tuple[str, float]]]:
    """Per deck, the n tags whose count is furthest above the ten-deck mean."""
    decks = list(prof)
    tags = list(next(iter(prof.values()))["tags"])
    mean = {t: sum(prof[d]["tags"][t] for d in decks) / len(decks) for t in tags}
    res = {}
    for d in decks:
        diffs = sorted(((t, prof[d]["tags"][t] - mean[t]) for t in tags), key=lambda x: -x[1])
        res[d] = [(t, round(x, 1)) for t, x in diffs[:n]]
    return res


def main() -> None:
    data = load()
    prof = profile_counts(data)
    print("## Effect tags per deck (cards carrying the tag, copies counted)\n")
    print(table({d: p["tags"] for d, p in prof.items()}, data["tags"]))
    types = sorted({t for p in prof.values() for t in p["types"]})
    print("\n## Cards per type\n")
    print(table({d: p["types"] for d, p in prof.items()}, types))
    print("\n## Most distinctive tags (count minus ten-deck mean)\n")
    for d, top in distinctive(prof).items():
        print(f"- {d}: " + ", ".join(f"{t} (+{x})" for t, x in top))


if __name__ == "__main__":
    main()
