"""Pre-freeze development controls, not the 80 scored fixtures."""
import copy
import math
from pathlib import Path
import tempfile
import unittest
from benchmarks.package_benchmark.common import solve,canonical,digest
from benchmarks.package_benchmark.fixtures import row
from benchmarks.package_benchmark.stores import SQLiteStore


class PackageBenchmarkDevelopmentTests(unittest.TestCase):
    def test_independent_one_mobile_pool_closed_form(self):
        o={'solver':{'cells':1},'analysis':{'feed_mg_h':2.,'phase_h':1.,'times_h':[0.,.25,1.,1.7,2.]},
           'model':{'capture_rate':0.,'release_rate':.5},'source':{'tracer':{'mean_h':1.}}}
        result=solve(o)
        for sample in result['samples']:
            t=sample['time_h']
            x=2*(1-math.exp(-t)) if t<=1 else 2*(1-math.exp(-1))*math.exp(-(t-1))
            self.assertAlmostEqual(sample['remaining_mg'],x,places=12)
            self.assertAlmostEqual(sample['outlet_mg_h'],x,places=12)
            self.assertAlmostEqual(sample['export_mg'],2*min(t,1)-x,places=12)
        self.assertAlmostEqual(result['balance_mg'],0.,places=12)

    def test_sqlite_real_rollback_and_removed_atomicity(self):
        with tempfile.TemporaryDirectory() as d:
            store=SQLiteStore(Path(d)/'check.sqlite')
            for atomic in [True,False]:
                case=str(atomic)
                self.assertEqual(store.rollback_probe(case,row(case,'development',1,{'x':1}),atomic),0 if atomic else 1)
            store.close()

    def test_canonical_hash_is_order_independent_but_value_sensitive(self):
        self.assertEqual(digest({'a':1,'b':2}),digest({'b':2,'a':1}))
        self.assertNotEqual(digest({'a':1}),digest({'a':2}))


if __name__=='__main__': unittest.main()
