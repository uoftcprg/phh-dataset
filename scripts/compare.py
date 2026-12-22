#!/usr/bin/env python3

from argparse import ArgumentParser
from collections import Counter
from math import log2
from pathlib import Path


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('paths', nargs='+', type=Path)
    parser.add_argument('--fold', type=int, default=0)
    parser.add_argument('--strength', type=float, default=10)
    parser.add_argument('--distance', action='store_true')
    parser.add_argument('--streets', default='0123')

    return parser.parse_args()


def load(path, fold, streets='0123'):
    counts = {'train': Counter(), 'test': Counter()}

    with open(path) as file:
        for line in file:
            fold_, context, action_kind, count = line.split('\t')
            split = 'test' if int(fold_) == fold else 'train'

            if context.split()[0] in streets:
                counts[split][context, action_kind] += int(count)

    return counts


def coarsen(context):
    street, _, _, raises, _, facing, _, _ = context.split()

    return street, raises, facing


class Model:
    def __init__(self, counts, kinds, strength):
        self.kinds = kinds
        self.strength = strength
        self.fine = Counter()
        self.fine_totals = Counter()
        self.coarse = Counter()
        self.coarse_totals = Counter()
        self.prior = Counter()

        for (context, action_kind), count in counts.items():
            self.fine[context, action_kind] += count
            self.fine_totals[context] += count
            self.coarse[coarsen(context), action_kind] += count
            self.coarse_totals[coarsen(context)] += count
            self.prior[action_kind] += count

        self.total = sum(self.prior.values())

    def probability(self, context, action_kind):
        b = self.strength
        c = coarsen(context)
        p = (self.prior[action_kind] + 1) / (self.total + len(self.kinds))
        p = (self.coarse[c, action_kind] + b * p) / (self.coarse_totals[c] + b)
        p = self.fine[context, action_kind] + b * p
        p /= self.fine_totals[context] + b

        return p


def cross_entropy(model, counts):
    bits = 0
    total = 0

    for (context, action_kind), count in counts.items():
        bits -= count * log2(model.probability(context, action_kind))
        total += count

    return bits / total if total else float('nan')


def distance(model, own, counts):
    contexts = Counter()

    for (context, _), count in counts.items():
        contexts[context] += count

    total = 0

    for context, count in contexts.items():
        for action_kind in model.kinds:
            p = model.probability(context, action_kind)
            q = own.probability(context, action_kind)
            total += count * abs(p - q) / 2

    return total / sum(contexts.values())


def main():
    args = parse_args()
    names = [path.stem for path in args.paths]
    counts = [load(path, args.fold, args.streets) for path in args.paths]
    kinds = set()

    for count in counts:
        for split in count.values():
            kinds.update(action_kind for _, action_kind in split)

    models = [Model(count['train'], kinds, args.strength) for count in counts]

    print('test', *names, sep='\t')

    for name, count, own in zip(names, counts, models):
        if args.distance:
            row = [distance(model, own, count['test']) for model in models]
        else:
            row = [cross_entropy(model, count['test']) for model in models]

        print(name, *(f'{h:.4f}' for h in row), sep='\t')


if __name__ == '__main__':
    main()
