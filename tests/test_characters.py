
import unittest
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO

from engine.data_loader import (
    load_castles,
    load_routes,
    load_characters,
    SKILL_KEYS
)
from engine.game_state import GameState


class TestCharacters(unittest.TestCase):

    def setUp(self):

        self.characters = load_characters()

        self.state = GameState(
            load_castles(),
            load_routes(),
            self.characters
        )

        self.cid = "char_001"
        self.skill = "civil"

        # ログ出力を捕捉
        self.log = StringIO()
        self.redirect = redirect_stdout(self.log)
        self.redirect.__enter__()

        self.addCleanup(
            self.redirect.__exit__, None, None, None
        )

    def test_01_character_data(self):
        """IT-034：武将データ読み込み"""

        expected = [
            "六角定頼",
            "浅井亮政",
            "京極高広",
            "蒲生高郷",
            "蒲生定秀",
            "朽木稙綱",
            "京極高清",
            "京極高吉",
            "上坂信光"
        ]

        self.assertEqual(len(self.characters), 9)

        for i, name in enumerate(expected, start=1):

            cid = f"char_{i:03d}"

            self.assertIn(cid, self.characters)

            self.assertEqual(
                self.characters[cid]["name"], name
            )

    def test_02_initial_levels(self):
        """IT-035：全武将の初期熟練度"""

        self.assertEqual(len(SKILL_KEYS), 6)
        self.assertEqual(len(self.state.characters), 9)

        for character in self.state.characters.values():

            for skill in SKILL_KEYS:

                self.assertIs(type(character[skill]), int)
                self.assertEqual(character[skill], 5)

    def test_03_initial_experience(self):
        """IT-036：初期経験値"""

        self.assertEqual(len(self.state.character_exp), 9)

        for exp in self.state.character_exp.values():

            self.assertEqual(
                set(exp.keys()), set(SKILL_KEYS)
            )

            for skill in SKILL_KEYS:
                self.assertEqual(exp[skill], 0)

    def test_04_exp_without_level_up(self):
        """IT-037：必要経験値未満"""

        self.assertTrue(
            self.state.add_experience(
                self.cid, self.skill, 50
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 5
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 50
        )

    def test_05_exact_level_up(self):
        """IT-038：必要経験値と一致"""

        self.assertTrue(
            self.state.add_experience(
                self.cid, self.skill, 100
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 6
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 0
        )

    def test_06_remaining_experience(self):
        """IT-039：余剰経験値の繰り越し"""

        self.assertTrue(
            self.state.add_experience(
                self.cid, self.skill, 150
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 6
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 50
        )

    def test_07_multiple_level_up(self):
        """IT-040：複数レベルの同時上昇"""

        self.assertTrue(
            self.state.add_experience(
                self.cid, self.skill, 220
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 7
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 0
        )

    def test_08_skill_independence(self):
        """IT-041：熟練度の独立性"""

        self.state.add_experience(
            self.cid, self.skill, 150
        )

        for skill in SKILL_KEYS:

            if skill == self.skill:
                continue

            self.assertEqual(
                self.state.characters[self.cid][skill], 5
            )

            self.assertEqual(
                self.state.character_exp[self.cid][skill], 0
            )

    def test_09_character_independence(self):
        """IT-042：武将間の独立性"""

        before = deepcopy(self.state.characters)
        before_exp = deepcopy(self.state.character_exp)

        self.state.add_experience(
            self.cid, self.skill, 150
        )

        for cid in self.state.characters:

            if cid == self.cid:
                continue

            self.assertEqual(
                self.state.characters[cid], before[cid]
            )

            self.assertEqual(
                self.state.character_exp[cid],
                before_exp[cid]
            )

    def test_10_initial_data_protection(self):
        """IT-043：武将初期データの保護"""

        before = deepcopy(self.characters)

        self.state.add_experience(
            self.cid, self.skill, 150
        )

        self.assertEqual(
            self.state.initial_characters, before
        )

        self.assertEqual(self.characters, before)
        self.assertEqual(load_characters(), before)

    def test_11_invalid_experience(self):
        """IT-044：不正経験値の拒否"""

        before = deepcopy(self.state.characters)
        before_exp = deepcopy(self.state.character_exp)

        for amount in [0, -1, -100, 1.5, "100", None, True]:

            with self.subTest(amount=amount):

                self.assertFalse(
                    self.state.add_experience(
                        self.cid, self.skill, amount
                    )
                )

        self.assertEqual(self.state.characters, before)

        self.assertEqual(
            self.state.character_exp, before_exp
        )

    def test_12_invalid_character_or_skill(self):
        """IT-045：不正な武将ID・技能の拒否"""

        before = deepcopy(self.state.characters)
        before_exp = deepcopy(self.state.character_exp)

        self.assertFalse(
            self.state.add_experience(
                "invalid_character", self.skill, 100
            )
        )

        self.assertFalse(
            self.state.add_experience(
                self.cid, "invalid_skill", 100
            )
        )

        self.assertEqual(self.state.characters, before)

        self.assertEqual(
            self.state.character_exp, before_exp
        )

    def test_13_level_limit(self):
        """IT-046：最大レベルと上限超過防止"""

        self.state.characters[self.cid][self.skill] = 49

        self.assertTrue(
            self.state.add_experience(
                self.cid, self.skill, 10000
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 50
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 0
        )

        self.assertFalse(
            self.state.add_experience(
                self.cid, self.skill, 100
            )
        )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 50
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 0
        )

    def test_14_accumulated_experience(self):
        """IT-064：複数回の経験値獲得"""

        for amount in [30, 40, 50]:

            self.assertTrue(
                self.state.add_experience(
                    self.cid, self.skill, amount
                )
            )

        self.assertEqual(
            self.state.characters[self.cid][self.skill], 6
        )

        self.assertEqual(
            self.state.character_exp[self.cid][self.skill], 20
        )

    def test_15_new_game_reset(self):
        """IT-065：武将育成状態の再初期化"""

        self.state.add_experience(
            self.cid, self.skill, 150
        )

        new_state = GameState(
            load_castles(),
            load_routes(),
            load_characters()
        )

        self.assertEqual(
            new_state.characters, self.characters
        )

        for exp in new_state.character_exp.values():

            for skill in SKILL_KEYS:
                self.assertEqual(exp[skill], 0)

    def test_16_experience_log(self):
        """IT-066：経験値・レベルアップログ"""

        self.state.add_experience(
            self.cid, self.skill, 150
        )

        log = self.log.getvalue()

        self.assertIn(
            "[EXP] 六角定頼 civil +150", log
        )

        self.assertIn(
            "[LEVEL UP] 六角定頼 civil: Lv.5 → Lv.6",
            log
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
