"""Indicatieve koppeling van het openbare adrespunt aan de kadastrale kaart."""
import argparse
from datetime import datetime, timezone
from http.client import HTTPException
import json
from pathlib import Path
import re
import sys
from urllib.request import build_opener, HTTPRedirectHandler, Request

API = "https://api.pdok.nl/kadaster/brk-kadastrale-kaart/ogc/v1/collections/perceel/items"
MAP = Path(__file__).resolve().parent


class GeenDoorsturing(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def ophalen(url):
    request = Request(url, headers={"User-Agent": "Perceelproef/1.0"})
    with build_opener(GeenDoorsturing).open(request, timeout=15) as antwoord:
        data = antwoord.read(2_000_001)
    if not 0 < len(data) <= 2_000_000:
        raise ValueError("Lege of te grote bronrespons")
    return json.loads(data)


def in_ring(x, y, ring):
    if len(ring) < 4 or ring[0] != ring[-1]:
        raise ValueError("Onvolledige ring")
    binnen = False
    for (a,b), (c,d) in zip(ring, ring[1:]):
        if not (3 <= a <= 8 and 50 <= b <= 54):
            raise ValueError("Controleer het coördinatenstelsel")
        if (a,b) == (c,d):
            continue
        t = max(0, min(1, ((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)))
        if (x-a-t*(c-a))**2 + (y-b-t*(d-b))**2 < 1e-12:
            raise ValueError("Punt op of vlak bij een grens")
        if (b > y) != (d > y) and x < a+(c-a)*(y-b)/(d-b):
            binnen = not binnen
    return binnen


def bevat(x, y, geo):
    if geo["type"] not in ("Polygon", "MultiPolygon"):
        raise ValueError("Onverwachte geometrie")
    vlakken = geo["coordinates"]
    if geo["type"] == "Polygon":
        vlakken = [vlakken]
    for vlak in vlakken:
        if in_ring(x, y, vlak[0]) and not any(in_ring(x, y, ring) for ring in vlak[1:]):
            return True
    return False


def koppel(dossier, haal=ophalen):
    adres = dossier["adres"]
    match = re.fullmatch(r"POINT\(([0-9.]+) ([0-9.]+)\)", adres["centroide_ll"])
    if not match or not re.fullmatch(r"\d{16}", adres["nummeraanduiding_id"]):
        raise ValueError("Ongeldig adrespunt of nummeraanduiding")
    x, y = map(float, match.groups())
    if not (3 < x < 8 and 50 < y < 54):
        raise ValueError("Ongeldig punt voor Europees Nederland")
    d = .00001
    url = API + f"?bbox={x-d:.8f},{y-d:.8f},{x+d:.8f},{y+d:.8f}&limit=20&f=json"
    data = haal(url)
    if data["type"] != "FeatureCollection" or any(l["rel"] == "next" for l in data["links"]):
        raise ValueError("Onvolledige kaartrespons")
    treffers = [f for f in data["features"] if bevat(x, y, f["geometry"])]
    if len(treffers) != 1:
        raise ValueError("Geen unieke vlakmatch")
    p = treffers[0]["properties"]
    if p["status_historie_waarde"] != "Geldig" or not p["kadastrale_grootte_waarde"] > 0:
        raise ValueError("Geldigheid of grootte controleren")
    return {
        "status": "indicatief", "vrijgave": False,
        "nummeraanduiding_id": adres["nummeraanduiding_id"], "adrespunt": [x,y],
        "adresbron_utc": dossier["tijd_utc"], "bron": "Kadaster via PDOK · Kadastrale kaart · selectie op adrespunt",
        "licentie": "https://creativecommons.org/licenses/by/4.0/deed.nl", "url": url,
        "opgehaald_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "gemeente": p["kadastrale_gemeente_waarde"], "akr": p["akr_kadastrale_gemeente_code_waarde"],
        "sectie": p["sectie"], "perceelnummer": p["perceelnummer"],
        "grootte_m2": p["kadastrale_grootte_waarde"], "soort_grootte": p["soort_grootte_waarde"],
        "beperking": "Alleen het perceel rond het adrespunt. Controleer het volledige bouwvlak en eventuele andere percelen apart. Geen bewijs van grenzen, eigendom of rechten.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--invoer", type=Path, default=MAP.parent / "bronnen" / "voorbeeld.json")
    parser.add_argument("--uit", type=Path)
    args = parser.parse_args()
    try:
        bron = json.loads(args.invoer.read_text(encoding="utf-8"))
        tekst = json.dumps(koppel(bron), indent=2, ensure_ascii=False)
        if args.uit:
            with args.uit.open("x", encoding="utf-8") as bestand:
                bestand.write(tekst+"\n")
        print(tekst)
    except (OSError, HTTPException, ValueError, TypeError, KeyError, IndexError, RecursionError):
        print("Geen bevestigde koppeling. Controleer invoer, netwerk, vlakmatch en nieuw uitvoerpad.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
