import tempfile
import unittest
from collections import Counter
from pathlib import Path
from finite_field_music import mapping, transform_rows, transform_midi, demo, analyze


class FiniteFieldTests(unittest.TestCase):
    def test_historical_values(self):
        seed = [60, 62, 64, 67, 64, 62, 60]
        rows = [(0.5, n) for n in seed]
        self.assertEqual([n for _, n in transform_rows(rows, offsets=[0])], [71, 62, 84, 86, 84, 62, 71])
        out = transform_rows(rows)
        self.assertEqual(len(out), 217)
        self.assertEqual(Counter(n for _, n in out), Counter({n:7 for n in range(60,91)}))

    def test_permutations(self):
        pitches = list(range(60,91))
        for r in (1,7,11,13,17,19,23,29):
            self.assertEqual(len(set(mapping(pitches, r=r).values())),31)
        with self.assertRaises(ValueError):
            mapping(pitches, r=2)
        with self.assertRaises(ValueError):
            mapping([60,91])

    def test_midi(self):
        with tempfile.TemporaryDirectory() as d:
            seed, out = Path(d)/'seed.mid', Path(d)/'out.mid'
            demo(seed); transform_midi(seed,out)
            s, y = analyze(seed), analyze(out)
            self.assertEqual(y['notes'],31*s['notes'])
            self.assertAlmostEqual(y['duration_s'],31*s['duration_s'],places=4)
            self.assertEqual(set(y['pitch_histogram'].values()),{7})

    def test_historical_artifact(self):
        p = Path(__file__).parent/'historical'/'Rawi Best Composed.mid'
        d = analyze(p)
        self.assertEqual((d['notes'],d['distinct_pitches'],d['pitch_min'],d['pitch_max']), (487,33,38,83))


if __name__ == '__main__':
    unittest.main()
