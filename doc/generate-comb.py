import itertools
import random
from typing import TypeVar

T = TypeVar("T")

def shuffle(liste: list[T], seed: int = 42) -> list[T]:
    clone = liste.copy()
    rnd = random.Random(seed)
    rnd.shuffle(clone)
    return clone


def generate_combinations(lists_of_lists_of_terms: list[list[str]]) -> list[list[str]]:
    l: list[list[str]] = [list(t) for t in itertools.product(*lists_of_lists_of_terms)]
    for i in range(len(l)):
        l[i].sort()
    return l

words: list[list[str]] = [
    ["Pastel-Pink", "Baby-Blue", "Mint-Green", "Lavender", "Peach", "Pale-Yellow", "Powder-Blue", "Lilac", "Soft-Coral", "Sky-Blue"],
    ["Rose", "Tulip", "Daisy", "Lily", "Orchid", "Violet", "Peony", "Iris", "Poppy", "Marigold"],
    ["Forest", "Desert", "Tundra", "Savannah", "Grassland", "Wetland", "Ocean", "Reef", "Glacier", "River"]
]

combinations: list[list[str]] =  shuffle(generate_combinations(words))

count: int = 0
print("|%-3s|%-4s|%s|%s|%s|" % ('-'*5, '-'*6, '-'*16, '-'*16, '-'*17))
for c in combinations:
    c = [ "%-15s" % e for e in c ]
    parity: int = count % 2
    print("| %-3d | %-4s | %s |" % (count, "odd" if parity == 1 else "even", "| ".join(c)))
    count += 1