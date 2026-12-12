
from copy import deepcopy
from engine.data_loader import SKILL_KEYS, MAX_SKILL_LEVEL as SKILL_LEVEL_CAP


class GameState:
    # 内政バランス設定
    DEVELOPMENT_RATE = 2
    DEVELOPMENT_LIMIT = 125

    # 武将育成バランス設定（暫定）
    MAX_SKILL_LEVEL = SKILL_LEVEL_CAP
    EXP_RATE = 20

    def __init__(self, castles, routes, characters=None):
        self.year = 1527
        self.month = 1
        self.turn = 1

        self.initial_castles = deepcopy(castles)
        self.castles = deepcopy(castles)
        self.routes = deepcopy(routes)

        if characters is None:
            characters = {}

        self.initial_characters = deepcopy(characters)
        self.characters = deepcopy(characters)

        self.character_exp = {
            character_id: {
                skill: 0 for skill in SKILL_KEYS
            }
            for character_id in self.characters
        }

        self.pending_development = {}

    def get_date(self):
        return f"{self.year}年{self.month}月"

    # ========================================
    # 武将所在拠点システム
    # ========================================

    def get_character_castle(self, character_id):
        if character_id not in self.characters:
            return None

        return self.characters[character_id]["castle_id"]

    def get_characters_at_castle(self, castle_id):
        if castle_id not in self.castles:
            return []

        return [
            character_id
            for character_id, character in self.characters.items()
            if character["castle_id"] == castle_id
        ]

    def set_character_castle(self, character_id, castle_id):
        if character_id not in self.characters:
            return False

        if castle_id not in self.castles:
            return False

        self.characters[character_id]["castle_id"] = castle_id

        return True

    # ========================================
    # 武将育成システム
    # ========================================

    def get_required_exp(self, level):
        return level * self.EXP_RATE

    def add_experience(self, character_id, skill, amount):
        if character_id not in self.characters:
            return False

        if skill not in SKILL_KEYS:
            return False

        if type(amount) is not int or amount <= 0:
            return False

        character = self.characters[character_id]

        if character[skill] >= self.MAX_SKILL_LEVEL:
            return False

        self.character_exp[character_id][skill] += amount

        print(
            f"[EXP] {character['name']} "
            f"{skill} +{amount}"
        )

        while character[skill] < self.MAX_SKILL_LEVEL:
            level = character[skill]
            required = self.get_required_exp(level)

            if self.character_exp[character_id][skill] < required:
                break

            self.character_exp[character_id][skill] -= required
            character[skill] += 1

            print(
                f"[LEVEL UP] {character['name']} "
                f"{skill}: Lv.{level} → Lv.{character[skill]}"
            )

        if character[skill] >= self.MAX_SKILL_LEVEL:
            self.character_exp[character_id][skill] = 0

        return True

    # ========================================
    # 内政システム
    # ========================================

    def get_development_limit(self, castle_id, field):
        initial_value = self.initial_castles[castle_id][field]

        return initial_value * self.DEVELOPMENT_LIMIT // 100

    def get_development_amount(self, castle_id, field):
        initial_value = self.initial_castles[castle_id][field]

        return max(
            1,
            initial_value * self.DEVELOPMENT_RATE // 100
        )

    def can_develop(self, castle_id, field):
        if castle_id not in self.castles:
            return False

        if field not in ("agriculture", "commerce"):
            return False

        if castle_id in self.pending_development:
            return False

        current = self.castles[castle_id][field]
        limit = self.get_development_limit(castle_id, field)

        return current < limit

    def order_development(self, castle_id, field):
        if not self.can_develop(castle_id, field):
            return False

        self.pending_development[castle_id] = field

        castle_name = self.castles[castle_id]["name"]

        field_name = {
            "agriculture": "農業",
            "commerce": "商業"
        }[field]

        print(f"[ORDER] {castle_name}：{field_name}開発")

        return True

    def process_development(self):
        for castle_id, field in self.pending_development.items():

            castle = self.castles[castle_id]
            old_value = castle[field]

            amount = self.get_development_amount(
                castle_id, field
            )

            limit = self.get_development_limit(
                castle_id, field
            )

            new_value = min(old_value + amount, limit)

            castle[field] = new_value

            field_name = {
                "agriculture": "農業",
                "commerce": "商業"
            }[field]

            print(
                f"[DEVELOPMENT] {castle['name']} "
                f"{field_name}：{old_value} → {new_value}"
            )

        self.pending_development.clear()

    # ========================================
    # ターン進行システム
    # ========================================

    def advance_turn(self):
        self.turn += 1
        self.month += 1

        if self.month > 12:
            self.month = 1
            self.year += 1

        print(
            f"[TURN {self.turn}] "
            f"{self.year}年{self.month}月"
        )

        self.process_development()
