import copy
import json
import unittest
from decimal import Decimal
from pathlib import Path
from product_demo.core import analyze, band, coverage_days, monthly_reference, number, transitions

DATA = json.loads((Path(__file__).resolve().parents[1]/'examples/scenario.json').read_text())

class LifecycleTests(unittest.TestCase):
    def test_coverage(self): self.assertEqual(coverage_days(50,100),15)
    def test_negative_balance(self): self.assertEqual(coverage_days(-10,None),0)
    def test_no_reference(self): self.assertIsNone(coverage_days(10,None))
    def test_zero_reference(self): self.assertIsNone(coverage_days(10,0))
    def test_bands(self):
        self.assertEqual([band(Decimal(str(x))) for x in (0,7,7.01,14,14.01,21,21.01,28,28.01)], ['0 dias','Até 7 dias','Até 14 dias','Até 14 dias','Até 21 dias','Até 21 dias','Até 28 dias','Até 28 dias','Acima de 28 dias'])
    def test_reference_stable(self): self.assertEqual(monthly_reference([100]*12),100)
    def test_reference_low_month(self): self.assertEqual(monthly_reference([100]*11+[0]),100)
    def test_reference_recent_shift(self): self.assertEqual(monthly_reference([50]*6+[100]*6),100)
    def test_reference_missing(self): self.assertIsNone(monthly_reference([None]*12))
    def test_reference_length(self):
        with self.assertRaises(ValueError): monthly_reference([10])
    def test_reference_negative(self):
        with self.assertRaises(ValueError): monthly_reference([100]*11+[-1])
    def test_bad_numbers(self):
        for v in (True,'NaN','Infinity','abc',None):
            with self.subTest(v=v), self.assertRaises(ValueError): number(v)
    def test_suspension_order(self): self.assertEqual([r['key'] for r in analyze(DATA['current'])['suspension']],['001-A','002-A','003-B','008-A','004-A'])
    def test_activation_order(self): self.assertEqual([r['key'] for r in analyze(DATA['current'])['activation']],['005-A','006-A'])
    def test_missing_reference_review(self): self.assertEqual([r['key'] for r in analyze(DATA['current'])['review']],['007-A'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): analyze(DATA['current']+[DATA['current'][0]])
    def test_invalid_origin(self):
        rows=copy.deepcopy(DATA['current']); rows[0]['origin']='XX'
        with self.assertRaises(ValueError): analyze(rows)
    def test_invalid_flag(self):
        rows=copy.deepcopy(DATA['current']); rows[0]['active']=1
        with self.assertRaises(ValueError): analyze(rows)
    def test_wrong_origin_po(self):
        rows=copy.deepcopy(DATA['current']); rows[0].update(process_qty=0,finished_po_qty=10)
        r=next(r for r in analyze(rows)['suspension'] if r['key']=='001-A')
        self.assertEqual(r['supply'],'Sem reposição identificada')
    def test_transitions(self):
        r=transitions(DATA['previous'],DATA['current'],DATA['observed_on'])
        self.assertEqual([(e['key'],e['event']) for e in r['events']],[('002-A','released'),('005-A','suspended')])
        self.assertEqual(r['missing'],['012-A']); self.assertEqual(r['added'],['008-A'])
    def test_deterministic(self): self.assertEqual(analyze(DATA['current']),analyze(list(reversed(DATA['current']))))
    def test_invalid_date(self):
        with self.assertRaises(ValueError): transitions(DATA['previous'],DATA['current'],'2026-02-30')

if __name__=='__main__': unittest.main()
