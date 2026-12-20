"""Herbouw de offline Rotterdamse demonstratie met een gecontroleerde 3DBAG-download."""
from datetime import date
import json
from pathlib import Path
import re
import sys

PAND = "NL.IMBAG.Pand.0599100000701897"

def model(data, raadpleging):
    feature = data["feature"]
    pand = feature["CityObjects"][PAND]
    a = pand["attributes"]
    if (len(pand["children"]) != 1 or a["b3_val3dity_lod22"] != "[303]"
            or a["b3_pw_bron"] != "ahn5" or a["b3_pw_datum"] != 2023
            or a["oorspronkelijkbouwjaar"] != 1920
            or round(a["b3_h_dak_50p"] - a["b3_h_maaiveld"], 2) != 24.38):
        raise ValueError("Brondata gewijzigd. Beoordeel eerst de bijschriften en de kwaliteitsmelding.")
    part = feature["CityObjects"][pand["children"][0]]
    transform = data["metadata"]["transform"]
    if transform["scale"] != [0.001]*3:
        raise ValueError("Schaalfactor gewijzigd")
    vertices = feature["vertices"]
    if not all(len(v) == 3 and all(type(x) is int for x in v) for v in vertices):
        raise ValueError("Onbekend formaat van de vertices")
    result = {"vertices":vertices,"datum":date.fromisoformat(raadpleging).strftime("%d-%m-%Y")}
    for lod in ("1.2","2.2"):
        geometry = next(g for g in part["geometry"] if g["lod"] == lod)
        if geometry["type"] != "Solid" or len(geometry["boundaries"]) != 1:
            raise ValueError("Onbekende geometrie")
        semantics = geometry["semantics"]
        faces = []
        for rings,index in zip(geometry["boundaries"][0],semantics["values"][0],strict=True):
            kind = semantics["surfaces"][index]["type"]
            if not all(len(r) >= 3 and all(type(i) is int and 0 <= i < len(vertices) for i in r) for r in rings):
                raise ValueError("Ongeldige vlakindices")
            faces.append([{"RoofSurface":1,"WallSurface":0,"GroundSurface":2}[kind],rings])
        result[lod] = faces
    return json.dumps(result,allow_nan=False,separators=(",",":"))

if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Gebruik python ververs_stadhuis.py cityjson-bestand.json JJJJ-MM-DD")
    html = Path(__file__).with_name("stadhuis.html")
    replacement = model(json.loads(Path(sys.argv[1]).read_text("utf-8")),sys.argv[2])
    text, count = re.subn(r'(?<=<script id="model" type="application/json">).*?(?=</script>)',
                          replacement, html.read_text("utf-8"))
    if count != 1:
        raise ValueError("Modelveld ontbreekt")
    html.write_text(text,"utf-8")
