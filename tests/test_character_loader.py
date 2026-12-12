import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from engine.data_loader import load_characters


class TestCharacterLoader(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        patcher = patch('engine.data_loader.DATA_DIR', self.directory)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.columns = ['character_id', 'name', 'melee', 'ranged', 'civil', 'control', 'military', 'diplomacy']
        self.row = ['char_test', '検査用武将', 5, 5, 5, 5, 5, 5]

    def write_csv(self, rows, columns=None):
        with (self.directory / 'characters.csv').open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(self.columns if columns is None else columns)
            writer.writerows(rows)

    def reject_values(self, index, values):
        for value in values:
            with self.subTest(value=value):
                row = self.row.copy()
                row[index] = value
                self.write_csv([row])
                with self.assertRaises(ValueError):
                    load_characters()

    def test_01_valid_data(self):
        """IT-067：正常な武将CSV"""
        self.write_csv([self.row])
        characters = load_characters()
        self.assertEqual(len(characters), 1)
        character = characters['char_test']
        self.assertEqual(character['name'], self.row[1])
        for skill in self.columns[2:]:
            self.assertIs(type(character[skill]), int)
            self.assertEqual(character[skill], 5)

    def test_02_level_boundaries(self):
        """IT-068：熟練度の正常境界値"""
        row = self.row.copy()
        row[2:4] = [1, 50]
        self.write_csv([row])
        character = load_characters()['char_test']
        self.assertEqual(character['melee'], 1)
        self.assertEqual(character['ranged'], 50)

    def test_03_level_below_minimum(self):
        """IT-069：熟練度の下限違反"""
        self.reject_values(2, [0, -1, -100])

    def test_04_level_above_maximum(self):
        """IT-070：熟練度の上限違反"""
        self.reject_values(2, [51, 100, 9999])

    def test_05_non_integer_level(self):
        """IT-071：整数以外の熟練度"""
        self.reject_values(2, ['abc', '5.5', '', '五'])

    def test_06_duplicate_character_id(self):
        """IT-072：武将IDの重複"""
        second = self.row.copy()
        second[1] = '別の武将'
        self.write_csv([self.row, second])
        with self.assertRaises(ValueError):
            load_characters()

    def test_07_empty_character_id(self):
        """IT-073：武将IDの空欄"""
        self.reject_values(0, ['', '   '])

    def test_08_empty_character_name(self):
        """IT-074：武将名の空欄"""
        self.reject_values(1, ['', '   '])

    def test_09_missing_column(self):
        """IT-075：必須列の欠損"""
        for index, column in enumerate(self.columns):
            with self.subTest(column=column):
                columns = self.columns.copy()
                row = self.row.copy()
                columns.pop(index)
                row.pop(index)
                self.write_csv([row], columns)
                with self.assertRaises(ValueError):
                    load_characters()

    def test_10_invalid_row_length(self):
        """IT-076：列数の不一致"""
        for row in [self.row[:-1], self.row + [999]]:
            with self.subTest(row=row):
                self.write_csv([row])
                with self.assertRaises(ValueError):
                    load_characters()

    def test_11_duplicate_column(self):
        """IT-077：列名の重複"""
        self.write_csv([self.row + [5]], self.columns + ['melee'])
        with self.assertRaises(ValueError):
            load_characters()

    def test_12_empty_data(self):
        """IT-078：武将データなし"""
        self.write_csv([])
        with self.assertRaises(ValueError):
            load_characters()

    def test_13_missing_file(self):
        """IT-079：CSVファイル不存在"""
        with self.assertRaises(FileNotFoundError):
            load_characters()

    def test_14_whitespace_normalization(self):
        """IT-080：ID・武将名の空白除去"""
        row = self.row.copy()
        row[:2] = [' char_test ', ' 検査用武将 ']
        self.write_csv([row])
        character = load_characters()['char_test']
        self.assertEqual(character['character_id'], 'char_test')
        self.assertEqual(character['name'], '検査用武将')

    def test_15_duplicate_normalized_id(self):
        """IT-081：空白除去後のID重複"""
        second = self.row.copy()
        second[0] = ' char_test '
        self.write_csv([self.row, second])
        with self.assertRaises(ValueError):
            load_characters()


if __name__ == '__main__':
    unittest.main(verbosity=2)
