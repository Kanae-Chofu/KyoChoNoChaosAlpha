
import csv
from pathlib import Path

# データフォルダの場所
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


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
