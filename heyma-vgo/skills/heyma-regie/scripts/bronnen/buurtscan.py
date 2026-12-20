"""Alleen lezen. Koppel een openbaar BAG-adres aan buurtcijfers en pandgegevens."""
import argparse
from datetime import datetime, timezone
from http.client import HTTPException
import json
import math
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request

PDOK = "https://api.pdok.nl/"
LOC = PDOK + "bzk/locatieserver/search/v3_1/free"
BAG = PDOK + "kadaster/bag/ogc/v2/collections/"
GEO = PDOK + "cbs/wijken-en-buurten-2024/ogc/v1/collections/buurten/items"
CBS = "https://datasets.cbs.nl/odata/v1/CBS/85984NED/"
D3 = "https://api.3dbag.nl/collections/pand/items/"
INDICATOREN = {
    "T001036": ("Aantal inwoners", "aantal"),
    "80200": ("65 jaar of ouder", "aantal"),
    "1050010_2": ("Huishoudens totaal", "aantal"),
    "1050015": ("Eenpersoonshuishoudens", "aantal"),
    "M000297": ("Woningvoorraad", "aantal"),
    "M008258": ("Niet-woningvoorraad", "aantal"),
    "1014850_2": ("Huurwoningen totaal", "%"),
    "A047047": ("In bezit woningcorporatie", "%"),
    "M008208": ("Onbewoonde woningen", "%"),
    "M008209": ("Bouwjaar meer dan tien jaar geleden", "%"),
    "D000028": ("Afstand tot huisartsenpraktijk", "km"),
    "D000025": ("Afstand tot grote supermarkt", "km"),
}


class GeenRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def controle(ok, melding):
    if not ok:
        raise ValueError(melding)


def nu():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ophalen(url):
    req = Request(url, headers={"User-Agent": "Open-Buurtscan/1.0"})
    try:
        with build_opener(GeenRedirect).open(req, timeout=15) as result:
            data = result.read(8_000_001)
    except HTTPError as exc:
        raise ValueError("HTTP " + str(exc.code)) from exc
    except (OSError, HTTPException) as exc:
        raise ValueError("Netwerkfout. Controleer uitgaand HTTPS en de bron.") from exc
    controle(0 < len(data) <= 8_000_000, "Lege of te grote bronrespons")
    return json.loads(data)


def enkel(rijen):
    controle(len(rijen) == 1, "Geen unieke treffer. Controleer adres, toevoeging of identificatie.")
    return rijen[0]


def adres_opzoeken(pc, nr, haal):
    pc = pc.upper().replace(" ", "")
    controle(re.fullmatch(r"[1-9][0-9]{3}[A-Z]{2}", pc) and re.fullmatch(r"[1-9][0-9]{0,4}", nr),
             "Vul een Nederlandse postcode en een huisnummer zonder toevoeging in.")
    query = urlencode([("q", pc + " " + nr), ("fq", "type:adres"), ("fq", "postcode:" + pc),
                       ("fq", "huisnummer:" + nr), ("rows", "10")])
    data = haal("locatie", LOC + "?" + query)["response"]
    controle(data["numFound"] == 1, "Geen unieke PDOK-match. Controleer eventuele toevoeging.")
    a = enkel(data["docs"])
    controle(a["bron"] == "BAG" and a["type"] == "adres" and a["postcode"] == pc and
             a["huisnummer"] == int(nr) and not a.get("huisletter") and not a.get("huisnummertoevoeging"),
             "Onjuist of samengesteld adres.")
    controle(re.fullmatch(r"[0-9]{16}", a["adresseerbaarobject_id"]) and
             re.fullmatch(r"[0-9]{16}", a["nummeraanduiding_id"]), "Onbekend BAG-nummer.")
    controle(re.fullmatch(r"BU[0-9]{8}", a["buurtcode"]) and a["buurtcode"][2:6] == a["gemeentecode"],
             "Buurtcode sluit niet aan op gemeentecode.")
    return {k: a[k] for k in ("weergavenaam", "nummeraanduiding_id", "adresseerbaarobject_id", "centroide_ll",
                              "buurtcode", "buurtnaam", "gemeentecode", "gemeentenaam")}


def binnen_ring(x, y, ring):
    """Even/oneven-test op een gesloten GeoJSON-ring in CRS84."""
    controle(len(ring) >= 4 and ring[-1] == ring[0], "Ongeldige ring in buurtkaart.")
    binnen = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
        if (y1 > y) != (y2 > y) and x < x1 + (x2-x1)*(y-y1)/(y2-y1):
            binnen = not binnen
    return binnen


