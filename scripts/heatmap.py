#!/usr/bin/env python3

from argparse import ArgumentParser
from pathlib import Path

from matplotlib.colors import LinearSegmentedColormap
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

TEXT = '#293748'
FACE = '#F0F3F7'
BLUE = '#4167A0'


def parse_args():
    parser = ArgumentParser()

    parser.add_argument('output', type=Path)
    parser.add_argument('inputs', nargs='+', type=Path)
    parser.add_argument('--rows', nargs='+')
    parser.add_argument('--columns', nargs='+')

    return parser.parse_args()


def label(name):
    if name.endswith('nl'):
        return name.split('-')[1].upper()

    if '-' in name:
        return name.split('-')[1]

    if name == 'professionals':
        return 'Pros'

    return name.capitalize()


def load(path):
    with open(path) as file:
        names = file.readline().split()[1:]
        rows = [line.split()[1:] for line in file]

    return names, np.array(rows, dtype=float)


def main():
    args = parse_args()
    excesses = []

    for path in args.inputs:
        names, entropies = load(path)
        excesses.append(entropies - np.diag(entropies)[:, None])

    excess = np.mean(excesses, axis=0)
    rows = args.rows or names
    columns = args.columns or names
    excess = excess[np.ix_(
        [names.index(name) for name in rows],
        [names.index(name) for name in columns],
    )]
    excess = np.round(excess, 2) + 0
    texts = [[f'{x:.2f}'.removeprefix('0') for x in row] for row in excess]
    colors = LinearSegmentedColormap.from_list('excess', [FACE, BLUE])

    sns.set_theme(
        'notebook',
        'white',
        rc={
            'text.color': TEXT,
            'axes.labelcolor': TEXT,
            'xtick.color': TEXT,
            'ytick.color': TEXT,
        },
    )

    figure, axes = plt.subplots(figsize=(3.3, 2.85))

    sns.heatmap(
        excess,
        annot=texts,
        fmt='',
        cmap=colors,
        cbar=False,
        vmin=0,
        vmax=1,
        square=True,
        xticklabels=[label(name) for name in columns],
        yticklabels=[label(name) for name in rows],
        annot_kws={'size': 7},
        ax=axes,
    )
    axes.set_xlabel('Model of')
    axes.set_ylabel('Decisions of')
    axes.tick_params(length=0)
    plt.setp(
        axes.get_xticklabels(),
        rotation=45,
        ha='right',
        rotation_mode='anchor',
    )
    plt.setp(axes.get_yticklabels(), rotation=0)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(args.output, bbox_inches='tight')


if __name__ == '__main__':
    main()
