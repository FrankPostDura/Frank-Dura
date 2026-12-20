import os, unittest,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from extra.indicator import lees
import werkdag

class Proef(unittest.TestCase):
    def test_ep_geen_geheim(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(PermissionError):
                lees('0599010000156729',lambda *a:self.fail())
    def test_ep_scope(self):
        with patch.dict(os.environ,{'EP_ONLINE_KEY':'TEST'}):
            record=dict(BAGVerblijfsobjectID='0599010000156729',Energieklasse='X',Geldig_tot='test',Registratiedatum='test',Status='test',Certificaathouder='weglaten')
            r=lees(record['BAGVerblijfsobjectID'],lambda *a:[record])
            self.assertNotIn('Certificaathouder',r['resultaat'][0])
            with self.assertRaises(ValueError):
                lees('0599010000156728',lambda *a:[record])
    def test_lbm(self):
        p=werkdag.read('extra/buurt.json')['resultaat']
        data=lambda url:{'features':[{'properties':p}]}
        self.assertEqual(lees('BU05990110',data)['resultaat']['kscore'],8)
        with self.assertRaises(ValueError):
            lees('BU05990111',data)
    def test_dag(self):
        x=werkdag.verzamel(False,None)
        tekst,fouten=werkdag.rapport(*x,False)
        self.assertFalse(fouten)
        self.assertEqual(tekst.count('## '),4)
        self.assertIn('Opgeslagen',tekst)
        self.assertIn('3DBAG',tekst)
        x[-1]['bronnen']['koop']={'status':'onbekend'}
        tekst,fouten=werkdag.rapport(*x,True)
        self.assertIn('koop',fouten)
        self.assertIn('Onvolledig',tekst)
        self.assertNotIn('140 publicaties',tekst)
    def test_rollen(self):
        import tomllib
        root=werkdag.ROOT
        p=root/'heyma-vgo'/'skills'
        roles=list((root/'.codex'/'agents').glob('*.toml'))
        self.assertEqual(len(roles),17)
        for f in roles:
            rol=tomllib.loads(f.read_text())
            self.assertEqual(rol['sandbox_mode'],'read-only')
            self.assertIn(rol['developer_instructions'],(p/f.stem.replace('_','-')/'SKILL.md').read_text())
        for f in (p/'heyma-regie/scripts').rglob('*'):
            if f.is_file() and f.suffix in ('.py','.json'):
                self.assertEqual(f.read_bytes(),(root/f.relative_to(p/'heyma-regie/scripts')).read_bytes())