def in_gebied(punt, geometrie):
    xy = re.fullmatch(r"POINT\(([0-9.]+) ([0-9.]+)\)", punt)
    controle(xy and geometrie["type"] in ("Polygon", "MultiPolygon"), "Onbekende geometrie.")
    x, y = map(float, xy.groups())
    polys = geometrie["coordinates"]
    if geometrie["type"] == "Polygon":
        polys = [polys]
    return any(binnen_ring(x, y, p[0]) and not any(binnen_ring(x, y, gat) for gat in p[1:]) for p in polys)


def controleer_buurt(a, haal):
    code = a["buurtcode"]
    geom = enkel(haal("buurtkaart", GEO + "?buurtcode=" + code + "&limit=2&f=json")["features"])
    g = geom["properties"]
    controle(g["buurtcode"] == code and g["gemeentecode"] == "GM" + a["gemeentecode"] and
             g["buurtnaam"] == a["buurtnaam"] and in_gebied(a["centroide_ll"], geom["geometry"]),
             "Naam, code of locatiepunt wijkt af van de CBS-buurtkaart 2024.")
    return g


def index(rijen, veld):
    tabel = {r[veld]: r for r in rijen}
    controle(len(tabel) == len(rijen), "Dubbele CBS-code.")
    return tabel


def cijfers(a, kaart, haal):
    url = CBS + "Observations?$filter=WijkenEnBuurten%20eq%20%27" + a["buurtcode"] + "%27"
    tabel = haal("cbs", url)
    meta = haal("definities", CBS + "MeasureCodes")
    controle("@odata.nextLink" not in tabel and "@odata.nextLink" not in meta, "Onvolledig CBS-resultaat.")
    omschrijvingen = index(meta["value"], "Identifier")
    rijen = index(tabel["value"], "Measure")
    controle(rijen and all(r["WijkenEnBuurten"] == a["buurtcode"] for r in rijen.values()),
             "CBS-filter is niet eenduidig toegepast.")
    feiten, waarschuwingen = [], []
    for code, (naam, eenheid) in INDICATOREN.items():
        desc = omschrijvingen[code]
        controle(desc["Title"].strip() == naam and desc["Unit"] == eenheid, "CBS-definitie gewijzigd voor " + code)
        rij = rijen.get(code, {})
        v = rij.get("Value")
        if rij.get("ValueAttribute") != "None" or v is None:
            waarschuwingen.append("Geen bruikbaar cijfer voor " + naam)
            continue
        controle(type(v) in (float, int) and math.isfinite(v) and v >= 0 and
                 (eenheid != "%" or v <= 100) and (eenheid != "aantal" or int(v) == v),
                 "Ongeldig CBS-cijfer voor " + naam)
        feiten.append({"code": code, "naam": naam, "waarde": int(v) if int(v) == v else v, "eenheid": eenheid,
                       "bron": "cbs", "tabeljaar": 2024, "gebied": a["buurtcode"]})
    waarden = {f["code"]: f["waarde"] for f in feiten}
    for code, sleutel in [("M000297", "woningvoorraad"), ("T001036", "aantal_inwoners")]:
        controle(code in waarden and waarden[code] == kaart[sleutel],
                 "CBS-cijfer ontbreekt of verschilt tussen tabel en kaart voor " + sleutel)
    return feiten, waarschuwingen


def gebouw(a, haal):
    vbo = a["adresseerbaarobject_id"]
    item = enkel(haal("verblijfsobject", BAG + "verblijfsobject/items?identificatie=" + vbo +
                      "&f=json&limit=2")["features"])
    v = item["properties"]
    controle(v["identificatie"] == vbo and v["hoofdadres_identificatie"] == a["nummeraanduiding_id"],
             "Verblijfsobject hoort niet bij hoofdadres.")
    link = enkel(v["pand.href"])
    controle(re.fullmatch(re.escape(BAG + "pand/items/") + r"[0-9a-f-]{36}", link), "Ongeldige pandlink.")
    pand = haal("pand", link + "?f=json")
    p = pand["properties"]
    controle(link == BAG + "pand/items/" + pand["id"] and
             BAG + "verblijfsobject/items/" + item["id"] in p["verblijfsobject.href"] and
             re.fullmatch(r"[0-9]{16}", p["identificatie"]), "Geen sluitende koppeling tussen pand en object.")
    controle(type(v["oppervlakte"]) == int and v["oppervlakte"] > 0 and type(p["bouwjaar"]) == int
             and 0 < p["bouwjaar"] <= datetime.now(timezone.utc).year, "Ongeldige oppervlakte of bouwjaar.")
    return {"verblijfsobject": {"id": vbo, "gebruiksoppervlakte_m2": v["oppervlakte"],
                                "gebruiksdoel": v["gebruiksdoel"], "status": v["status"]},
            "pand": {"id": p["identificatie"], "bouwjaar": p["bouwjaar"], "status": p["status"],
                     "aantal_verblijfsobjecten": p["aantal_verblijfsobjecten"]}}


