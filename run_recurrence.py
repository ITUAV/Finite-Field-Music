"""Fixed-offset symbolic pitch recurrence; not an audio or listening experiment."""
import argparse
import csv
from collections import Counter
from math import gcd, log2
from pathlib import Path

import mido
from finite_field_music import mapping

CASES = ((59, 1), (31, 11), (17, 1), (15, 1), (13, 1),
         (15, 3), (15, 5), (15, 7), (15, 0))


def note_streams(path):
    """Positive-velocity pitched note-ons, in each track's event order."""
    mid = mido.MidiFile(path)
    return [v for tr in mid.tracks if (v := [m.note for m in tr
            if m.type == 'note_on' and m.velocity > 0 and m.channel != 9])]


def summarize(streams):
    counts = Counter(n for v in streams for n in v)
    n = sum(counts.values())
    adjacent = sum(max(0, len(v) - 1) for v in streams)
    repeated = sum(a == b for v in streams for a, b in zip(v, v[1:]))
    return dict(notes=n, distinct_pitches=len(counts),
                entropy_bits=round(-sum(c/n*log2(c/n) for c in counts.values()), 6),
                equal_pair_fraction=round(sum(c*(c-1) for c in counts.values())/(n*(n-1)), 6) if n > 1 else 0,
                adjacent_equal_fraction=round(repeated/adjacent, 6) if adjacent else 0)


def experiment(streams):
    seed = [n for v in streams for n in v]
    if not seed:
        raise ValueError('No pitched notes')
    yield dict(case='original', p='', k='', a='', gcd='', max_residues='', **summarize(streams))
    for p, k in CASES:
        mp = mapping(seed, p=p, k=k, a=0, strict=False, allow_nonbijective=True)
        stats = summarize([[mp[n] for n in v] for v in streams])
        d = gcd(k, p)
        assert stats['distinct_pitches'] <= p//d
        yield dict(case='affine', p=p, k=k, a=0, gcd=d, max_residues=p//d, **stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('seed', type=Path, nargs='?', default=Path(__file__).parent/'historical'/'Shubert.mid')
    parser.add_argument('--output', type=Path, default=Path('analysis/pitch_recurrence.csv'))
    args = parser.parse_args()
    rows = list(experiment(note_streams(args.seed)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(args.output)


if __name__ == '__main__':
    main()
