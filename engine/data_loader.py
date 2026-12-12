import csv
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

MIN_SKILL_LEVEL = 1
MAX_SKILL_LEVEL = 50

SKILL_KEYS = [
    "melee",
    "ranged",
    "civil",
    "control",
    "military",
    "diplomacy",
]

CHARACTER_COLUMNS = [
    "character_id",
    "name",
    "castle_id",
    *SKILL_KEYS,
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

    # 存在する拠点IDを取得
    castles = load_castles()

    with open(DATA_DIR / "characters.csv",
              encoding="utf-8-sig", newline="") as f:

        reader = csv.DictReader(f)

        # 必須列の確認
        columns = reader.fieldnames or []

        missing = [
            key for key in CHARACTER_COLUMNS
            if key not in columns
        ]

        if missing:
            raise ValueError(
                f"武将CSVの必須列が不足しています: {missing}"
            )

        # 列名の重複を拒否
        if len(columns) != len(set(columns)):
            raise ValueError(
                "武将CSVの列名が重複しています"
            )

        for row in reader:

            line = reader.line_num

            # 列数の不一致を拒否
            if None in row or any(
                value is None for value in row.values()
            ):
                raise ValueError(
                    f"武将CSVの列数が不正です: {line}行目"
                )

            character_id = row["character_id"].strip()
            name = row["name"].strip()
            castle_id = row["castle_id"].strip()

            if not character_id:
                raise ValueError(
                    f"武将IDが空です: {line}行目"
                )

            if not name:
                raise ValueError(
                    f"武将名が空です: {line}行目"
                )

            if character_id in characters:
                raise ValueError(
                    f"武将IDが重複しています: {character_id}"
                )

            # 所在拠点IDの検証
            if not castle_id:
                raise ValueError(
                    f"所在拠点IDが空です: {line}行目"
                )

            if castle_id not in castles:
                raise ValueError(
                    f"所在拠点が存在しません: "
                    f"{character_id}, {castle_id}"
                )

            row["character_id"] = character_id
            row["name"] = name
            row["castle_id"] = castle_id

            # 熟練度の検証
            for key in SKILL_KEYS:

                try:
                    level = int(row[key])

                except (ValueError, TypeError) as e:
                    raise ValueError(
                        f"熟練度が整数ではありません: "
                        f"{character_id}, {key}"
                    ) from e

                if not MIN_SKILL_LEVEL <= level <= MAX_SKILL_LEVEL:
                    raise ValueError(
                        f"熟練度が範囲外です: "
                        f"{character_id}, {key}, {level}"
                    )

                row[key] = level

            characters[character_id] = row

    if not characters:
        raise ValueError(
            "武将データが存在しません"
        )

    return characters
