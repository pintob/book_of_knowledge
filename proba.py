import random
from collections import Counter

import json
import os
import argparse
import random

from diskcache import Cache
cache = Cache(".cache")

class Deck:
    def __init__(self, decklist: list[str]):
        self.dl = decklist * 1 # copy but i'm lasy

    def shuffle(self):
        random.shuffle(self.dl)

    def draw(self) -> str:
        return self.dl.pop()

def hand_is_good(hand, ideal_hands):
    hand_counts = Counter(hand)
    for pattern in ideal_hands:
        pattern_counts = Counter(pattern)
        if all(hand_counts[card] >= need for card, need in pattern_counts.items()):
            return True
    return False

@cache.memoize()
def consistency_with_gamble(
    deckcount,
    ratios,
    names,
    ideal_hands,
    dark_names,          # list of card names that are DARK monsters
    gamble_name='gamble',
    num_hands=100000
):
    # make local copies so we don't mutate your originals
    ratios = ratios.copy()
    names = names.copy()

    # fill deck to deckcount with 'blank' like you do
    blanks = deckcount - sum(ratios)
    if blanks < 0:
        raise ValueError("ratios add up to more than deckcount")
    if blanks > 0:
        ratios.append(blanks)
        names.append('blank')

    # build deck
    deckList = []
    j = 0
    for val in ratios:
        for _ in range(val):
            deckList.append(names[j])
        j += 1

    base_good = 0          # good before gamble
    gamble_rescues = 0     # bad opener that becomes good thanks to gamble

    for i in range(num_hands):
        if(i % 10000 == 0):
            print(f"\rLoading: {round((i/num_hands) * 100, 2)}%", end="", flush=True)

        deck = Deck(deckList)
        deck.shuffle()
        # draw opening hand
        opening_hand = [deck.draw() for _ in range(5)]
        # 0) check si pot of greed (extravagance)

        if("SP:greed" in opening_hand):
            drawn_two = [deck.draw() for _ in range(2)]
            opening_hand.extend(drawn_two)
            opening_hand.remove("SP:greed")
            

        # 1) normal consistency check
        if hand_is_good(opening_hand, ideal_hands):
            base_good += 1
            continue  # don't let gamble double-count this hand

        # 2) try to use gamble only if it can be used "safely"
        if gamble_name not in opening_hand:
            continue

        # need at least 1 DARK already in hand to avoid punting the whole hand
        if not any(card in dark_names for card in opening_hand):
            continue

        # 3) simulate resolving exactly ONE gamble

        # remaining deck = full deck minus the 5 cards we drew

        drawn_two = [deck.draw() for _ in range(2)]
        opening_hand.extend(drawn_two)
        opening_hand.remove(gamble_name)

        # now we must banish 1 DARK from our hand
        darks_in_hand = [c for c in opening_hand if c in dark_names]
        if not darks_in_hand:
            # you wouldn't realistically activate gamble here in real play,
            # but for safety treat as "not rescued"
            continue

        # banish one DARK (for the sim, just remove the first one)
        opening_hand.remove(darks_in_hand[0])

        # check if the *post-gamble* hand is now good
        if hand_is_good(opening_hand, ideal_hands):
            gamble_rescues += 1

    total_good = base_good + gamble_rescues
    total_consistency = total_good / num_hands
    base_only = base_good / num_hands


    return total_consistency, base_only


def process(parameter: str):
     dico = json.loads(parameter)
     sorted_name_ratio = sorted(dico["name"], key=lambda x: x[0])
     return consistency_with_gamble(
        dico["deckcount"],
        [pair[1] for pair in sorted_name_ratio],
        [pair[0] for pair in sorted_name_ratio],
        sorted(dico["ideal_hands"]),
        sorted(dico["dark_names"]),
        dico["gamble_name"],
        num_hands=1_000_000
    )

def processFile(file: str):
    with open("data/" + args.file) as f:
        parameter = f.read()
    base, total = process(parameter)
    print("\r", end="", flush=True) # reset flush
    print("Base consistency (no allure):", base)
    print("Total consistency (with allure):", total)
    print("allure adds:", total - base)

def processCompare(key: str):
    result = dict()
    for elem in folder:
        if args.compare in elem:
            print(f"Processing {elem}")
            with open("data/" + elem) as f:
                parameter = f.read()
            result[elem] = process(parameter)
            print(f"\rProcessing {elem} done", flush=True)

    size = max([len(key) for key in result.keys()]) - 5

    print("-" * (size + 30))
    print(f"| {'Deck Name':^{size}} | no allure |    allure   |")
    print("-" * (size + 30))
    for key in result.keys():  
        (total, base) = result[key]
        key = key[:-5] # remove .json
        total = round(total * 100, 7)
        base = round(base * 100, 7)

        print(f"| {key:^{size}} | {base:^8}% |  {total:^8}%  |")
        print("-" * (size + 30))


if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default=None)
    parser.add_argument("--compare", default=None)

    args = parser.parse_args()

    folder = os.listdir("data")

    if(args.file is not None):
        processFile(args.file)

    if(args.compare is not None):
        processCompare(args.compare)





