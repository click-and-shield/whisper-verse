from dataclasses import dataclass
import yaml
from .conversion import Conversion

@dataclass
class Config:
    request: dict[str, str]
    first_lines: str
    cover_words: list[list[str]]
    verbose: bool = False
    dry_run: bool = False
    debug: bool = False
    debug_dir: str = ""

def load_config(file_path: str) -> Config:
    """
    Loads configuration from a YAML file and validates required fields.

    This function reads the specified YAML file, ensures it parses into a
    dictionary, and verifies that it contains the mandatory 'task' and 'key-hide' keys.

    :param file_path: The path to the YAML configuration file.
    :return: A Config object populated with data from the file.
    :raises ValueError: If the file content is not a dictionary or if required keys are missing.
    """
    conf: dict
    with open(file_path) as stream:
        conf = yaml.safe_load(stream)
    # Validation
    if not isinstance(conf, dict):
        raise ValueError("Config file must represent a dictionary.")
    if ('request' not in conf or
        'cover-words' not in conf or
        'first-lines' not in conf):
        raise ValueError("Config file must contain 'first-lines', 'request', and 'cover-words' keys.")
    if not isinstance(conf['first-lines'], str):
        raise ValueError("'first-line' must be a dictionary.")
    if not isinstance(conf['request'], dict):
        raise ValueError("'request' must be a dictionary.")
    if not isinstance(conf['cover-words'], list):
        raise ValueError("'cover-words' must be a list.")

    param_name = 'request'
    expected_keys: list[str] = ['system', 'assistant', 'user', 'first_user', 'last_user']
    expected_keys.sort()
    users: list[str] = []
    keys: dict[str, str] = conf[param_name]
    for user, task in keys.items():
        if not isinstance(user, str):
            raise ValueError("{}: each 'user' must be a string.".format(param_name))
        if not (isinstance(task, str) or task is None):
            raise ValueError("{}: each '{}[user]' (see {}) must be a string or null.".format(param_name, user, param_name))
        users.append(user)
    users.sort()
    if users != expected_keys:
        raise ValueError("{}: expected keys are {}, found {}".format(param_name, expected_keys, users))

    # Convert all cover words to lowercase
    param_name: str = 'cover-words'
    for i in range(len(conf[param_name])):
        for j in range(len(conf[param_name][i])):
            conf[param_name][i][j] =  conf[param_name][i][j].lower()

    all_words: list[str] = []
    lists_words: list[list[str]] = conf[param_name]
    if not isinstance(lists_words, list):
        raise ValueError("{}: must be a list (of list of words).".format(param_name))
    if len(lists_words) < 2:
        raise ValueError("{}: must contain at least two lists (of words).".format(param_name))
    for list_words in lists_words:
        if not isinstance(list_words, list):
            raise ValueError("{}: each element in a list of lists (of words) must be a list (of words).".format(param_name))
        if len(list_words) < 2:
            raise ValueError("{}: each list of terms must contain at least two words.".format(param_name))
        list_words.sort()
        all_words.extend(list_words)

    # Make sure there are no duplicates in all lists
    if len(set(all_words)) != len(all_words):
        intersection = set(all_words) & set(all_words)
        raise ValueError("{}: all lists must not contain duplicates ({}).".format(all_words, ', '.join(intersection)))

    return Config(conf['request'], conf['first-lines'], conf['cover-words'])
