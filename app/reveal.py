# Usage:
#   python -u reveal.py --debug-dir "." --verbose --config=../test-data/config.1.yaml ../test-data/output.1.txt message.txt
#   python -u reveal.py --debug-dir "." --verbose --config=../test-data/config.2.yaml ../test-data/output.2.txt message.txt

import argparse
import sys
import os
from pathlib import Path

CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper.whisperer import Revealer, Config
from whisper.config import load_config

def get_script_dir() -> Path:
    """Returns the path to the directory containing the script."""
    return Path(__file__).resolve().parent

if __name__ == '__main__':
    script_dir: Path = get_script_dir()
    default_config_path: str = script_dir.joinpath("config.yaml").__str__()
    default_debug_path: str = script_dir.joinpath("debug").__str__()

    # Parse the command line arguments
    parser = argparse.ArgumentParser(description='Reveal a text file hidden within another text file')
    parser.add_argument('--verbose',
                        dest='verbose_flag',
                        action='store_true',
                        help='activate verbose output')
    parser.add_argument('--config',
                        dest='config',
                        type=str,
                        required=False,
                        default=default_config_path,
                        help='path to the configuration file (default: "{}")'.format(default_config_path))
    parser.add_argument('--debug-dir',
                        dest='debug_dir',
                        type=str,
                        required=False,
                        default=default_debug_path,
                        help='path to the directory used to store DEBUG data (default: "{}")'.format(default_debug_path))
    parser.add_argument('murmur',
                        type=str,
                        help='path to the text file used as hiding place')
    parser.add_argument('output',
                        type=str,
                        help='path to the output file')

    args = parser.parse_args()
    verbose_flag: bool = args.verbose_flag
    murmur_path: str = args.murmur
    output_path: str = args.output
    config_path: str = args.config
    debug_dir: str = args.debug_dir

    config: Config = load_config(config_path)

    revealer = Revealer(config, murmur_path, output_path, verbose_flag, debug_path=debug_dir)
    revealer.reveal()
