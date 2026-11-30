import unittest
import peer
import baseline as b

class Tests(unittest.TestCase):
    def test_matched(self):
        old=peer.SOURCES if hasattr(peer,'SOURCES') else None
        peer.SOURCES=[dict(seed=42,rows=[dict(root=1,depth=3,state=11),dict(root=1,depth=4,state=12)]),dict(seed=43,rows=[dict(root=1,depth=3,state=21),dict(root=1,depth=3,state=22),dict(root=2,depth=4,state=23)])]
        b.BANK=[dict(root=1,split='train',label='barrier'),dict(root=2,split='train',label='control'),dict(root=3,split='test',label='barrier')]
        own,m,available,s=peer.matched(42)
        self.assertEqual(list(own[1]),[3])
        self.assertEqual(list(m[1]),[3])
        self.assertEqual(len(own[1][3]),len(m[1][3]))
        self.assertEqual(own[1][3][0]['state'],11)
        self.assertIn(m[1][3][0]['state'],[21,22])
        self.assertEqual(own[2],{})
        self.assertEqual(available[2][4][0]['state'],23)
        self.assertEqual(len(s),2)
        peer.SOURCES=old
if __name__=='__main__':unittest.main()
