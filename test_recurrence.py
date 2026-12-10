import unittest
from collections import Counter
from math import gcd
from pathlib import Path
from finite_field_music import transform_rows
from run_recurrence import experiment, note_streams, summarize


class RecurrenceTests(unittest.TestCase):
    def test_collision_law(self):
        for p in (13, 15, 17, 31):
            for k in range(p):
                for x in range(p):
                    for y in range(p):
                        self.assertEqual((k*x-k*y) % p == 0, (x-y) % (p//gcd(k,p)) == 0)

    def test_sweep_even_for_nonunits(self):
        rows = [(0.5,n) for n in (60, 65, 75, 80)]
        for k in (0, 1, 3, 5, 7):
            out = transform_rows(rows, 15, k, allow_nonbijective=True)
            self.assertEqual(Counter(n for _,n in out), Counter({n:4 for n in range(60,75)}))

    def test_recovered_seed(self):
        seed = Path(__file__).parent/'historical'/'Shubert.mid'
        rows = list(experiment(note_streams(seed)))
        self.assertEqual(rows[0]['notes'], 1451)
        self.assertEqual(rows[0]['distinct_pitches'], 47)
        results = {(r['p'],r['k']):r for r in rows[1:]}
        self.assertEqual([results[15,k]['distinct_pitches'] for k in (1,3,5)], [15,5,3])
        self.assertEqual(results[15,1]['equal_pair_fraction'], results[15,7]['equal_pair_fraction'])
        self.assertGreater(results[17,1]['equal_pair_fraction'], results[15,1]['equal_pair_fraction'])
        self.assertEqual(summarize([[60,60],[62]])['adjacent_equal_fraction'], 1.0)


if __name__ == '__main__':
    unittest.main()
