import tempfile
import unittest
from collections import Counter
from pathlib import Path
from modular_music import (mapping, transform_rows, transform_midi, analyze, demo,
                           units, power_is_permutation, candidates, optimize_phrases)


class ModularTests(unittest.TestCase):
    def test_composite_affine(self):
        self.assertEqual(units(15), (1,2,4,7,8,11,13,14))
        x = list(range(60,75))
        maps = {tuple(mp[n] for n in x) for _,mp in candidates(x,15)}
        self.assertEqual(len(maps),120)
        self.assertEqual(mapping(x,15,-1), mapping(x,15,14))
        self.assertEqual([mapping(x,15,1)[n] for n in x], x[1:]+x[:1])

    def test_power_and_nonunit(self):
        self.assertTrue(power_is_permutation(15,3))
        self.assertFalse(power_is_permutation(9,5))
        self.assertFalse(power_is_permutation(15,2))
        with self.assertRaises(ValueError): mapping([60,61],15,3)
        with self.assertRaises(ValueError): mapping([60,61],9,1,r=5)
        self.assertEqual(mapping([60,65],15,3,allow_nonbijective=True)[60],
                         mapping([60,65],15,3,allow_nonbijective=True)[65])

    def test_composite_sweep_and_reverse(self):
        rows = [(0.25,60),(0.5,62),(1.0,67)]
        result = transform_rows(rows,15,1)
        self.assertEqual(len(result),45)
        self.assertEqual(Counter(n for _,n in result),Counter({n:3 for n in range(60,75)}))
        rev = transform_rows(rows,15,1,reverse=True)
        self.assertEqual([b for b,_ in rev],[b for b,_ in result])
        self.assertEqual([n for _,n in rev],[n for _,n in result][::-1])

    def test_midi_15(self):
        with tempfile.TemporaryDirectory() as d:
            seed,out = Path(d)/'seed.mid',Path(d)/'out.mid'
            demo(seed); transform_midi(seed,out,15,1)
            stats=analyze(out)
            self.assertEqual(stats['notes'],105)
            self.assertAlmostEqual(stats['duration_s'],31.5)
            self.assertEqual(set(stats['pitch_histogram'].values()),{7})

    def test_folding_safety(self):
        import mido
        with tempfile.TemporaryDirectory() as d:
            seed,out = Path(d)/'seed.mid',Path(d)/'out.mid'
            mid=mido.MidiFile(); tr=mid.add_track()
            for n in (60,75):
                tr.append(mido.Message('note_on',note=n,velocity=80))
                tr.append(mido.Message('note_off',note=n,time=120))
            mid.save(seed)
            with self.assertRaises(ValueError): transform_midi(seed,out,15,1,[0])
            transform_midi(seed,out,15,1,[0],allow_folding=True)
            self.assertEqual(analyze(out)['distinct_pitches'],1)
            tr[1],tr[2]=tr[2],tr[1]; mid.save(seed)
            with self.assertRaises(ValueError): transform_midi(seed,out,15,1,[0],allow_folding=True)

    def test_composite_optimization(self):
        out=optimize_phrases([[60,62,64],[64,62,60]],15,(0,2,4,5,7,9,11),limit=8)
        self.assertEqual(len(out['phrases']),2)
        self.assertTrue(all(k in units(15) for k,a,r in out['parameters']))

if __name__ == '__main__': unittest.main()
