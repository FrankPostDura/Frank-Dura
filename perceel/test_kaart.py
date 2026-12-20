"""Offline geometrie- en blokkadetests met fictieve kaartvlakken."""
import unittest
import kaart

RING = [[4,51],[5,51],[5,52],[4,52],[4,51]]
GAT = [[4.4,51.4],[4.4,51.6],[4.6,51.6],[4.6,51.4],[4.4,51.4]]
BRON = {"adres": {"centroide_ll": "POINT(4.5 51.5)", "nummeraanduiding_id":"0000000000000000"}, "tijd_utc":"2026-01-01T12:00:00Z"}
VLAK = {"geometry":{"type":"MultiPolygon","coordinates":[[RING]]}, "properties":{
    "status_historie_waarde":"Geldig","kadastrale_grootte_waarde":42,
    "akr_kadastrale_gemeente_code_waarde":"DEMO","kadastrale_gemeente_waarde":"Fictief",
    "sectie":"A","perceelnummer":2,"soort_grootte_waarde":"Vastgesteld"}}


def bron(n=1, links=None):
    return lambda url: {"type":"FeatureCollection", "features":[VLAK]*n,"links":links or []}


class TestKaart(unittest.TestCase):
    def test_ring(self):
        geo = {"type":"Polygon", "coordinates":[RING,GAT]}
        self.assertTrue(kaart.bevat(4.1,51.2,geo))
        self.assertFalse(kaart.bevat(4.5,51.5,geo))
        self.assertFalse(kaart.bevat(5.5,51.5,geo))

    def test_grens(self):
        for x in (4, 4.0000001, 5):
            with self.assertRaises(ValueError):
                kaart.in_ring(x,51.2,RING)

    def test_geen_uniek_antwoord(self):
        for haal in (bron(0),bron(2),bron(1,[{"rel":"next"}])):
            with self.assertRaises(ValueError):
                kaart.koppel(BRON,haal)

    def test_match(self):
        resultaat = kaart.koppel(BRON, bron())
        self.assertEqual(resultaat["grootte_m2"],42)
        self.assertFalse(resultaat["vrijgave"])
        self.assertTrue(resultaat["url"].startswith(kaart.API+"?bbox="))
        self.assertNotIn("0000000000000000",resultaat["url"])


if __name__ == "__main__":
    unittest.main()
