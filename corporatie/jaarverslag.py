"""Controleer het openbare jaarverslag zonder het te bewaren."""
import argparse
import hashlib
from http.client import HTTPException
import json
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler

URL = ("https://www.havensteder.nl/media/FF47DB6B-068D-4658-8FC6-FF8938805593/"
       "Havensteder%20Jaarverslag%202025.pdf")
CONTROLESOM = "cd8626e00414c64460ac80d04f8a5e5a1616b7784ce582f9b4ae75e1f33f1c69"


class GeenRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def controleer(pdf):
    if not pdf.startswith(b"%PDF-") or hashlib.sha256(pdf).hexdigest() != CONTROLESOM:
        raise ValueError("Ontbrekend of gewijzigd jaarverslag. Controleer de nieuwe versie en pagina's.")
    return {"url": URL, "sha256": CONTROLESOM, "feiten": [
        {"pagina": 4, "naam": "Opgeknapte portiekwoningen Florabuurt, Capelle aan den IJssel", "aantal": 432},
        {"pagina": 8, "naam": "Geïsoleerde woningen uit de voorraad met label E, F of G", "aantal": 350},
        {"pagina": 8, "naam": "Sociale huurwoningen Hof van Maasdam, Rotterdam, bouw gestart", "aantal": 112},
        {"pagina": 8, "naam": "Opgeleverde woningen Tamboerlocatie, Rotterdam", "aantal": 55},
    ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voorbeeld", action="store_true", help="Toon de vastgelegde feiten zonder hercontrole.")
    args = parser.parse_args()
    if args.voorbeeld:
        print(Path(__file__).with_name("voorbeeld.json").read_text(encoding="utf-8").strip())
        return
    try:
        with build_opener(GeenRedirect).open(URL, timeout=30) as antwoord:
            data = controleer(antwoord.read(8_000_001))
    except ValueError as exc:
        raise SystemExit(str(exc))
    except (OSError, HTTPException):
        raise SystemExit("Bron onbereikbaar. Controleer de officiële publicatie en uitgaand HTTPS.")
    print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
