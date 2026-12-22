#!/usr/bin/env python3

from argparse import ArgumentParser
from collections import Counter, namedtuple
from pathlib import Path

Context = namedtuple(
    'Context',
    'street players position raises calls facing initiative depth',
)
AGGRESSIVE = {'r', 'r1', 'r2', 'r3', 'a'}
EVERYTHING = {'f', 'k', 'c', 'r', 'r1', 'r2', 'r3', 'a'}


def first_in(c):
    unopened = c.raises == '0' and c.calls == '0'

    return c.street == '0' and unopened and c.position != 'BB'


def facing_open(c):
    return c.street == '0' and c.raises == '1'


def flop_initiative(c):
    return c.street == '1' and c.initiative == '1' and c.raises == '0'


def facing_flop_bet(c):
    return c.street == '1' and c.raises == '1'


def postflop(c):
    return c.street != '0'


def anywhere(c):
    return True


STATISTICS = (
    ('open raise', first_in, AGGRESSIVE, EVERYTHING),
    ('open limp', first_in, {'c'}, EVERYTHING),
    ('fold to open', facing_open, {'f'}, EVERYTHING),
    ('re-raise open', facing_open, AGGRESSIVE, EVERYTHING),
    ('flop continuation bet', flop_initiative, AGGRESSIVE, EVERYTHING),
    ('fold to flop bet', facing_flop_bet, {'f'}, EVERYTHING),
    ('postflop aggression', postflop, AGGRESSIVE, EVERYTHING),
    ('postflop size <= 1/2 pot', postflop, {'r1'}, AGGRESSIVE),
    ('postflop size <= pot', postflop, {'r2'}, AGGRESSIVE),
    ('postflop size > pot', postflop, {'r3'}, AGGRESSIVE),
    ('all-in', anywhere, {'a'}, AGGRESSIVE),
)


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('paths', nargs='+', type=Path)

    return parser.parse_args()


def load(path):
    counts = Counter()

    with open(path) as file:
        for line in file:
            _, context, action_kind, count = line.split('\t')
            counts[Context(*context.split()), action_kind] += int(count)

    return counts


def rate(counts, condition, numerator, denominator):
    top = 0
    bottom = 0

    for (context, action_kind), count in counts.items():
        if condition(context) and action_kind in denominator:
            bottom += count

            if action_kind in numerator:
                top += count

    return top / bottom if bottom else float('nan')


def main():
    args = parse_args()
    counts = [load(path) for path in args.paths]

    print('statistic', *(path.stem for path in args.paths), sep='\t')
    print('decisions', *(sum(count.values()) for count in counts), sep='\t')

    for name, condition, numerator, denominator in STATISTICS:
        rates = [rate(c, condition, numerator, denominator) for c in counts]

        print(name, *(f'{100 * r:.1f}' for r in rates), sep='\t')


if __name__ == '__main__':
    main()
