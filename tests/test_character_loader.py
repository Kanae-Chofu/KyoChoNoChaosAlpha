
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

        patcher = patch(
            'engine.data_loader.DATA_DIR',
            self.directory
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        self.columns = [
            'character_id',
            'name',
            'castle_id',
            'melee',
            'ranged',
            'civil',
            'control',
            'military',
            'diplomacy'
        ]

        self.row = [
            'char_test',
            '検査用武将',
            'omi_001',
            5, 5, 5, 5, 5, 5
        ]

        # テスト用の拠点CSVを作成
        with (self.directory / 'castles.csv').open(
            'w', encoding='utf-8-sig', newline=''
        ) as f:
            writer = csv.writer(f)

            writer.writerow([
                'castle_id',
                'name',
                'province',
                'agriculture',
                'commerce',
                'troops',
                'durability'
            ])

            writer.writerow([
                'omi_001',
                '検査用城',
                '近江',
                1000, 1000, 1000, 1000
            ])

    def write_csv(self, rows, columns=None):
        with (self.directory / 'characters.csv').open(
            'w', encoding='utf-8-sig', newline=''
        ) as f:
            writer = csv.writer(f)
            writer.writerow(
                self.columns if columns is None else columns
            )
            writer.writerows(rows)

    def reject_values(self, index, values):
        for value in values:
            with self.subTest(value=value):
                row = self.row.copy()
                row[index] = value

                self.write_csv([row])

                with self.assertRaises(ValueError):
                    load_characters()

    # ========================================
    # Ver.0.4 武将CSV・熟練度検査
    # ========================================

    def test_01_valid_data(self):
        """IT-067：正常な武将CSV"""
        self.write_csv([self.row])

        characters = load_characters()

        self.assertEqual(len(characters), 1)

        character = characters['char_test']

        self.assertEqual(character['name'], self.row[1])

        for skill in self.columns[3:]:
            self.assertIs(type(character[skill]), int)
            self.assertEqual(character[skill], 5)

    def test_02_level_boundaries(self):
        """IT-068：熟練度の正常境界値"""
        row = self.row.copy()
        row[3:5] = [1, 50]

        self.write_csv([row])

        character = load_characters()['char_test']

        self.assertEqual(character['melee'], 1)
        self.assertEqual(character['ranged'], 50)

    def test_03_level_below_minimum(self):
        """IT-069：熟練度の下限違反"""
        self.reject_values(3, [0, -1, -100])

    def test_04_level_above_maximum(self):
        """IT-070：熟練度の上限違反"""
        self.reject_values(3, [51, 100, 9999])

    def test_05_non_integer_level(self):
        """IT-071：整数以外の熟練度"""
        self.reject_values(3, ['abc', '5.5', '', '五'])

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
        for row in [
            self.row[:-1],
            self.row + [999]
        ]:
            with self.subTest(row=row):
                self.write_csv([row])

                with self.assertRaises(ValueError):
                    load_characters()

    def test_11_duplicate_column(self):
        """IT-077：列名の重複"""
        self.write_csv(
            [self.row + [5]],
            self.columns + ['melee']
        )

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

        row[:2] = [
            ' char_test ',
            ' 検査用武将 '
        ]

        self.write_csv([row])

        character = load_characters()['char_test']

        self.assertEqual(
            character['character_id'],
            'char_test'
        )

        self.assertEqual(
            character['name'],
            '検査用武将'
        )

    def test_15_duplicate_normalized_id(self):
        """IT-081：空白除去後のID重複"""
        second = self.row.copy()
        second[0] = ' char_test '

        self.write_csv([self.row, second])

        with self.assertRaises(ValueError):
            load_characters()

    # ========================================
    # Ver.0.5 武将所在拠点検査
    # ========================================

    def test_16_valid_castle_id(self):
        """IT-082：所在拠点の正常読み込み"""
        self.write_csv([self.row])

        character = load_characters()['char_test']

        self.assertEqual(
            character['castle_id'],
            'omi_001'
        )

    def test_17_unknown_castle_id(self):
        """IT-083：存在しない所在拠点の拒否"""
        self.reject_values(
            2,
            ['omi_999', 'unknown']
        )

    def test_18_empty_castle_id(self):
        """IT-084：所在拠点IDの空欄拒否"""
        self.reject_values(2, ['', '   '])

    def test_19_missing_castle_column(self):
        """IT-085：所在拠点列の欠損"""
        columns = self.columns.copy()
        row = self.row.copy()

        columns.remove('castle_id')
        row.pop(2)

        self.write_csv([row], columns)

        with self.assertRaises(ValueError):
            load_characters()

    def test_20_castle_id_whitespace(self):
        """IT-089：所在拠点IDの空白除去"""
        row = self.row.copy()
        row[2] = ' omi_001 '

        self.write_csv([row])

        character = load_characters()['char_test']

        self.assertEqual(
            character['castle_id'],
            'omi_001'
        )


if __name__ == '__main__':
    unittest.main()
