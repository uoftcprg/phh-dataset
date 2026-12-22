#!/usr/bin/env python3

from argparse import ArgumentParser
from collections import Counter
from glob import glob
from math import inf
from pathlib import Path
from warnings import simplefilter
from zlib import crc32

from pokerkit import BettingStructure, HandHistory
from pokerkit.notation import parse_action

AGGRESSIVE_KINDS = 'r', 'r1', 'r2', 'r3', 'a'


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('patterns', nargs='+')
    parser.add_argument('--player-count', type=int)
    parser.add_argument('--only')
    parser.add_argument('--but')
    parser.add_argument('--depth', nargs=2, type=float)

    return parser.parse_args()


def position(i, n):
    if n == 2:
        return 'BB' if i == 0 else 'BTN'

    if i == 0:
        return 'SB'

    if i == 1:
        return 'BB'

    if i == n - 1:
        return 'BTN'

    if i == n - 2:
        return 'CO'

    return 'EP'


def depth(state, i):
    ratio = state.get_effective_stack(i) / state.total_pot_amount

    if ratio == inf:
        return 'U'

    if ratio < 1:
        return 'S'

    if ratio < 4:
        return 'M'

    return 'D'


def kind(state, action, parse_value):
    i = state.actor_index
    words = action.split()
    call = state.checking_or_calling_amount

    match words[1]:
        case 'f':
            return 'f'
        case 'cc':
            return 'c' if call else 'k'
        case 'cbr':
            amount = parse_value(words[2])
        case _:
            raise ValueError('unknown action')

    if amount == state.bets[i] + state.stacks[i]:
        return 'a'

    if state.betting_structure == BettingStructure.FIXED_LIMIT:
        return 'r'

    ratio = (amount - max(state.bets)) / (state.total_pot_amount + call)

    if ratio <= 0.5:
        return 'r1'

    if ratio <= 1:
        return 'r2'

    return 'r3'


def decisions(hh):
    state = hh.create_state()
    n = state.player_count
    street = None
    aggressor = None
    decisions_ = []

    for action in hh.actions:
        if state.can_burn_card():
            state.burn_card('??')

        i = state.actor_index

        if i is not None and action.startswith(f'p{i + 1} '):
            if street != state.street_index:
                street = state.street_index
                initiator = aggressor
                raises = 0
                calls = 0

            context = (
                street,
                min(sum(state.statuses), 4),
                position(i, n),
                min(raises, 3),
                min(calls, 2),
                int(bool(state.checking_or_calling_amount)),
                int(street > 0 and initiator == i),
                depth(state, i),
            )
            action_kind = kind(state, action, hh.parse_value)

            decisions_.append((i, ' '.join(map(str, context)), action_kind))

            if action_kind in AGGRESSIVE_KINDS:
                raises += 1
                aggressor = i
            elif action_kind == 'c':
                calls += 1

        parse_action(state, action, hh.parse_value)

    return decisions_


def main():
    args = parse_args()
    counts = Counter()

    simplefilter('ignore')

    for pattern in args.patterns:
        for pathname in sorted(glob(pattern, recursive=True)):
            fold = crc32(Path(pathname).name.encode()) % 5

            with open(pathname, 'rb') as file:
                if pathname.endswith('.phhs'):
                    hhs = list(HandHistory.load_all(file))
                else:
                    hhs = [HandHistory.load(file)]

            for hh in hhs:
                n = len(hh.starting_stacks)

                if hh.variant not in ('FT', 'NT'):
                    continue

                if args.player_count is not None and n != args.player_count:
                    continue

                try:
                    decisions_ = decisions(hh)
                except ValueError:
                    continue

                big_blind = max(hh.blinds_or_straddles)

                for i, context, action_kind in decisions_:
                    player = hh.players[i] if hh.players else None

                    if args.depth is not None:
                        low, high = args.depth
                        big_blinds = hh.starting_stacks[i] / big_blind

                        if not low <= big_blinds <= high:
                            continue

                    if args.only is not None and player != args.only:
                        continue

                    if args.but is not None and player == args.but:
                        continue

                    counts[fold, context, action_kind] += 1

    for (fold, context, action_kind), count in sorted(counts.items()):
        print(fold, context, action_kind, count, sep='\t')


if __name__ == '__main__':
    main()
