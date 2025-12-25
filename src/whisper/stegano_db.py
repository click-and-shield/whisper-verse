# Usage:
#   python3 ../src/whisper/stegano_db.py debug/stegano-db.sqlite debug/stegano-db.txt
import json
from typing import Optional, Generator
import os
import sqlite3
from pathlib import Path
from dataclasses import dataclass

if __name__ == '__main__':
    import sys
    CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
    SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir))
    sys.path.insert(0, SEARCH_PATH)
    from whisper.rand_tools import RandTools
    from whisper.types import VerseType, Bit
else:
    from .rand_tools import RandTools
    from .types import VerseType, Bit, Status

@dataclass
class Verse:
    position: int
    verse: str
    verse_type: VerseType
    combination: list[str]
    exclusions: list[str]
    bit: Optional[Bit] = None # only for HIDE verses
    prompt: Optional[str] = None # only for HIDE verses
    status: Status = Status.UNINITIALIZED

class SteganoDb:

    def __init__(self, db_path: Optional[str] = None, init: bool = True):
        if db_path is None:
            db_path = 'file-db-' + RandTools.random_string(10) + '.sqlite'
        self.db_file_path: Path = Path(db_path)
        self.db = sqlite3.connect(db_path)
        if init:
            cursor = self.db.cursor()
            try:
                cursor.execute("""CREATE TABLE IF NOT EXISTS t ("idx" INTEGER PRIMARY KEY,
                                                                "position" INTEGER NOT NULL,
                                                                "verse" TEXT NOT NULL,
                                                                "type" TEXT NOT NULL,
                                                                "combination" TEXT NOT NULL,
                                                                "exclusions" TEXT NOT NULL,
                                                                "prompt" TEXT NOT NULL,
                                                                "bit" integer DEFAULT NULL,
                                                                "status" TEXT DEFAULT "-")
                               """)
            finally:
                cursor.close()
        self.db.commit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.destroy()

    def close(self) -> None:
        self.db.close()
        self.db = None

    def destroy(self) -> None:
        if not self.db_file_path.exists():
            return
        self.db.close()
        try:
            os.remove(self.db_file_path)
        except PermissionError:
            print("Unable to remove file: " + str(self.db_file_path), flush=True)
        self.db = None

    def add_verse(self, position: int, verse: str, verse_type: VerseType, required: list[str], excluded: list[str], prompt: str, bit: Optional[Bit]=None) -> None:
        cursor = self.db.cursor()
        try:
            cursor.execute('INSERT INTO t ("position", "verse", "type", "combination", "exclusions", "prompt", "bit", "status")'
                           'VALUES (?, ?, ?, ?, ?, ?, ?, ?)', (position, verse, verse_type.value, json.dumps(required), json.dumps(excluded), prompt, bit, Status.UNINITIALIZED.value))
        finally:
            cursor.close()
        self.db.commit()

    def set_verse(self, position: int, verse: str, required: list[str], excluded: list[str], prompt: str, status: Status = Status.UNINITIALIZED) -> None:
        cursor = self.db.cursor()
        try:
            cursor.execute('UPDATE t SET "verse"=?, "combination"=?, "exclusions"=?, "prompt"=?, "status"=? WHERE "position"=?', (verse, json.dumps(required), json.dumps(excluded), prompt, status.value, position))
        finally:
            cursor.close()
        self.db.commit()

    def get_verse_by_position(self, position: int) -> Verse:
        cursor = self.db.cursor()
        try:
            row = cursor.execute('SELECT "idx", "position", "verse", "type", "combination", "exclusions", "bit", "prompt", "status" FROM t WHERE "position"=?', (position,)).fetchone()
            if row is None:
                raise ValueError("Invalid position: {}".format(position))
        finally:
            cursor.close()
        return Verse(position=row[1], verse=row[2], verse_type=VerseType(row[3]), combination=json.loads(row[4]), exclusions=json.loads(row[5]), bit=row[6], prompt=row[7], status=row[8])

    def __len__(self) -> int:
        cursor = self.db.cursor()
        try:
            count: int = cursor.execute("SELECT COUNT(*) FROM t").fetchone()[0]
        finally:
            cursor.close()
        return count

    def get_verse_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("verse")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_combination_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("combination")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_exclusions_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("exclusions")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_type_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("type")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_prompt_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("prompt")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_status_max_length(self) -> int:
        cursor = self.db.cursor()
        try:
            m: int = cursor.execute('SELECT max(length("status")) FROM t').fetchone()[0]
        finally:
            cursor.close()
        return m

    def get_verses(self) -> Generator[Verse, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "position", "verse", "type", "combination", "exclusions", "bit", "prompt", "status" FROM t ORDER BY "position"'):
                yield Verse(position=row[0], verse=row[1], verse_type=VerseType(row[2]), combination=json.loads(row[3]), exclusions=json.loads(row[4]), bit=row[5], prompt=row[6], status=row[7])
        finally:
            cursor.close()

    def get_invalid_verses(self) -> Generator[Verse, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "position", "verse", "type", "combination", "exclusions", "bit", "prompt" FROM t WHERE "status"=? ORDER BY "position"', (Status.ERROR.value,)):
                yield Verse(position=row[0], verse=row[1], verse_type=VerseType(row[2]), combination=json.loads(row[3]), exclusions=json.loads(row[4]), bit=row[5], prompt=row[6])
        finally:
            cursor.close()

    def set_status(self, position: int, status: Status) -> None:
        cursor = self.db.cursor()
        try:
            cursor.execute('UPDATE t SET "status"=? WHERE "position"=?', (status.value, position,))
        finally:
            cursor.close()
        self.db.commit()

    def dump(self, path: str):
        t_position: str = 'position'
        t_verse: str = 'verse'
        t_type: str = 'type'
        t_combination: str = 'combination'
        t_exclusions: str = 'exclusions'
        t_bit: str = 'bit'
        t_prompt: str = 'prompt'
        t_status: str = 'status'

        max_verse_length: int = max(self.get_verse_max_length(), len(t_verse))
        max_type_length: int = max(self.get_type_max_length(), len(t_type))
        max_combination_length: int = max(self.get_combination_max_length(), len(t_combination))
        max_exclusions_length: int = max(self.get_exclusions_max_length(), len(t_exclusions))
        max_prompt_length: int = max(self.get_prompt_max_length(), len(t_prompt))
        max_status_length: int = max(self.get_status_max_length(), len(t_status))
        cursor = self.db.cursor()
        try:
            with open(path, 'w') as f:
                res = cursor.execute('SELECT "position", "verse", "type", "combination", "exclusions", "bit", "prompt", "status" FROM t ORDER BY "position"')

                print('| %-*s | %-*s | %-*s | %-*s | %-*s | %-*s | %-*s | %-*s |' % (
                        len(t_position), t_position,
                        max_verse_length, t_verse,
                        max_type_length, t_type,
                        len(t_bit), t_bit,
                        max_combination_length, t_combination,
                        max_exclusions_length, t_exclusions,
                        max_prompt_length, t_prompt,
                        max_status_length, t_status),
                        file=f)
                print('|%s|%s|%s|%s|%s|%s|%s|%s|' % (
                        (len(t_position)+2) * '-',
                        (max_verse_length+2) * '-',
                        (max_type_length+2) * '-',
                        (len(t_bit)+2) * '-',
                        (max_combination_length+2) * '-',
                        (max_exclusions_length+2) * '-',
                        (max_prompt_length+2) * '-',
                        (max_status_length+2) * '-'
                ), file=f)


                while True:
                    row = res.fetchone()
                    if row is None:
                        break
                    position: int = row[0]
                    verse: str = row[1]
                    verse_type: str = row[2]
                    combination: str = row[3]
                    exclusions: str = row[4]
                    bit: Optional[Bit] = row[5]
                    prompt: Optional[str] = row[6]
                    status: str = row[7]
                    print('| %-*d | %-*s | %-*s | %-*s | %-*s | %-*s | %-*s | %-*s |' % (len(t_position), position,
                                                                                         max_verse_length, verse,
                                                                                         max_type_length, verse_type,
                                                                                         len(t_bit), bit.__str__() if bit is not None else '',
                                                                                         max_combination_length, combination,
                                                                                         max_exclusions_length, exclusions,
                                                                                         max_prompt_length, prompt if prompt is not None else '',
                                                                                         max_status_length, status), file=f)
        finally:
            cursor.close()


if __name__ == '__main__':
    import argparse

    # Parse the command line arguments
    parser = argparse.ArgumentParser(description='Dump a steganographic database')
    parser.add_argument('database',
                        type=str,
                        help='path to the database file')
    parser.add_argument('output',
                        type=str,
                        help='path to the output file')

    args = parser.parse_args()
    database_path: str = args.database
    output_path: str = args.output
    db = SteganoDb(db_path=database_path, init=False)
    print('Generating dump into "{}"'.format(output_path))
    db.dump(output_path)
