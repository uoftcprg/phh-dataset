#!/usr/bin/env python3

from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from glob import glob
from itertools import islice
from random import Random
from re import findall
from warnings import simplefilter

from pokerkit import HandHistory

from verify import check, replay

MUTATIONS = 'actor', 'amount', 'board', 'drop'
DECK = {rank + suit for rank in '23456789TJQKA' for suit in 'cdhs'}


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('patterns', nargs='+')
    parser.add_argument('--count', type=int, default=3000)
    parser.add_argument('--seed', type=int, default=0)

    return parser.parse_args()


def sample(pattern, random):
    pathnames = sorted(glob(pattern, recursive=True))

    random.shuffle(pathnames)

    for pathname in pathnames:
        with open(pathname, 'rb') as file:
            if pathname.endswith('.phhs'):
                hhs = list(HandHistory.load_all(file))
            else:
                hhs = [HandHistory.load(file)]

        yield from random.sample(hhs, min(len(hhs), 10))


def mutate(hh, mutation, random):
    actions = list(hh.actions)
    moves = [i for i, action in enumerate(actions) if action.startswith('p')]
    raises = [i for i in moves if actions[i].split()[1] == 'cbr']
    boards = [i for i, action in enumerate(actions) if action[:4] == 'd db']

    match mutation:
        case 'actor':
            i = random.choice(moves)
            words = actions[i].split()
            n = len(hh.starting_stacks)
            words[0] = random.choice(
                [f'p{j}' for j in range(1, n + 1) if f'p{j}' != words[0]],
            )
            actions[i] = ' '.join(words)
        case 'amount':
            if not raises:
                return None

            i = random.choice(raises)
            words = actions[i].split()
            amount = hh.parse_value(words[2]) + max(hh.blinds_or_straddles)
            actions[i] = f'{words[0]} cbr {amount}'
        case 'board':
            if not boards:
                return None

            i = random.choice(boards)
            cards = findall('..', actions[i].split()[2])
            used = set(findall('[2-9TJQKA][cdhs]', str(actions)))
            cards[random.randrange(len(cards))] = random.choice(
                sorted(DECK - used),
            )
            actions[i] = 'd db ' + ''.join(cards)
        case 'drop':
            del actions[random.choice(moves)]

    return replace(hh, actions=actions)


def outcome(hh, payoffs):
    try:
        state, _ = replay(hh)
    except ValueError:
        return 'illegal'

    result = check(hh, state)

    if result not in ('ok', 'odd chip'):
        return 'caught'

    if state.payoffs == payoffs:
        return 'harmless'

    return 'missed'


def main():
    args = parse_args()
    random = Random(args.seed)

    simplefilter('ignore')

    for pattern in args.patterns:
        counts = Counter()

        for hh in islice(sample(pattern, random), args.count):
            state, _ = replay(hh)

            if check(hh, state) != 'ok':
                continue

            for mutation in MUTATIONS:
                mutant = mutate(hh, mutation, random)

                if mutant is not None:
                    counts[mutation, outcome(mutant, state.payoffs)] += 1

        for (mutation, result), count in sorted(counts.items()):
            print(pattern, mutation, result, count, sep='\t')


if __name__ == '__main__':
    main()
