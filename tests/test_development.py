import unittest
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO

from engine.data_loader import load_castles, load_routes, load_characters
from engine.game_state import GameState


class TestDevelopment(unittest.TestCase):
    def setUp(self):
        self.state = GameState(load_castles(), load_routes(), load_characters())
        self.log = StringIO()
        redirect = redirect_stdout(self.log)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def test_01_valid_actor(self):
        """IT-110：正常な担当武将指定"""
        self.assertTrue(self.state.can_develop('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))

    def test_02_missing_actor(self):
        """IT-111：担当者未指定の拒否"""
        self.assertFalse(self.state.order_development('omi_004', 'agriculture'))
        self.assertFalse(self.state.order_development('omi_004', 'agriculture', None))
        self.assertFalse(self.state.pending_development)

    def test_03_unknown_actor(self):
        """IT-112：存在しない武将の拒否"""
        self.assertFalse(self.state.order_development('omi_004', 'agriculture', 'char_999'))
        self.assertFalse(self.state.pending_development)

    def test_04_wrong_location(self):
        """IT-113：別拠点の武将の拒否"""
        self.assertFalse(self.state.order_development('omi_004', 'agriculture', 'char_002'))
        self.assertFalse(self.state.pending_development)

    def test_05_empty_castle(self):
        """IT-114：武将不在拠点の開発拒否"""
        self.assertEqual(self.state.get_characters_at_castle('omi_006'), [])
        for cid in self.state.characters:
            self.assertFalse(self.state.order_development('omi_006', 'commerce', cid))
        self.assertFalse(self.state.pending_development)

    def test_06_order_record(self):
        """IT-115：予約データの担当者記録"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertEqual(self.state.pending_development, {'omi_004': {'field': 'agriculture', 'character_id': 'char_001'}})
        self.assertIn('担当：六角定頼', self.log.getvalue())

    def test_07_no_immediate_development(self):
        """IT-116：予約時点では開発されない"""
        before = deepcopy(self.state.castles)
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertEqual(self.state.castles, before)

    def test_08_execute_order(self):
        """IT-117：ターン進行による開発"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.castles['omi_004']['agriculture'], 4590)
        self.assertFalse(self.state.pending_development)

    def test_09_actor_moved(self):
        """IT-118：担当武将移動時の実行取消"""
        before = deepcopy(self.state.castles)
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.set_character_castle('char_001', 'omi_006'))
        self.state.advance_turn()
        self.assertEqual(self.state.castles, before)
        self.assertFalse(self.state.pending_development)
        self.assertIn('[CANCEL]', self.log.getvalue())

    def test_10_invalid_order_no_mutation(self):
        """IT-119：不正命令によるデータ変更なし"""
        before = deepcopy((self.state.castles, self.state.characters, self.state.character_exp, self.state.pending_development))
        for args in [('omi_999', 'agriculture', 'char_001'), ('omi_004', 'troops', 'char_001'), ('omi_004', 'commerce', 'char_002')]:
            self.assertFalse(self.state.order_development(*args))
        self.assertEqual((self.state.castles, self.state.characters, self.state.character_exp, self.state.pending_development), before)

    def test_11_duplicate_castle(self):
        """IT-120：同一拠点への重複予約拒否"""
        self.assertTrue(self.state.order_development('omi_002', 'agriculture', 'char_002'))
        before = deepcopy(self.state.pending_development)
        self.assertFalse(self.state.order_development('omi_002', 'commerce', 'char_003'))
        self.assertEqual(self.state.pending_development, before)

    def test_12_multiple_castles(self):
        """IT-121：異なる武将による複数拠点開発"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.order_development('omi_002', 'commerce', 'char_002'))
        self.state.advance_turn()
        self.assertEqual(self.state.castles['omi_004']['agriculture'], 4590)
        self.assertEqual(self.state.castles['omi_002']['commerce'], 1734)
        self.assertFalse(self.state.pending_development)

    def test_13_next_turn_order(self):
        """IT-122：ターン進行後の再予約"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertTrue(self.state.order_development('omi_004', 'commerce', 'char_001'))

    def test_14_development_limit(self):
        """IT-123：開発上限到達時の予約拒否"""
        for field in ('agriculture', 'commerce'):
            self.state.castles['omi_004'][field] = self.state.get_development_limit('omi_004', field)
            self.assertFalse(self.state.can_develop('omi_004', field, 'char_001'))
            self.assertFalse(self.state.order_development('omi_004', field, 'char_001'))
        self.assertFalse(self.state.pending_development)

    def test_15_no_exp_on_reservation(self):
        """IT-124：予約時点では経験値なし（仕様更新）"""
        before = deepcopy(self.state.character_exp)
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertEqual(self.state.character_exp, before)

    def test_16_agriculture_exp(self):
        """IT-168：農業開発で掌握経験値を付与"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp['char_001']['control'], 20)

    def test_17_commerce_exp(self):
        """IT-169：商業開発で民政経験値を付与"""
        self.assertTrue(self.state.order_development('omi_004', 'commerce', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp['char_001']['civil'], 20)

    def test_18_exp_independence(self):
        """IT-170：他武将・他技能への影響なし"""
        expected = deepcopy(self.state.character_exp)
        expected['char_001']['control'] = 20
        expected['char_002']['civil'] = 20
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.order_development('omi_002', 'commerce', 'char_002'))
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp, expected)

    def test_19_cancel_no_exp(self):
        """IT-171：担当者不在による取消時は経験値なし"""
        before = deepcopy(self.state.character_exp)
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.set_character_castle('char_001', 'omi_006'))
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp, before)

    def test_20_zero_development(self):
        """IT-172：実行時に上限到達済みなら経験値なし"""
        before = deepcopy(self.state.character_exp)
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        limit = self.state.get_development_limit('omi_004', 'agriculture')
        self.state.castles['omi_004']['agriculture'] = limit
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp, before)
        self.assertEqual(self.state.castles['omi_004']['agriculture'], limit)

    def test_21_partial_development(self):
        """IT-173：上限直前の開発でも経験値20"""
        limit = self.state.get_development_limit('omi_004', 'agriculture')
        self.state.castles['omi_004']['agriculture'] = limit - 1
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.castles['omi_004']['agriculture'], limit)
        self.assertEqual(self.state.character_exp['char_001']['control'], 20)

    def test_22_level_up(self):
        """IT-174：5回の農業開発でLv.5からLv.6へ"""
        for _ in range(5):
            self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
            self.state.advance_turn()
        self.assertEqual(self.state.characters['char_001']['control'], 6)
        self.assertEqual(self.state.character_exp['char_001']['control'], 0)

    def test_23_max_level(self):
        """IT-175：最大レベルでも開発可能、経験値なし"""
        self.state.characters['char_001']['control'] = self.state.MAX_SKILL_LEVEL
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.castles['omi_004']['agriculture'], 4590)
        self.assertEqual(self.state.characters['char_001']['control'], self.state.MAX_SKILL_LEVEL)
        self.assertEqual(self.state.character_exp['char_001']['control'], 0)

    def test_24_no_duplicate_exp(self):
        """IT-176：予約なしの翌月には経験値を再付与しない"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        before = deepcopy(self.state.character_exp)
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp, before)

    def test_25_invalid_order_no_exp(self):
        """IT-177：不正命令では経験値なし"""
        before = deepcopy(self.state.character_exp)
        self.assertFalse(self.state.order_development('omi_004', 'agriculture', 'char_002'))
        self.state.advance_turn()
        self.assertEqual(self.state.character_exp, before)


if __name__ == '__main__':
    unittest.main(verbosity=2)
