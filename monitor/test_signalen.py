import json
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

try:
    from . import signalen as s
except ImportError:
    import signalen as s


DAG = date(2026, 12, 20)
XML = f"""<result xmlns:d='{s.DC[1:-1]}'><numberOfRecords>1</numberOfRecords>
<records><record><d:title>Testvergunning</d:title><d:identifier>gmb-2026-123</d:identifier>
<d:creator>Rotterdam</d:creator><d:date>2026-12-17</d:date>
<d:type>omgevingsvergunning</d:type></record></records></result>""".encode()
RVO = dict(id='test', title='Verduurzaming vastgoed', changed='2026-12-18T23:30:00+00:00',
           url='/subsidies-financiering/test')


class MonitorTest(unittest.TestCase):
    def test_koop(self):
        urls, aantal, rijen = s.publicaties(DAG, lambda url: XML)
        self.assertIn('2026-12-14', urls[0])
        self.assertEqual(aantal, 1)
        self.assertEqual(rijen[0]['url'],'https://zoek.officielebekendmakingen.nl/gmb-2026-123.html')

    def test_koop_fout(self):
        for xml in [b'<result><diagnostic/></result>', XML.replace(b'Rotterdam',b'Den Haag'),
                    XML.replace(b'12-17',b'12-13'), XML.replace(b'2026-123', b'2026-/x'),
                    XML.replace(b'>1<',b'>2<')]:
            with self.assertRaises(ValueError):
                s.publicaties(DAG, lambda url: xml)

    def test_koop_leeg(self):
        self.assertEqual(s.publicaties(DAG, lambda url: b'<result><numberOfRecords>0</numberOfRecords></result>')[1],0)

    def test_rvo(self):
        _, aantal, rijen = s.regelingen(DAG, lambda url: json.dumps([RVO, dict(RVO,id='twee',title='Anders')]))
        self.assertEqual(aantal, 2)
        self.assertEqual(len(rijen),1)
        self.assertEqual(rijen[0]['datum'],'2026-12-19')

    def test_rvo_adres(self):
        for pad in ('//voorbeeld.nl','https://voorbeeld.nl','/\\voorbeeld.nl'):
            with self.assertRaises(ValueError):
                s.regelingen(DAG, lambda url: json.dumps([dict(RVO,url=pad)]))

    def test_mutaties_en_fout(self):
        with TemporaryDirectory() as d:
            mapnaam = Path(d)
            def run(titel):
                def bron(dag):
                    if not titel:
                        raise TimeoutError()
                    return ['url'], 1, [dict(id='abc',datum='2026-01-01',gewijzigd='',titel=titel)]
                rapport, fout = s.uitvoeren(mapnaam, {'test':bron}, DAG)
                self.assertEqual(fout, not titel)
                return rapport['bronnen']['test']
            self.assertTrue(run('een')['eerste_meting'])
            self.assertEqual(run('een')['mutaties'],0)
            self.assertEqual(run('twee')['mutaties'],1)
            fout = run(None)
            self.assertEqual(fout['status'],'onbekend')
            self.assertFalse('mutaties' in fout)
            self.assertEqual(run('twee')['mutaties'],0)


if __name__ == '__main__':
    unittest.main()
