
import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SKILL_KEYS = [
    "melee",
    "ranged",
    "civil",
    "control",
    "military",
    "diplomacy",
]


def load_castles():
    castles = {}

    with open(DATA_DIR / "castles.csv",
              encoding="utf-8-sig", newline="") as f:

        for row in csv.DictReader(f):
            for key in ["agriculture", "commerce",
                        "troops", "durability"]:
                row[key] = int(row[key])

            castles[row["castle_id"]] = row

    return castles


def load_routes():
    routes = []

    with open(DATA_DIR / "routes.csv",
              encoding="utf-8-sig", newline="") as f:

        for row in csv.DictReader(f):
            row["distance"] = int(row["distance"])
            routes.append(row)

    return routes


def load_characters():
    characters = {}

    with open(DATA_DIR / "characters.csv",
              encoding="utf-8-sig", newline="") as f:

        for row in csv.DictReader(f):

            character_id = row["character_id"]

            if not character_id.strip():
                raise ValueError("武将IDが空です")

            if not row["name"].strip():
                raise ValueError("武将名が空です")

            if character_id in characters:
                raise ValueError(
                    f"武将IDが重複しています: {character_id}"
                )

            for key in SKILL_KEYS:
                row[key] = int(row[key])

                if row[key] < 1:
                    raise ValueError(
                        f"不正な熟練度: {character_id}, {key}"
                    )

            characters[character_id] = row

    return characters
