"""Uitvoeren met python3 -B -m unittest discover -s toets"""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import controle

DIR = Path(__file__).resolve().parent


def lees(naam="herstel"):
    return json.loads((DIR / (naam + ".json")).read_text(encoding="utf-8"))


class TestControle(unittest.TestCase):
    def test_netwerk(self):
        r = controle.toets(lees())
        self.assertEqual(len(r["register"]), 22)
        self.assertEqual(Counter(k["code"][0] for k in r["register"]), {"S": 10, "R": 11, "M": 1})
        paren = Counter("".join(sorted(k["relatie"])) for k in r["register"])
        self.assertEqual(len(paren), 20)
        self.assertEqual({p for p, n in paren.items() if n == 2}, {"CJ", "GI"})
        self.assertEqual(set("".join(paren)), set(controle.ASPECT))

    def test_afwijking(self):
        r = controle.toets(lees("fout"))
        self.assertFalse(r["vrijgave"])
        self.assertEqual(r["afwijkingen"], 1)
        self.assertEqual(r["register"][5]["fouten"], ["V04"])
        self.assertEqual(r["varianten"][4]["controles"][5]["norm"], 3240)
        self.assertEqual(r["varianten"][4]["controles"][5]["waarde"], 3180)
        self.assertEqual(r["varianten"][4]["investering_eur"], 9375080)

    def test_herstel(self):
        r = controle.toets(lees())
        self.assertFalse(r["vrijgave"])
        self.assertEqual(r["afwijkingen"], 0)
        self.assertEqual(sum(k["status"] == "OPEN" for k in r["register"]), 12)
        self.assertEqual(sum(len(v["controles"]) for v in r["varianten"]), 90)
        self.assertEqual(r["varianten"][4]["investering_eur"], 9486944)
        self.assertEqual(r["varianten"][4]["residu_eur"], 5829456)
        self.assertEqual(r["varianten"][4]["stress_residu_eur"], 4609942)
        self.assertEqual(r["varianten"][2]["stress_residu_eur"], 4639932)

    def test_elk_script_blokkeert(self):
        wijzigingen = [
            ("mandaat_eur", 1), ("bvo_m2", 1500), ("dak_bruikbaar_m2", 10),
            ("procedure_min_eur", 200000), ("procedure_dagen", 365),
            ("gbo_m2", 3200), ("eindwaarde_eur", 1), ("investering_eur", 1),
            ("sociaal_min_pct", 45), ("koop_contract_eur", 2),
        ]
        for nummer, (k, x) in enumerate(wijzigingen):
            with self.subTest(k=k):
                data = lees()
                doel = data["basis"] if k in data["basis"] else data["varianten"][4]
                doel[k] = x
                r = controle.toets(data)
                self.assertFalse(r["vrijgave"])
                self.assertIn("V04", r["register"][nummer]["fouten"])

    def test_ongeldige_invoer(self):
        for k, waarde in [("woningen", True), ("extra", 1), ("aanvraag", "2027-02-29"),
                          ("id", "V03"), ("sociaal", -1), ("gbo_m2", 2.5), ("koper", "Onbekend")]:
            with self.subTest(k=k):
                data = lees()
                data["varianten"][4][k] = waarde
                with self.assertRaises(ValueError):
                    controle.toets(data)
        data = lees()
        data["varianten"].pop()
        with self.assertRaises(ValueError):
            controle.toets(data)
        with self.assertRaises(ValueError):
            json.loads('{"x":4,"x":6}', object_pairs_hook=controle.uniek)

    def test_cli_en_overschrijfbeveiliging(self):
        with tempfile.TemporaryDirectory() as pad:
            for bron, status in [("fout", 1), ("herstel", 0), ("herstel", 2), ("onbekend", 2)]:
                uit = Path(pad) / bron
                run = subprocess.run([sys.executable, "-B", str(DIR / "controle.py"),
                                      str(DIR / (bron + ".json")), "--uit", str(uit)], capture_output=True)
                self.assertEqual(run.returncode, status)
                if status < 2:
                    geschreven = json.loads(uit.with_suffix(".json").read_text(encoding="utf-8"))
                    self.assertFalse(geschreven["vrijgave"])
                    self.assertEqual(geschreven, lees("rapport-" + bron))
                    self.assertIn("geen vrijgave", uit.with_suffix(".html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
