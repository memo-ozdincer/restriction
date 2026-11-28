import unittest
import numpy as np

import run


class Tests(unittest.TestCase):
    def setUp(self):
        self.g = run.make_graphs(np.random.default_rng(23), 5, 1,3,14)
        self.w = run.params(np.random.default_rng(73), 4)
        self.u = np.random.default_rng(29).random((4,5))
        self.o = np.random.default_rng(15).random(5)

    def test_verifier(self):
        self.assertTrue(run.verify(self.g,self.g["correct"]).all())
        self.assertFalse(run.verify(self.g,1-self.g["correct"]).any())
        np.testing.assert_array_equal(run.verify(self.g,self.g["correct"]),
                                      run.verify_scalar(self.g,self.g["correct"]))
        for state in self.g["succ"]:
            self.assertTrue(len(set(state[state>=0])) == int((state>=0).sum()))

    def test_serial_and_reproducibility(self):
        for mode in ("serial", "learned", "random"):
            a = run.compute(self.g,self.w,4,mode,self.u,self.o)
            b = run.compute(self.g,self.w,4,mode,self.u,self.o)
            np.testing.assert_array_equal(a["p"],b["p"])
            self.assertEqual(a["counts"].sum(),20)
            if mode == "serial":
                self.assertEqual(a["counts"].tolist(),[20,0,0,0])
                self.assertTrue(np.all(a["states"][:,1] == 0))

    def test_permutation_equivariance(self):
        permutation = np.random.default_rng(2).permutation(14)
        inverse = permutation.argsort()
        g = {k:v.copy() for k,v in self.g.items()}
        for key in ("succ","pred"):
            ix = self.g[key][:,permutation]
            g[key] = np.where(ix >= 0,inverse[ix.clip(0)],-1)
        g["features"] = self.g["features"][:,permutation]
        g["starts"] = inverse[self.g["starts"]]
        a = run.compute(self.g,self.w,4,"learned",self.u,self.o)
        b = run.compute(g,self.w,4,"learned",self.u,self.o)
        np.testing.assert_allclose(a["p"],b["p"],atol=1e-6)
        np.testing.assert_array_equal(a["reward"],b["reward"])

    def test_gradient_finite_difference(self):
        operations = np.array([[0,1,2,3,0],[2,3,1,0,2],[3,2,3,1,0],[1,0,2,3,1]])
        advantage = np.array([.5,-.5,.5,.5,-.5],np.float32)
        noise = run.make_noise(np.random.default_rng(96),4,5,14,4,.05)
        tr = run.compute(self.g,self.w,4,"learned",self.u,self.o,fixed=operations,noise=noise)
        choices = tr["choices"].copy()
        grad = run.gradient(self.g,self.w,tr,advantage,"learned")
        b = np.arange(5)
        def loss():
            tr = run.compute(self.g,self.w,4,"learned",self.u,self.o,fixed=operations,noise=noise)
            likelihood = np.log(tr["p"][b,choices])
            for rec in tr["records"]:
                likelihood += np.log(rec[1][b,rec[2]])
            return float(-(advantage*likelihood).mean())
        for key in self.w:
            for index in [tuple(0 for _ in self.w[key].shape),
                          tuple(d-1 for d in self.w[key].shape)]:
                old = self.w[key][index]
                eps = .002
                self.w[key][index] = old+eps
                a = loss()
                self.w[key][index] = old-eps
                z = loss()
                self.w[key][index] = old
                self.assertAlmostEqual((a-z)/(2*eps),grad[key][index],delta=.0003,
                                      msg=f"{key} {index}")

    def test_noise_creates_distinct_equal_depth_workspaces(self):
        fixed = np.array([[0]*5,[1]*5])
        a = run.compute(self.g,self.w,2,"learned",self.u[:2],self.o,fixed=fixed)
        np.testing.assert_array_equal(a["states"][:,0],a["states"][:,1])
        noise = run.make_noise(np.random.default_rng(96),2,5,14,4,.05)
        b = run.compute(self.g,self.w,2,"learned",self.u[:2],self.o,fixed=fixed,noise=noise)
        self.assertGreater(b["diversity"],.01)
        c = run.compute(self.g,self.w,2,"learned",self.u[:2],self.o,fixed=fixed,noise=noise)
        np.testing.assert_array_equal(b["states"],c["states"])

    def test_schedule(self):
        self.assertEqual(run.arm("learned-switch",5,10),"learned")
        self.assertEqual(run.arm("learned-switch",6,10),"serial")


if __name__ == "__main__":
    unittest.main()
