import unittest
from itertools import product
from gffm import QuadraticField, optimize_phrases, candidates, cost, Weights, metrics, random_mapping


class GeneralizedTests(unittest.TestCase):
    def test_quadratic_bijection(self):
        f=QuadraticField(5); points=list(product(range(5),repeat=2))
        for k in points[1:]:
            self.assertEqual(len({f.affine(x,k,(2,3)) for x in points}),25)
        with self.assertRaises(ValueError): f.affine((1,2),(0,0))

    def test_dp_exact_small(self):
        phrases=[[60,62,64],[64,62,60]]; scale=(0,2,4,5,7,9,11); w=Weights()
        maps=list(candidates(sum(phrases,[]),7,(1,),[1,2],[0,1]))
        scores=[]
        for (_,a),(_,b) in product(maps,repeat=2):
            x=[a[n] for n in phrases[0]]; y=[b[n] for n in phrases[1]]
            scores.append(cost(phrases[0],x,scale,w)+cost(phrases[1],y,scale,w)+w.boundary*max(0,abs(x[-1]-y[0])-7))
        out=optimize_phrases(phrases,7,scale,(1,),[1,2],[0,1],w,4)
        self.assertAlmostEqual(out['score'],min(scores))

    def test_metrics_and_random(self):
        x=[60,62,64,67]; self.assertEqual(metrics(x)['mean_abs_leap'],7/3)
        self.assertEqual(random_mapping(x,13),random_mapping(x,13))
        self.assertEqual(len(set(random_mapping(x,13).values())),len(x))


if __name__=='__main__': unittest.main()
