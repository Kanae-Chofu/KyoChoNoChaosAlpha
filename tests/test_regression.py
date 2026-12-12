import unittest
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO

from engine.data_loader import load_castles, load_routes, load_characters
from engine.game_state import GameState


class TestRegression(unittest.TestCase):

    def setUp(self):
        # テストごとに新しいゲーム状態を作成
        self.castles = load_castles()
        self.routes = load_routes()
        self.state = GameState(self.castles, self.routes, load_characters())

        # 大量の進行ログを抑制
        self.log = StringIO()
        self.redirect = redirect_stdout(self.log)
        self.redirect.__enter__()
        self.addCleanup(
            self.redirect.__exit__, None, None, None
        )

    def test_01_castle_data(self):
        """拠点データの読み込み"""
        self.assertEqual(len(self.castles), 6)

        castle = self.castles["omi_004"]

        self.assertEqual(castle["name"], "観音寺城")
        self.assertEqual(castle["agriculture"], 4500)
        self.assertEqual(castle["commerce"], 3200)
        self.assertEqual(castle["troops"], 6000)
        self.assertEqual(castle["durability"], 3000)

    def test_02_route_data(self):
        """経路データの読み込み"""
        self.assertEqual(len(self.routes), 6)

        for route in self.routes:

            self.assertIn(
                route["from_castle_id"], self.castles
            )

            self.assertIn(
                route["to_castle_id"], self.castles
            )

            self.assertGreater(route["distance"], 0)

    def test_03_initial_date(self):
        """IT-010：初期年月"""
        self.assertEqual(self.state.year, 1527)
        self.assertEqual(self.state.month, 1)
        self.assertEqual(self.state.turn, 1)
        self.assertEqual(
            self.state.get_date(), "1527年1月"
        )

    def test_04_advance_turn(self):
        """IT-011：ターン進行"""
        self.state.advance_turn()

        self.assertEqual(self.state.year, 1527)
        self.assertEqual(self.state.month, 2)
        self.assertEqual(self.state.turn, 2)

    def test_05_year_transition(self):
        """IT-012：年越し処理"""
        for _ in range(11):
            self.state.advance_turn()

        self.assertEqual(self.state.month, 12)

        self.state.advance_turn()

        self.assertEqual(self.state.year, 1528)
        self.assertEqual(self.state.month, 1)
        self.assertEqual(self.state.turn, 13)

    def test_06_multiple_turns(self):
        """IT-013：連続ターン進行"""
        for _ in range(24):
            self.state.advance_turn()

        self.assertEqual(self.state.year, 1529)
        self.assertEqual(self.state.month, 1)
        self.assertEqual(self.state.turn, 25)

    def test_07_data_independence(self):
        """IT-014：初期データの分離"""
        original_distance = self.routes[0]["distance"]

        self.state.castles["omi_004"]["troops"] = 0
        self.state.routes[0]["distance"] = 0

        self.assertEqual(
            self.castles["omi_004"]["troops"], 6000
        )

        self.assertEqual(
            self.routes[0]["distance"], original_distance
        )

        self.assertEqual(
            load_castles()["omi_004"]["troops"], 6000
        )

        self.assertEqual(
            load_routes()[0]["distance"], original_distance
        )

    def test_08_turn_log(self):
        """IT-015：ターン進行ログ"""
        self.state.advance_turn()

        self.assertIn(
            "[TURN 2] 1527年2月",
            self.log.getvalue()
        )

    def test_09_agriculture_order(self):
        """IT-019：農業開発予約"""
        result = self.state.order_development(
            "omi_004", "agriculture", "char_001"
        )

        self.assertTrue(result)

        self.assertEqual(
            self.state.pending_development["omi_004"],
            {"field": "agriculture", "character_id": "char_001"}
        )

        self.assertEqual(
            self.state.castles["omi_004"]["agriculture"],
            4500
        )

    def test_10_agriculture_development(self):
        """IT-020：農業開発の反映"""
        self.state.order_development(
            "omi_004", "agriculture", "char_001"
        )

        self.state.advance_turn()

        self.assertEqual(
            self.state.castles["omi_004"]["agriculture"],
            4590
        )

        self.assertFalse(self.state.pending_development)

    def test_11_commerce_development(self):
        """IT-021：商業開発"""
        self.state.order_development(
            "omi_004", "commerce", "char_001"
        )

        self.state.advance_turn()

        castle = self.state.castles["omi_004"]

        self.assertEqual(castle["commerce"], 3264)
        self.assertEqual(castle["agriculture"], 4500)

    def test_12_duplicate_order(self):
        """IT-022：重複命令の拒否"""
        self.assertTrue(
            self.state.order_development(
                "omi_004", "agriculture", "char_001"
            )
        )

        self.assertFalse(
            self.state.order_development(
                "omi_004", "agriculture", "char_001"
            )
        )

        self.assertFalse(
            self.state.order_development(
                "omi_004", "commerce", "char_001"
            )
        )

        self.assertEqual(
            len(self.state.pending_development), 1
        )

        self.state.advance_turn()

        self.assertTrue(
            self.state.can_develop(
                "omi_004", "commerce", "char_001"
            )
        )

    def test_13_multiple_castles(self):
        """IT-023：複数拠点の同時開発"""
        self.assertTrue(
            self.state.order_development(
                "omi_004", "agriculture", "char_001"
            )
        )

        self.assertTrue(
            self.state.order_development(
                "omi_002", "commerce", "char_002"
            )
        )

        self.assertEqual(
            len(self.state.pending_development), 2
        )

        self.state.advance_turn()

        self.assertEqual(
            self.state.castles["omi_004"]["agriculture"],
            4590
        )

        self.assertEqual(
            self.state.castles["omi_002"]["commerce"],
            1734
        )

    def test_14_agriculture_limit(self):
        """IT-024：農業開発上限"""
        for _ in range(13):

            self.assertTrue(
                self.state.order_development(
                    "omi_004", "agriculture", "char_001"
                )
            )

            self.state.advance_turn()

            self.assertLessEqual(
                self.state.castles["omi_004"]["agriculture"],
                5625
            )

        self.assertEqual(
            self.state.castles["omi_004"]["agriculture"],
            5625
        )

        self.assertFalse(
            self.state.order_development(
                "omi_004", "agriculture", "char_001"
            )
        )

    def test_15_commerce_limit(self):
        """IT-025：商業開発上限"""
        for _ in range(13):

            self.assertTrue(
                self.state.order_development(
                    "omi_004", "commerce", "char_001"
                )
            )

            self.state.advance_turn()

            self.assertLessEqual(
                self.state.castles["omi_004"]["commerce"],
                4000
            )

        self.assertEqual(
            self.state.castles["omi_004"]["commerce"],
            4000
        )

        self.assertFalse(
            self.state.order_development(
                "omi_004", "commerce", "char_001"
            )
        )

    def test_16_no_order(self):
        """IT-026：命令なしの進行"""
        before = deepcopy(self.state.castles)

        self.state.advance_turn()

        self.assertEqual(
            self.state.castles, before
        )

    def test_17_new_game_reset(self):
        """IT-017・028：ゲーム状態の再初期化"""
        self.state.order_development(
            "omi_004", "agriculture", "char_001"
        )

        self.state.advance_turn()

        self.state.order_development(
            "omi_004", "commerce", "char_001"
        )

        new_state = GameState(
            load_castles(), load_routes(), load_characters()
        )

        self.assertEqual(new_state.year, 1527)
        self.assertEqual(new_state.month, 1)
        self.assertEqual(new_state.turn, 1)

        self.assertEqual(
            new_state.castles["omi_004"]["agriculture"],
            4500
        )

        self.assertEqual(
            new_state.castles["omi_004"]["commerce"],
            3200
        )

        self.assertFalse(
            new_state.pending_development
        )

    def test_18_invalid_order(self):
        """IT-029：不正命令の拒否"""
        before = deepcopy(self.state.castles)

        self.assertFalse(
            self.state.order_development(
                "invalid_castle", "agriculture", "char_001"
            )
        )

        for field in ["troops", "durability", "invalid"]:

            self.assertFalse(
                self.state.order_development(
                    "omi_004", field, "char_001"
                )
            )

        self.assertFalse(
            self.state.pending_development
        )

        self.assertEqual(self.state.castles, before)

    def test_19_initial_value_protection(self):
        """IT-030：初期値の保護"""
        self.state.order_development(
            "omi_004", "agriculture", "char_001"
        )

        self.state.advance_turn()

        self.assertEqual(
            self.state.castles["omi_004"]["agriculture"],
            4590
        )

        self.assertEqual(
            self.state.initial_castles["omi_004"]["agriculture"],
            4500
        )

        self.assertEqual(
            self.castles["omi_004"]["agriculture"],
            4500
        )

        self.assertEqual(
            load_castles()["omi_004"]["agriculture"],
            4500
        )

    def test_20_development_log(self):
        """IT-031：内政ログ"""
        self.state.order_development(
            "omi_004", "agriculture", "char_001"
        )

        self.state.advance_turn()

        log = self.log.getvalue()

        self.assertIn(
            "[ORDER] 観音寺城：農業開発", log
        )

        self.assertIn(
            "[DEVELOPMENT] 観音寺城 農業：4500 → 4590",
            log
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
