"""Run the synthetic demo, or check a private survey locally with --survey."""
import argparse
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

COLUMNS = ['minutes', 'hours', 'pathway', 'delivery', 'multitask']
MODES = ['Live on campus', 'Recording', 'Live-stream', 'Other']


def demo():
    """Invent a cohort. No parameters or rows are fitted to the class file."""
    rng = np.random.default_rng(41)
    n = 800
    a = pd.DataFrame({
        'minutes': rng.integers(5, 96, n),
        'hours': rng.integers(0, 31, n),
        'pathway': rng.choice(list('12345') + ['Other'], n),
        'delivery': rng.choice(MODES, n),
        'multitask': rng.choice(['yes', 'no'], n)
    })
    a.loc[0, 'minutes'] = 301
    a.loc[1, 'hours'] = 85
    return a


def read_private(path):
    # Select only the five analytical fields. Never print or save row-level data.
    prefixes = ['On average, how long does it take you to get to campus',
                'On average, how many hours a week do you spend in paid employment',
                'Which learning pathway did you CHOOSE',
                'Which delivery of the Revision Lecture did you CHOOSE',
                'Do you multi-task in lectures']
    with path.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream)
        header = next(rows)
        matches = [[i for i, title in enumerate(header) if title.startswith(p)] for p in prefixes]
        if any(len(m) != 1 for m in matches):
            raise ValueError('Expected one matching column per analytical field')
        data = [[row[m[0]].strip() for m in matches] for row in rows]
    a = pd.DataFrame(data, columns=COLUMNS).replace(['', 'NA'], np.nan)
    for column in ['minutes', 'hours']:
        a[column] = pd.to_numeric(a[column], errors='raise')
    return a


def cohorts(a):
    for column, valid in [('pathway', list('12345') + ['Other']),
                          ('delivery', MODES), ('multitask', ['yes', 'no'])]:
        if not a[column].dropna().isin(valid).all():
            raise ValueError('Unexpected category in ' + column)
    if (a[['minutes', 'hours']] < 0).any().any():
        raise ValueError('Review negative values before applying thresholds')
    commute = a[a.minutes <= 300]
    pathway = commute[commute.pathway.isin(list('12345'))]
    shared = pathway[pathway.hours <= 84]
    q1 = shared[shared.delivery.isin(MODES[:2])]
    # Q2 does not depend on travel time or employment.
    q2 = a[a.pathway.isin(list('12345'))].dropna(subset=['multitask'])
    q3 = shared.dropna(subset=['delivery'])
    return [len(d) for d in [a, commute, pathway, shared]], q1, q2, q3


def analyse(a):
    flow, q1, q2, q3 = cohorts(a)
    print('Input / commute / pathway / work hours', flow)
    x = q1.loc[q1.delivery == 'Recording', 'minutes']
    y = q1.loc[q1.delivery == 'Live on campus', 'minutes']
    t = stats.ttest_ind(x, y, equal_var=False)
    lo, hi = t.confidence_interval()
    print(f'Q1 n={len(q1)} | recording {x.mean():.2f} vs campus {y.mean():.2f} min')
    print(f'Difference {x.mean()-y.mean():.2f} min | 95% CI [{lo:.2f}, {hi:.2f}] | p={t.pvalue:.6g}')
    chi, p, df, _ = stats.chi2_contingency(pd.crosstab(q2.multitask, q2.pathway), correction=False)
    print(f'Q2 n={len(q2)} | chi-square({df})={chi:.3f} | p={p:.5f}')
    # Split zero hours from positive hours below ten, including fractional hours.
    band = np.select([q3.hours == 0, q3.hours < 10, q3.hours < 20], [0, 1, 2], default=3)
    table = pd.crosstab(band, q3.delivery)
    observed, _, _, expected = stats.chi2_contingency(table, correction=False)
    # Fixed margins give the same null distribution as shuffling delivery labels.
    sim = stats.random_table.rvs(table.sum(1), table.sum(0), size=10000, random_state=2002)
    perm = ((sim - expected)**2 / expected).sum(axis=(1, 2))
    p_mc = (1 + np.count_nonzero(perm >= observed - 1e-10)) / 10001
    v = np.sqrt(observed / (len(q3) * (min(table.shape) - 1)))
    print(f'Q3 n={len(q3)} | chi-square={observed:.3f} | Monte Carlo p={p_mc:.5f} | Cramer V={v:.3f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--survey', type=Path)
    args = parser.parse_args()
    print('PRIVATE DATA | aggregate verification' if args.survey else 'SYNTHETIC DEMO | fictional results')
    analyse(read_private(args.survey) if args.survey else demo())
