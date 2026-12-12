import unittest
from engine.data_loader import load_castles, load_routes, load_characters
from engine.game_state import GameState


class TestCharacterAction(unittest.TestCase):
    def setUp(self):
        self.state = GameState(load_castles(), load_routes(), load_characters())

    def test_01_initial(self):
        """IT-143：初期状態では全武将が行動可能"""
        self.assertEqual(self.state.acted_characters, set())
        for cid in self.state.characters:
            self.assertTrue(self.state.can_character_act(cid))

    def test_02_consume(self):
        """IT-144：正常な予約による行動枠消費"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertEqual(self.state.acted_characters, {'char_001'})
        self.assertFalse(self.state.can_character_act('char_001'))

    def test_03_repeat(self):
        """IT-145：同一武将の再行動拒否"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.process_development()
        self.assertFalse(self.state.can_develop('omi_004', 'commerce', 'char_001'))
        self.assertFalse(self.state.order_development('omi_004', 'commerce', 'char_001'))

    def test_04_move(self):
        """IT-146：所在変更による行動制限の回避防止"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.set_character_castle('char_001', 'omi_006'))
        self.assertFalse(self.state.order_development('omi_006', 'commerce', 'char_001'))
        self.assertNotIn('omi_006', self.state.pending_development)

    def test_05_other_actor(self):
        """IT-147：別武将の行動への影響なし"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.can_character_act('char_002'))
        self.assertTrue(self.state.order_development('omi_002', 'commerce', 'char_002'))
        self.assertEqual(self.state.acted_characters, {'char_001', 'char_002'})

    def test_06_invalid(self):
        """IT-148：不正命令による行動枠消費なし"""
        for args in [('omi_999', 'agriculture', 'char_001'), ('omi_004', 'troops', 'char_001'), ('omi_002', 'commerce', 'char_001'), ('omi_004', 'commerce', None)]:
            self.assertFalse(self.state.order_development(*args))
        self.assertEqual(self.state.acted_characters, set())
        self.assertTrue(self.state.order_development('omi_002', 'agriculture', 'char_002'))
        self.assertFalse(self.state.order_development('omi_002', 'commerce', 'char_003'))
        self.assertTrue(self.state.can_character_act('char_003'))
        self.state.castles['omi_004']['agriculture'] = self.state.get_development_limit('omi_004', 'agriculture')
        self.assertFalse(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertEqual(self.state.acted_characters, {'char_002'})

    def test_07_reset_month(self):
        """IT-149：翌月の行動枠回復"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.state.advance_turn()
        self.assertEqual(self.state.acted_characters, set())
        self.assertTrue(self.state.order_development('omi_004', 'commerce', 'char_001'))

    def test_08_unknown(self):
        """IT-150：存在しない武将の行動拒否"""
        for cid in ('char_999', None):
            self.assertFalse(self.state.can_character_act(cid))
            self.assertFalse(self.state.order_development('omi_004', 'agriculture', cid))
        self.assertEqual(self.state.acted_characters, set())

    def test_09_new_game(self):
        """IT-151：新規ゲームでの行動状態初期化"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        new_state = GameState(load_castles(), load_routes(), load_characters())
        self.assertEqual(new_state.acted_characters, set())
        self.assertTrue(new_state.can_character_act('char_001'))
        self.assertFalse(self.state.can_character_act('char_001'))

    def test_10_cancel(self):
        """IT-152：命令取消時の行動枠管理"""
        self.assertTrue(self.state.order_development('omi_004', 'agriculture', 'char_001'))
        self.assertTrue(self.state.set_character_castle('char_001', 'omi_006'))
        self.state.process_development()
        self.assertEqual(self.state.castles['omi_004']['agriculture'], 4500)
        self.assertFalse(self.state.pending_development)
        self.assertFalse(self.state.can_character_act('char_001'))
        self.state.advance_turn()
        self.assertTrue(self.state.can_character_act('char_001'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
