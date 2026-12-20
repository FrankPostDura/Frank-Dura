from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ochtend as o

class Ochtend(unittest.TestCase):
    def setUp(self):
        self.obj,self.b,self.p,self.m=o.werkdag.verzamel(False,None)
        self.r={k:v['signalen'] for k,v in self.m['bronnen'].items()}
    def meet(self):
        return o.samenstellen(self.obj,self.b,self.p,self.m,self.r,False)
    def test_maandag(self):
        self.m['peildatum_nl']='2026-12-21'
        dag,week,fouten=self.meet()
        self.assertIn('Weekselectie',week)
        self.assertIn('Maandag',dag)
        self.assertEqual(dag.count('## '),4)
        self.assertFalse(fouten)
    def test_stille_dag(self):
        for k,r in self.m['bronnen'].items():
            r['eerste_meting']=False
            for item in self.r[k]:item['status']='gelijk'
        dag,week,_=self.meet()
        self.assertIsNone(week)
        self.assertNotIn('https://',dag)
        self.assertIn('0 nieuw',dag)
    def test_deeluitval(self):
        self.m['bronnen']['koop']={'status':'onbekend'}
        dag,_,fouten=self.meet()
        self.assertIn('koop',fouten)
        self.assertIn('Onvolledig',dag)
        self.assertNotIn('140 geselecteerd',dag)
        self.assertIn('53 geselecteerd',dag)
    def test_onverwachte_url(self):
        with self.assertRaises(ValueError):
            o.link('koop',dict(url='https://example.org/',titel='test'))
    def test_titel_is_data(self):
        self.assertNotIn('@',o.tekst('test @team [link](URL)'))
        self.assertNotIn('<',o.tekst('<img>'))
    def test_telling(self):
        with self.assertRaises(ValueError):
            o.samenstellen(self.obj,self.b,self.p,self.m,self.r,True)
