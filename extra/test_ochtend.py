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
        self.assertIn('ongewijzigd',dag)
        self.assertIn('Meerdere nummers in titel',dag)
        self.assertNotIn('Overige mutaties',dag)
        self.assertEqual(dag.count('https://www.rvo.nl/'),1)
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

    def test_selectie_op_titel(self):
        basis=self.r['koop'][0]
        self.r['koop']=[dict(basis,id=str(i),titel=t,status='nieuw in selectie') for i,t in enumerate([
            'Aangevraagde omgevingsvergunning renovatie A',
            'Verleende omgevingsvergunning transformatie B',
            'Ontwerp omgevingsvergunning verbouw C',
            'Ontwerp omgevingsvergunning verbouw C',
            'Aangevraagde omgevingsvergunning voor kappen op plein 2 en 3'])]
        dag,_,_=self.meet()
        self.assertIn('Aanvraag · Bestaande bouw',dag)
        self.assertIn('Verlening · Functiewijziging',dag)
        self.assertIn('Status te toetsen · Bestaande bouw',dag)
        self.assertIn('Overige mutaties',dag)
        self.assertIn('nieuw in selectie',dag)
        self.assertEqual(len(o.uitlichten(self.r['koop'])),3)
        self.assertIsNone(o.aanleiding('Nieuwbouwappartementen op nummers 12 en 14'))
        self.assertIsNone(o.aanleiding('Kappen, weg 12 en 14'))
        self.assertEqual(o.fase('Verleende en geweigerde omgevingsvergunning'),'Status te toetsen')

    def test_geen_aanwijzing(self):
        self.r['koop']=self.r['koop'][:1]
        dag,_,_=self.meet()
        self.assertIn('Geen aanwijzingen',dag)
