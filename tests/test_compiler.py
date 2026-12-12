import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from fractions import Fraction
from philemma.algebra import expression, CompileError, evaluate
from philemma.compiler import compile_source, verify_package, digest, affected
from philemma.__main__ import load

ROOT=Path(__file__).resolve().parents[1]
def fixture(name='altermath'):
    return json.loads((ROOT/'examples'/f'{name}.philem').read_text())
def rehash(p):
    p['package_sha256']=digest({k:v for k,v in p.items() if k!='package_sha256'})

class CompilerTests(unittest.TestCase):
    def test_examples(self):
        p=compile_source(fixture())
        self.assertEqual([r['status'] for r in p['receipts']].count('verified'),5)
        self.assertEqual([r['status'] for r in p['receipts']].count('conditional'),4)
        self.assertTrue(verify_package(p,fixture()))
    def test_research(self):
        p=compile_source(fixture('research'))
        self.assertEqual([r['status'] for r in p['receipts']],['refuted','unresolved','blocked','conditional','blocked'])
        self.assertTrue(verify_package(p))
    def test_deterministic(self):
        self.assertEqual(compile_source(fixture()),compile_source(fixture()))
    def test_dependency_used(self):
        p=compile_source(fixture())
        receipt=next(r for r in p['receipts'] if r['id']=='mirror_scale')
        self.assertEqual(receipt['certificate'],['0','-1'])
    def test_impact(self):
        self.assertEqual(affected(fixture(),'decimal_scale'),['decimal_scale','mirror_scale'])
    def test_replay_has_no_search(self):
        p=compile_source(fixture())
        with patch('philemma.compiler.solve',side_effect=AssertionError),patch('philemma.compiler.counterexample',side_effect=AssertionError):
            self.assertTrue(verify_package(p))
    def test_invalid_proof_rehashed(self):
        p=compile_source(fixture())
        next(r for r in p['receipts'] if r['id']=='decimal_scale')['certificate']=['99']
        rehash(p)
        with self.assertRaises(CompileError):verify_package(p)
    def test_invalid_witness_rehashed(self):
        p=compile_source(fixture('research'))
        p['receipts'][0]['witness']={'x':'0','y':'0'}
        rehash(p)
        with self.assertRaises(CompileError):verify_package(p)
    def test_status_promotion_rehashed(self):
        p=compile_source(fixture('research'))
        p['receipts'][1].update(status='conditional',certificate=['1'])
        rehash(p)
        with self.assertRaises(CompileError):verify_package(p)
    def test_blocked_promotion_rehashed(self):
        p=compile_source(fixture('research'))
        p['receipts'][4].update(status='verified',certificate=['1'])
        rehash(p)
        with self.assertRaises(CompileError):verify_package(p)
    def test_dependency_digest_rehashed(self):
        p=compile_source(fixture())
        next(r for r in p['receipts'] if r['id']=='mirror_scale')['dependencies'][0]['sha256']='0'*64
        rehash(p)
        with self.assertRaises(CompileError):verify_package(p)
    def test_expected_source_binding(self):
        s=fixture();p=compile_source(s);s['module']='Different'
        with self.assertRaises(CompileError):verify_package(p,s)
    def test_cycle(self):
        s=fixture();s['lemmas'][0]['depends_on']=['mirror_involution']
        with self.assertRaises(CompileError):compile_source(s)
    def test_unknown_dependency(self):
        s=fixture();s['lemmas'][0]['depends_on']=['absent']
        with self.assertRaises(CompileError):compile_source(s)
    def test_duplicate_lemma(self):
        s=fixture();s['lemmas'].append(copy.deepcopy(s['lemmas'][0]))
        with self.assertRaises(CompileError):compile_source(s)
    def test_expression_rejections(self):
        for bad in ['__import__("os")','x/0','1/x','x**-1','x**100','x.y','z','0.1','True','x[0]']:
            with self.subTest(bad=bad),self.assertRaises(CompileError):expression(bad,['x'])
    def test_exact_rational(self):
        self.assertEqual(evaluate(expression('x/3 + x/6',['x']),[Fraction(1)]),Fraction(1,2))
    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.json';p.write_text('{"x":1,"x":2}')
            with self.assertRaises(CompileError):load(p)
    def test_conditional_assumptions_not_discarded(self):
        p=compile_source(fixture('research'))
        self.assertEqual(p['receipts'][3]['status'],'conditional')
        self.assertEqual(p['receipts'][4]['blocked_by'],['conditional'])
    def test_contradiction_is_not_unconditional(self):
        s=fixture('research');s['lemmas']=[{'id':'test','assumptions':[['1','0']],'claim':['1','0'],'depends_on':[]}]
        self.assertEqual(compile_source(s)['receipts'][0]['status'],'conditional')

if __name__=='__main__':unittest.main()
