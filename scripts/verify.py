#!/usr/bin/env python3

from argparse import ArgumentParser
from collections import Counter
from glob import glob
from sys import stderr
from warnings import simplefilter

from pokerkit import BetCollection, ChipsPulling, ChipsPushing, HandHistory
from pokerkit.notation import parse_action

# The most each room raked, in cents: 5% of the pot, rounded up, plus a fee,
# up to a cap, and nothing if no flop was dealt.
RAKES = {
    'Absolute Poker': (50, 350),
    'Full Tilt Poker': (0, 300),
    'iPoker Network': (0, 300),
    'Ongame Network': (0, 300),
    'PokerStars': (0, 300),
    'PartyPoker': (50, 350),
}


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('patterns', nargs='+')

    return parser.parse_args()


def replay(hh):
    state = hh.create_state()
    free_folds = 0

    for action in hh.actions:
        if state.can_burn_card():
            state.burn_card('??')

        if action.split()[1] == 'f' and state.checking_or_calling_amount == 0:
            free_folds += 1

        parse_action(state, action, hh.parse_value)

    return state, free_folds


def contributions(state):
    amounts = [0] * state.player_count
    pushes = [0] * state.player_count
    bets = [0] * state.player_count

    for operation in state.operations:
        if isinstance(operation, BetCollection):
            bets = operation.bets

            for i, bet in enumerate(bets):
                amounts[i] += bet
        elif isinstance(operation, ChipsPushing):
            for i, amount in enumerate(operation.amounts):
                pushes[i] += amount
        elif isinstance(operation, ChipsPulling):
            i = operation.player_index
            amounts[i] += min(operation.amount - pushes[i], max(bets))

    return amounts, {i for i, push in enumerate(pushes) if push > 0}


def max_rake(hh, pot):
    if not any(action.startswith('d db') for action in hh.actions):
        return 0

    fee, cap = RAKES[hh.venue]

    return min(-(-5 * pot // 100) + fee, cap)


def compare(values, recorded_values, label):
    pairs = list(zip(values, recorded_values))

    if any(abs(a - b) > 1 for a, b in pairs):
        return label

    if any(a != b for a, b in pairs):
        return 'odd chip'

    return 'ok'


def check(hh, state):
    if state.status:
        return 'unfinished'

    results = hh.user_defined_fields.get('_results')

    if results is not None:
        return compare(state.payoffs, results, 'payoff mismatch')

    if hh.winnings is not None:
        amounts, winners = contributions(state)

        if winners != {i for i, w in enumerate(hh.winnings) if w > 0}:
            return 'winner mismatch'

        pot = round(100 * sum(amounts))
        rake = pot - round(100 * sum(hh.winnings))
        limit = max_rake(hh, pot)

        if not 0 <= rake <= limit + 1:
            return 'rake mismatch'

        if hh.finishing_stacks is not None:
            stacks = []

            for s, a, w in zip(hh.starting_stacks, amounts, hh.winnings):
                stacks.append(s - a + w)

            if stacks != list(hh.finishing_stacks):
                return 'stack mismatch'

        if rake > limit:
            return 'odd chip'

        return 'ok'

    if hh.finishing_stacks is not None:
        return compare(state.stacks, hh.finishing_stacks, 'stack mismatch')

    return 'unchecked'


def main():
    args = parse_args()

    simplefilter('ignore')

    for pattern in args.patterns:
        counts = Counter()

        for pathname in sorted(glob(pattern, recursive=True)):
            with open(pathname, 'rb') as file:
                if pathname.endswith('.phhs'):
                    hhs = list(HandHistory.load_all(file))
                else:
                    hhs = [HandHistory.load(file)]

            for index, hh in enumerate(hhs):
                key = hh.variant, len(hh.starting_stacks)

                try:
                    state, free_folds = replay(hh)
                except ValueError as error:
                    outcome = 'illegal'

                    print(pathname, index, error, sep='\t', file=stderr)
                else:
                    outcome = check(hh, state)

                    if outcome != 'ok':
                        print(pathname, index, outcome, sep='\t', file=stderr)

                    if free_folds:
                        counts[*key, 'free fold'] += 1

                counts[*key, outcome] += 1

        for key, count in sorted(counts.items()):
            print(pattern, *key, count, sep='\t')


if __name__ == '__main__':
    main()
