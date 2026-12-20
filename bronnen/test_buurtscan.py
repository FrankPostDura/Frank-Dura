"""Offlinecontroles met gesimuleerde diensten en één vastgelegd openbaar voorbeeld."""
import json
from pathlib import Path
import unittest
try:
    from . import buurtscan as b
except ImportError:
    import buurtscan as b


class TestBuurtscan(unittest.TestCase):
    def setUp(self):
        self.voorbeeld = json.loads(Path(__file__).with_name("voorbeeld.json").read_text(encoding="utf-8"))
        self.locatie = {**self.voorbeeld["adres"], "bron": "BAG", "type": "adres",
                        "postcode": "3011AD", "huisnummer": 40}
        self.kaart = {"properties": {"buurtcode": "BU05990110", "gemeentecode": "GM0599",
                                     "buurtnaam": "Stadsdriehoek", "woningvoorraad": 11131,
                                     "aantal_inwoners": 20440},
                      "geometry": {"type": "Polygon", "coordinates": [
                          [[4, 51], [5, 51], [5, 52], [4, 52], [4, 51]]]}}
        self.meta = [{"Identifier": k, "Title": naam, "Unit": eenheid}
                     for k, (naam, eenheid) in b.INDICATOREN.items()]
        self.rijen = [{"Measure": f["code"], "ValueAttribute": "None", "WijkenEnBuurten": f["gebied"],
                       "Value": f["waarde"]} for f in reversed(self.voorbeeld["feiten"])]

    def lees(self, url):
        if url.startswith(b.LOC):
            return {"response": {"numFound": 1, "docs": [self.locatie]}}
        if url.startswith(b.GEO):
            return {"features": [self.kaart]}
        if url.startswith(b.CBS + "Observations"):
            return {"value": self.rijen}
        if url == b.CBS + "MeasureCodes":
            return {"value": self.meta}
        if url.startswith(b.BAG):
            raise ValueError("BAG offline")
        raise AssertionError(url)

    def test_juiste_cijfers_ook_bij_andere_volgorde_en_defecte_bag(self):
        data = b.scan("3011 ad", "40", self.lees)
        self.assertEqual(self.voorbeeld["feiten"], data["feiten"])
        self.assertEqual(data["status"], "controle_nodig")
        self.assertEqual(data["bronnen"]["verblijfsobject"]["status"], "fout")
        self.assertNotIn("pand", data)

    def test_verkeerd_nummer(self):
        self.assertEqual(b.scan("3011AD", "41", self.lees)["status"], "geblokkeerd")

    def test_geen_zoekopdracht_bij_ongeldige_invoer(self):
        for pc, nr in [("3011AD", "40A"), ("3011AD&x=3", "40"), ("", "40")]:
            self.assertFalse(b.scan(pc, nr, self.lees)["bronnen"])

    def test_meerdere_adressen(self):
        data = b.scan("3011AD", "40", lambda url: {"response": {"numFound": 2}})
        self.assertEqual(data["status"], "geblokkeerd")
        self.assertEqual(list(data["bronnen"]), ["locatie"])

    def test_locatie_in_uitsparing_polygon(self):
        self.kaart["geometry"]["coordinates"].append([[4.4, 51.9], [4.5, 51.9], [4.5, 52], [4.4, 52], [4.4, 51.9]])
        data = b.scan("3011AD", "40", self.lees)
        self.assertNotIn("cbs", data["bronnen"])
        self.assertFalse(data["feiten"])

    def test_buurtnaam_wijkt_af(self):
        self.locatie["buurtnaam"] = "Andere buurt"
        self.assertNotIn("cbs", b.scan("3011AD", "40", self.lees)["bronnen"])

    def test_kaart_en_tabel_wijken_af(self):
        self.kaart["properties"]["woningvoorraad"] -= 1
        self.assertFalse(b.scan("3011AD", "40", self.lees)["feiten"])

    def test_definitie_verandert(self):
        self.meta[-1]["Unit"] = "m"
        self.assertFalse(b.scan("3011AD", "40", self.lees)["feiten"])

    def test_ontbrekend_is_geen_nul(self):
        self.rijen[0]["Value"] = None
        data = b.scan("3011AD", "40", self.lees)
        self.assertEqual(len(data["feiten"]), 11)
        self.assertNotIn(self.rijen[0]["Measure"], [f["code"] for f in data["feiten"]])

    def test_dubbele_waarde(self):
        self.rijen.append(self.rijen[0])
        self.assertFalse(b.scan("3011AD", "40", self.lees)["feiten"])

    def test_onverwachte_doorverwijzing_wordt_niet_gevolgd(self):
        v = {"identificatie": self.locatie["adresseerbaarobject_id"],
             "hoofdadres_identificatie": self.locatie["nummeraanduiding_id"],
             "pand.href": ["https://example.org/pand"]}
        def lees(url):
            if url.startswith(b.BAG):
                return {"features": [{"properties": v}]}
            return self.lees(url)
        self.assertNotIn("pand", b.scan("3011AD", "40", lees)["bronnen"])

    def test_hoogte_verschil(self):
        code = "NL.IMBAG.Pand." + self.voorbeeld["pand"]["id"]
        d = {"identificatie": code, "oorspronkelijkbouwjaar": 1920, "b3_h_dak_50p": 24.705,
             "b3_h_maaiveld": 0.325, "b3_pw_onvoldoende": False, "b3_pw_bron": "ahn5",
             "b3_pw_datum": 2023, "b3_val3dity_lod22": "[303]"}
        def haal(naam, url):
            return {"feature": {"CityObjects": {code: {"attributes": d}}},
                    "metadata": {"metadata": {"referenceSystem": "test/7415"}}}
        self.assertEqual(b.hoogte(self.voorbeeld["pand"], haal), self.voorbeeld["3dbag"])
        d["b3_pw_onvoldoende"] = True
        with self.assertRaises(ValueError):
            b.hoogte(self.voorbeeld["pand"], haal)


if __name__ == "__main__":
    unittest.main()
