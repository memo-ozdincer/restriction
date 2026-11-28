import random,unittest
from transport import *
from audit import legal,shortest
class TransportTest(unittest.TestCase):
    def test_word_actions(self):
        p=((1,2),(2,))
        moves=[z for z in legal(p) if trivial(step(p,z))]
        self.assertTrue(moves)
        goal,ops,peak=replay(p,[moves[0]])
        self.assertTrue(trivial(goal))
        self.assertGreater(len(ops),0)
        rng=random.Random(123)
        opts=[(x,3-x,s) for x in (1,2) for s in (-1,1)]
        for _ in range(100):
            seq=[rng.choice(opts) for _ in range(rng.randint(1,3))]
            q,w=elementary_transport(p,[moves[0]],seq)
            self.assertEqual(q,tuple(minrot(cyc(transform(x,seq))) for x in p))
            replay_primitive(q,w)
    def test_inversion_and_rotation(self):
        p=((1,2,-1,2),(1,))
        self.assertEqual(canonical(p),canonical((inv(p[1]),rot(p[0],1))))
    def test_bounded_suffix(self):
        p=((1,2),(2,))
        path,n=shortest(p,3,200)
        self.assertIsNotNone(path)
        self.assertTrue(trivial(replay(p,path)[0]))
        self.assertLessEqual(n,200)
    def test_codec(self):
        for z in range(4*L*L):
            self.assertEqual(z,encode(*decode(z)))
if __name__=="__main__":unittest.main()