def hoogte(pand, haal):
    code = "NL.IMBAG.Pand." + pand["id"]
    model = haal("3dbag", D3 + code)
    b = model["feature"]["CityObjects"][code]["attributes"]
    controle(b["identificatie"] == code and b["oorspronkelijkbouwjaar"] == pand["bouwjaar"] and
             model["metadata"]["metadata"]["referenceSystem"].endswith("/7415"),
             "3DBAG en BAG sluiten niet aan of de hoogtereferentie wijkt af.")
    dak, grond = b["b3_h_dak_50p"], b["b3_h_maaiveld"]
    controle(all(type(x) in (float, int) and math.isfinite(x) for x in (dak, grond)) and dak >= grond
             and b["b3_pw_onvoldoende"] is False, "3DBAG heeft onvoldoende betrouwbare hoogtes.")
    return {"dak_p50_m_NAP": round(dak, 3), "maaiveld_m_NAP": round(grond, 3),
            "dak_p50_boven_maaiveld_m": round(dak - grond, 2), "puntenwolk": b["b3_pw_bron"],
            "meetjaar": b["b3_pw_datum"], "val3dity_lod22": b["b3_val3dity_lod22"],
            "gebruik": "Indicatieve dakhoogte. Geen maximale hoogte of inmeting."}


def scan(pc, nr, lees=ophalen):
    rapport = {"status": "geblokkeerd", "modus": "live", "tijd_utc": nu(), "bronnen": {}, "feiten": [],
               "controlepunten": [], "vrijgave": "Menselijke toets vereist"}
    fouten = rapport["controlepunten"]

    def haal(naam, url):
        bron = {"url": url, "tijd_utc": nu(), "status": "fout"}
        rapport["bronnen"][naam] = bron
        data = lees(url)
        bron["status"] = "ontvangen"
        return data

    def voer_uit(label, functie, *args):
        try:
            return functie(*args, haal)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError, OverflowError) as exc:
            reden = str(exc) if isinstance(exc, ValueError) else "Afwijkend bronformaat"
            fouten.append(label + " · " + reden)
            return None

    a = voer_uit("Locatie", adres_opzoeken, pc, nr)
    if a is None:
        return rapport
    rapport["adres"] = a
    kaart = voer_uit("Gebied", controleer_buurt, a)
    if kaart:
        resultaat = voer_uit("CBS", cijfers, a, kaart)
        if resultaat:
            rapport["feiten"], meldingen = resultaat
            fouten.extend(meldingen)
    bouwwerk = voer_uit("BAG", gebouw, a)
    if bouwwerk:
        rapport.update(bouwwerk)
        model = voer_uit("3DBAG", hoogte, bouwwerk["pand"])
        if model:
            rapport["3dbag"] = model
            if model["val3dity_lod22"] not in ([], "[]"):
                fouten.append("3DBAG · controleer val3dity LoD2.2 vóór geometrisch gebruik.")
    rapport["status"] = "controle_nodig" if fouten else "opgehaald"
    return rapport


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("postcode", nargs="?")
    parser.add_argument("nummer", nargs="?")
    parser.add_argument("--voorbeeld", action="store_true", help="Toon de opgeslagen demo, zonder netwerk.")
    args = parser.parse_args()
    if args.voorbeeld and not (args.postcode or args.nummer):
        data = json.loads(Path(__file__).with_name("voorbeeld.json").read_text(encoding="utf-8"))
        data["modus"] = "offline_voorbeeld"
    elif args.postcode and args.nummer and not args.voorbeeld:
        data = scan(args.postcode, args.nummer)
    else:
        parser.error("Kies postcode en nummer, of alleen --voorbeeld.")
    print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))
    return 0 if data["feiten"] and "3dbag" in data and len(data["feiten"]) == len(INDICATOREN) else 2


if __name__ == "__main__":
    raise SystemExit(main())
