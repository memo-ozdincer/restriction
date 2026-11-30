import unittest
import numpy as np
import corridor as base
import run


class Tests(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(11)
        self.boards=[base.make_board(rng) for _ in range(3)]
        self.P=base.init_params(np.random.default_rng(23),4)
        self.groups=4

    def batch(self,mode,sigma=.1):
        return run.archive_batch(self.P,self.boards,self.groups,
            np.random.default_rng(14),np.random.default_rng(15),
            np.random.default_rng(16),np.random.default_rng(17),mode,sigma)

    def test_donor_provenance(self):
        bank=run.prefix_bank(self.P,self.boards,self.groups,np.random.default_rng(1),True,.1)
        pos=np.repeat([b.root for b in self.boards],self.groups)
        for mode in ("fixed","independent","same","unrelated","scrambled"):
            ids=run.select_donors(bank,self.boards,pos,self.groups,mode,np.random.default_rng(5))
            donors=np.array([bank["meta"][j][0] for j in ids])
            recipients=np.repeat(np.arange(len(self.boards)),self.groups)
            self.assertTrue(np.all(donors!=recipients) if mode=="unrelated" else np.all(donors==recipients))
            if mode in ("fixed","independent"):
                self.assertEqual(len(set(ids)),len(ids))
        self.assertEqual(bank["nprefix"],len(self.boards)*3*self.groups)

    def test_fixed_matches_direct_gradient(self):
        a,c=self.batch("fixed",0)
        b,d=base.weighted_training_batch(self.P,self.boards,self.groups,
            np.random.default_rng(14),np.random.default_rng(15),"fixed")
        for k in a:
            np.testing.assert_allclose(a[k],b[k],atol=1e-6,rtol=1e-5)
        self.assertEqual(c["wins"],d["wins"])
        self.assertEqual(c["primitive_moves"],d["primitive_moves"])
        self.assertEqual(c["reused_uses"],0)

    def test_matched_compute_and_reuse(self):
        baseline=None
        for mode in ("fixed","independent","same","unrelated","scrambled"):
            g,c=self.batch(mode)
            summary={k:c[k] for k in ("donor_prefix_ticks","suffix_ticks","active_ticks",
                "padded_ticks","snapshot_uses","generated_donors","attempts")}
            baseline=summary if baseline is None else baseline
            self.assertEqual(summary,baseline)
            self.assertEqual(c["active_ticks"],180)
            self.assertTrue(all(np.isfinite(x).all() for x in g.values()))
            if mode in ("fixed","independent"):
                self.assertEqual(c["reused_uses"],0)
            if mode in ("same","scrambled"):
                self.assertGreater(c["reused_uses"],0)
            if mode=="unrelated":
                self.assertEqual(c["same_observation_uses"],0)
            else:
                self.assertEqual(c["same_observation_uses"],c["snapshot_uses"])

    def test_scattered_gradient(self):
        # Two recipients share one donor; a third uses unrelated board donor;
        # fixed random signs model scrambled-state derivative too.
        B=3; G=4
        xboards=self.boards
        nb,mask,x=base.pack(xboards)
        pos=np.array([b.root for b in xboards]);valid=x[:,:,0,None]
        cand=np.array([[p[0] for p in b.options[j]] for b,j in zip(xboards,pos)])
        signs=np.random.default_rng(29).choice([-1,1],size=(B,x.shape[1],4)).astype('f')
        adv=np.array([.5,-.3,.2],dtype='f')
        action=np.array([0,1,0])
        rows=np.arange(B)
        ids=None
        def trace():
            bank=run.prefix_bank(self.P,xboards,G,np.random.default_rng(31),True,.1)
            donors=np.array([bank["index"][0,pos[0]],bank["index"][0,pos[0]],
                             bank["index"][2,pos[2]]+1])
            pr,_,ca,_,_=base.forward(self.P,nb,mask,x,pos,cand,np.full(B,3),3,
                     np.random.default_rng(33),"hidden_noise",
                     h0=bank["states"][donors]*signs*valid)
            return bank,donors,pr,ca
        bank,ids,pr,ca=trace()
        dl=pr.copy();dl[rows,action]-=1;dl*=adv[:,None]/B
        grads,dh=run.backward_state(self.P,ca,dl)
        d=np.zeros_like(bank["states"]);np.add.at(d,ids,dh*signs*valid)
        extra,_=run.backward_state(self.P,bank["cache"],np.zeros((bank["nprefix"],2),'f'),d)
        for k in grads:grads[k]+=extra[k]
        def loss():
            _,_,p,_=trace()
            return float(-(adv*np.log(p[rows,action])).mean())
        for key in self.P:
            ix=tuple(0 for _ in self.P[key].shape)
            old=self.P[key][ix]; eps=.002
            self.P[key][ix]=old+eps;a=loss()
            self.P[key][ix]=old-eps;b=loss()
            self.P[key][ix]=old
            self.assertAlmostEqual((a-b)/(2*eps),grads[key][ix],delta=.0002,msg=key)

    def test_assignment_stage_and_dose(self):
        results={m:self.batch(m)[1] for m in ("fixed","independent","permute","root-only","late-only","all-shared","same")}
        for m in ("fixed","independent","permute"):
            self.assertEqual(results[m]["decision0_reuse"],0)
            self.assertEqual(results[m]["decision1_reuse"],0)
        self.assertEqual(results["root-only"]["decision1_reuse"],0)
        self.assertGreater(results["root-only"]["decision0_reuse"],0)
        self.assertEqual(results["late-only"]["decision0_reuse"],0)
        self.assertGreater(results["late-only"]["decision1_reuse"],0)
        self.assertEqual(results["all-shared"]["decision0_reuse"],len(self.boards)*(self.groups-1))
        for m,r in results.items():
            self.assertEqual(r["decision0_reuse"]+r["decision1_reuse"],r["reused_uses"])
            for d in (0,1):
                for t in ("shared","distinct"):
                    self.assertLessEqual(r[f"decision{d}_{t}_action_agree"],r[f"decision{d}_{t}_pairs"])
            self.assertEqual(r["active_ticks"],results["fixed"]["active_ticks"])

    def test_independent_assignment_rng_irrelevant(self):
        a=self.batch("independent")[0]
        b,_=run.archive_batch(self.P,self.boards,self.groups,np.random.default_rng(14),np.random.default_rng(15),
                    np.random.default_rng(999),np.random.default_rng(17),"independent")
        for k in a: np.testing.assert_array_equal(a[k],b[k])

    def test_schedule(self):
        self.assertEqual(run.phase_mode("same-switch",100,100,400),"prefix")
        self.assertEqual(run.phase_mode("same-switch",400,100,400),"same")
        self.assertEqual(run.phase_mode("same-switch",401,100,400),"fixed")

if __name__=="__main__":
    unittest.main()
