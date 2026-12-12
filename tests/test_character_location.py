
import unittest
from copy import deepcopy

from engine.data_loader import (
    load_castles,
    load_routes,
    load_characters
)
from engine.game_state import GameState


class TestCharacterLocation(unittest.TestCase):

    def setUp(self):
        self.castles = load_castles()
        self.routes = load_routes()
        self.characters = load_characters()

        self.state = GameState(
            self.castles,
            self.routes,
            self.characters
        )

    def test_01_characters_at_castle(self):
        """IT-086：拠点に所在する武将の取得"""

        characters = self.state.get_characters_at_castle(
            "omi_002"
        )

        self.assertCountEqual(
            characters,
            ["char_002", "char_003", "char_009"]
        )

    def test_02_empty_castle(self):
        """IT-087：武将不在の拠点"""

        characters = self.state.get_characters_at_castle(
            "omi_006"
        )

        self.assertEqual(characters, [])

    def test_03_initial_data_protection(self):
        """IT-088：所在変更時の初期データ保護"""

        original_characters = deepcopy(self.characters)
        original_initial = deepcopy(
            self.state.initial_characters
        )

        result = self.state.set_character_castle(
            "char_001", "omi_006"
        )

        self.assertTrue(result)

        self.assertEqual(
            self.state.get_character_castle("char_001"),
            "omi_006"
        )

        self.assertEqual(
            self.state.initial_characters,
            original_initial
        )

        self.assertEqual(
            self.characters,
            original_characters
        )

        self.assertEqual(
            load_characters(),
            original_characters
        )

    def test_04_get_character_castle(self):
        """IT-090：武将の現在地取得"""

        self.assertEqual(
            self.state.get_character_castle("char_001"),
            "omi_004"
        )

    def test_05_change_character_castle(self):
        """IT-091：正常な所在拠点変更"""

        original_exp = deepcopy(self.state.character_exp)
        original_character = deepcopy(
            self.state.characters["char_001"]
        )

        result = self.state.set_character_castle(
            "char_001", "omi_006"
        )

        self.assertTrue(result)

        self.assertEqual(
            self.state.get_character_castle("char_001"),
            "omi_006"
        )

        self.assertNotIn(
            "char_001",
            self.state.get_characters_at_castle("omi_004")
        )

        self.assertIn(
            "char_001",
            self.state.get_characters_at_castle("omi_006")
        )

        # 所在以外の武将データが変化していないこと
        original_character["castle_id"] = "omi_006"

        self.assertEqual(
            self.state.characters["char_001"],
            original_character
        )

        self.assertEqual(
            self.state.character_exp,
            original_exp
        )

    def test_06_unknown_character_location(self):
        """IT-092：存在しない武将の現在地取得"""

        self.assertIsNone(
            self.state.get_character_castle("char_999")
        )

    def test_07_unknown_castle(self):
        """IT-093：存在しない拠点の武将取得"""

        self.assertEqual(
            self.state.get_characters_at_castle("omi_999"),
            []
        )

    def test_08_unknown_character_move(self):
        """IT-094：存在しない武将の移動拒否"""

        original = deepcopy(self.state.characters)

        result = self.state.set_character_castle(
            "char_999", "omi_004"
        )

        self.assertFalse(result)

        self.assertEqual(
            self.state.characters,
            original
        )

    def test_09_unknown_castle_move(self):
        """IT-095：存在しない拠点への移動拒否"""

        original = deepcopy(self.state.characters)

        result = self.state.set_character_castle(
            "char_001", "omi_999"
        )

        self.assertFalse(result)

        self.assertEqual(
            self.state.characters,
            original
        )

    def test_10_new_game_location_reset(self):
        """IT-096：新規ゲーム開始時の所在初期化"""

        result = self.state.set_character_castle(
            "char_001", "omi_006"
        )

        self.assertTrue(result)

        new_state = GameState(
            self.castles,
            self.routes,
            self.characters
        )

        self.assertEqual(
            new_state.get_character_castle("char_001"),
            "omi_004"
        )

        self.assertEqual(
            self.state.get_character_castle("char_001"),
            "omi_006"
        )

        self.assertEqual(
            new_state.characters,
            self.characters
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
