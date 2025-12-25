# Usage:
#    python3 -m unittest -v test_stegano_db.py

import json
from typing import Union, cast, Optional
import unittest
import os
import sys

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper.stegano_db import SteganoDb, Verse, VerseType, Bit

class TestSteganoDb(unittest.TestCase):

    def test_db(self):
        inputs: list[list[Union[str, int, list[str], Optional[VerseType], Optional[Bit]]]] = [
            ['V1', VerseType.HIDE, ["A", "B", "C"], ["D", "E", "F", "G", "H", "I"], "Prompt1", cast(Bit, 0)],
            ['V2', VerseType.FILL, ["D", "E", "F"], ["A", "B", "C", "G", "H", "I"], "Prompt2", None],
            ['V3', VerseType.HIDE, ["G", "H", "I"], ["A", "B", "C", "D", "E", "F"], "Prompt3", cast(Bit, 0)]
        ]
        db_path = os.path.abspath(os.path.join(CURRENT_DIR, 'db.sqlite3'))

        with SteganoDb(db_path) as file_db:
            for i in range(len(inputs)):
                v: list[Union[Optional[str], int, list[str], Optional[VerseType], Optional[Bit]]] = inputs[i]
                file_db.add_verse(i,
                                  cast(str,v[0]),
                                  cast(VerseType, v[1]),
                                  cast(list[str], v[2]),
                                  cast(list[str], v[3]),
                                  cast(str, v[4]),
                                  cast(Optional[Bit], v[5]))

            self.assertEqual(len(file_db), len(inputs))
            for i in range(len(inputs)):
                verse: Verse = file_db.get_verse_by_position(i)
                self.assertEqual(verse.position, i)
                self.assertEqual(verse.verse, cast(str, inputs[i][0]))
                self.assertEqual(verse.verse_type, cast(VerseType, inputs[i][1]))
                self.assertEqual(verse.combination, cast(list[str], inputs[i][2]))
                self.assertEqual(verse.prompt, cast(str, inputs[i][4]))
                self.assertEqual(verse.bit, cast(Optional[Bit], inputs[i][5]))

    def test_dump(self):
        inputs: list[list[Union[str, int, list[str], Optional[VerseType], Optional[Bit]]]] = [
            ['V1', VerseType.HIDE, ["A", "B", "C"], ["D", "E", "F", "G", "H", "I"], "Prompt1", cast(Bit, 0)],
            ['V2', VerseType.FILL, ["D", "E", "F"], ["A", "B", "C", "G", "H", "I"], "Prompt2", None],
            ['V3', VerseType.HIDE, ["G", "H", "I"], ["A", "B", "C", "D", "E", "F"], "Prompt3", cast(Bit, 0)]
        ]
        db_path = os.path.abspath(os.path.join(CURRENT_DIR, 'db.sqlite3'))

        with SteganoDb(db_path) as file_db:
            for i in range(len(inputs)):
                v:list[list[Union[str, int, list[str], Optional[VerseType], Optional[Bit]]]] = inputs[i]
                file_db.add_verse(i,
                                  cast(str,v[0]),
                                  cast(VerseType, v[1]),
                                  cast(list[str], v[2]),
                                  cast(list[str], v[3]),
                                  cast(str, v[4]),
                                  cast(Optional[Bit], v[5]))
            dump_path = os.path.abspath(os.path.join(CURRENT_DIR, 'dump.txt'))
            file_db.dump(os.path.abspath(dump_path))
            if os.path.exists(dump_path):
               os.remove(dump_path)


if __name__ == '__main__':
    unittest.main()
