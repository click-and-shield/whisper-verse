# Usage:
#   python -m unittest test_config.py

import tempfile
import unittest
import sys
import os

CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
INPUT_PATH: str = os.path.join(tempfile.gettempdir(), 'needle.txt')
sys.path.insert(0, SEARCH_PATH)

from whisper.config import load_config, Config


def set_input_file(path: str, content: str) -> None:
    with open(path, 'w') as f:
        f.write(content)

class TestConfig(unittest.TestCase):

    def test_load_config_1(self):
        input_text = """
first-lines: line1
request:
  # Parameters for constructing the LLM request to generate a data-masking sentence.
  # Note: The filler sentence uses terms specified by the "key-hide" keys defined below.
  system: "A"
  assistant: "B"
  user: "C"
  first_user: "D"
  last_user: "E"
cover-words:
  # These keys specify the terms used to embed data within the generated cover medium.
  - [Pastel-Pink, Baby-Blue, Mint-Green, Lavender, Peach, Pale-Yellow, Powder-Blue, Lilac, Soft-Coral, Sky-Blue]
  - [Rose, Tulip, Daisy, Lily, Violet, Peony, Iris, Poppy, Marigold]
  - [Forest, Desert, Tundra, Savannah, Grassland, Wetland, Ocean, Reef, Glacier, River]
"""
        try:
            set_input_file(INPUT_PATH, input_text)
            config: Config = load_config(INPUT_PATH)

            self.assertEqual(config.first_lines, "line1")
            self.assertEqual(config.request['system'], "A")
            self.assertEqual(config.request['assistant'], "B")
            self.assertEqual(config.request['user'], "C")
            self.assertEqual(config.request['first_user'], "D")
            self.assertEqual(config.request['last_user'], "E")

            excepted: list[str] = ["pastel-pink", "baby-blue", "mint-green", "lavender", "peach", "pale-yellow", "powder-blue", "lilac", "soft-coral", "sky-blue"]
            excepted.sort()
            config.cover_words[0].sort()
            self.assertEqual(len(config.cover_words[0]), len(excepted))
            self.assertEqual(config.cover_words[0], excepted)

            excepted: list[str] = ["rose", "tulip", "daisy", "lily", "violet", "peony", "iris", "poppy", "marigold"]
            excepted.sort()
            config.cover_words[1].sort()
            self.assertEqual(len(config.cover_words[1]), len(excepted))
            self.assertEqual(config.cover_words[1], excepted)

            excepted: list[str] = ["forest", "desert", "tundra", "savannah", "grassland", "wetland", "ocean", "reef", "glacier", "river"]
            excepted.sort()
            config.cover_words[2].sort()
            self.assertEqual(len(config.cover_words[2]), len(excepted))
            self.assertEqual(config.cover_words[2], excepted)

        finally:
            if os.path.exists(INPUT_PATH):
                os.remove(INPUT_PATH)

    def test_load_config_2(self):
        # key-hide: duplicate term
        input_text = """
first-lines: Botanical report.
request:
  # Parameters for constructing the LLM request to generate a data-masking sentence.
  # Note: The filler sentence uses terms specified by the "key-hide" keys defined below.
  system: "A"
  assistant: "B"
  user: "C"
  first_user: "D"
  last_user: "E"
cover-words:
  # These keys specify the terms used to embed data within the generated cover medium.
  - [Rose, Baby-Blue, Mint-Green, Lavender, Peach, Pale-Yellow, Powder-Blue, Lilac, Soft-Coral, Sky-Blue]
  - [Rose, Tulip, Daisy, Lily, Violet, Peony, Iris, Poppy, Marigold]
  - [Forest, Desert, Tundra, Savannah, Grassland, Wetland, Ocean, Reef, Glacier, River]
"""
        try:
            set_input_file(INPUT_PATH, input_text)
            self.assertRaises(ValueError, load_config, INPUT_PATH)
        finally:
            if os.path.exists(INPUT_PATH):
                os.remove(INPUT_PATH)

    def test_load_config_3(self):
        # key-hide: ont list of terms with one term
        input_text = """
first-lines: Botanical report.
request:
  # Parameters for constructing the LLM request to generate a data-masking sentence.
  # Note: The filler sentence uses terms specified by the "key-hide" keys defined below.
  system: "A"
  assistant: "B"
  user: "C"
  first_user: "D"
  last_user: "E"
cover-words:
  # These keys specify the terms used to embed data within the generated cover medium.
  - [Orange]
  - [Rose, Tulip, Daisy, Lily, Violet, Peony, Iris, Poppy, Marigold]
  - [Forest, Desert, Tundra, Savannah, Grassland, Wetland, Ocean, Reef, Glacier, River]
"""
        try:
            set_input_file(INPUT_PATH, input_text)
            self.assertRaises(ValueError, load_config, INPUT_PATH)
        finally:
            if os.path.exists(INPUT_PATH):
                os.remove(INPUT_PATH)

    def test_load_config_4(self):
        # key-hide: only one list of terms
        input_text = """
first-lines: Botanical report.
request:
  # Parameters for constructing the LLM request to generate a data-masking sentence.
  # Note: The filler sentence uses terms specified by the "key-hide" keys defined below.
  system: "A"
  assistant: "B"
  user: "C"
  first_user: "D"
  last_user: "E"
cover-words:
  # These keys specify the terms used to embed data within the generated cover medium.
  - [Orange, Baby-Blue, Mint-Green, Lavender, Peach, Pale-Yellow, Powder-Blue, Lilac, Soft-Coral, Sky-Blue]
"""
        try:
            set_input_file(INPUT_PATH, input_text)
            self.assertRaises(ValueError, load_config, INPUT_PATH)
        finally:
            if os.path.exists(INPUT_PATH):
                os.remove(INPUT_PATH)



if __name__ == '__main__':
    unittest.main()
