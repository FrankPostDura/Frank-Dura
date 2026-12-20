"""Publicaties en regelingspagina's ophalen zonder dossiergegevens of API-sleutel."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

KOOP = 'https://repository.overheid.nl/sru'
RVO = 'https://www.rvo.nl/api/v1/opendata/subsidies'
SLUGS = {'svoh', 'svve', 'dumava', 'sah', 'isde', 'sprila', 'meervoorhergebruik', 'eia', 'mia-vamil'}
TERMEN = re.compile(r'vastgoed|huurwoning|woningbouw|woningcorporatie|wonen|renovatie|huurders|transformatie van gebouwen|gebouwde omgeving|warmtenet|verduurzaming.*gebouw|isolatie.*woning|vve\b', re.I)
DC = '{http://purl.org/dc/terms/}'
DAGEN = 7
MAX_BYTES = 5_000_000


class GeenDoorsturen(HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError('Doorverwijzing geweigerd. Controleer het bronadres.')


def haal(url):
    if not url.startswith((KOOP + '?', RVO + '?')):
        raise ValueError('Onbekend bronadres')
    req = Request(url, headers={'User-Agent': 'OpenbareSignalen/1.0'})
    with build_opener(GeenDoorsturen).open(req, timeout=15) as response:
        body = response.read(MAX_BYTES + 1)
        if response.status != 200 or not body or len(body) > MAX_BYTES:
            raise ValueError('Onverwacht antwoord of omvang')
        return body


def publicaties(vandaag, fetch=haal):
    start = vandaag - timedelta(days=DAGEN - 1)
    query = ('(c.product-area==officielepublicaties AND dt.creator=="Rotterdam" '
             f'AND dt.type=="omgevingsvergunning" AND dt.date>="{start}" '
             f'AND dt.date<="{vandaag}") sortBy dt.date/sort.descending')
    urls, rijen, totaal, ids = [], [], None, set()
    for _ in range(10):
        url = KOOP + '?' + urlencode(dict(operation='searchRetrieve', version='2.0',
                                         maximumRecords=100, startRecord=len(rijen)+1, query=query))
        urls.append(url)
        body = fetch(url)
        if b'<!' in body:
            raise ValueError('Onverwachte XML-declaratie')
        root = ET.fromstring(body)
        if root.find('.//{*}diagnostic') is not None:
            raise ValueError('KOOP meldde een fout in de zoekopdracht')
        verwacht = int(root.findtext('{*}numberOfRecords', default='-1'))
        if verwacht < 0 or (totaal is not None and verwacht != totaal):
            raise ValueError('KOOP-telling ontbreekt of wijzigt tijdens het ophalen')
        totaal = verwacht
        records = root.findall('./{*}records/{*}record')
        for rec in records:
            def veld(k):
                return rec.findtext('.//' + DC + k, default='').strip()
            code, titel, datum = veld('identifier'), veld('title'), veld('date')
            if not (re.fullmatch(r'gmb-\d{4}-\d+', code) and code not in ids and titel
                    and veld('creator') == 'Rotterdam' and start <= date.fromisoformat(datum) <= vandaag
                    and veld('type').lower() == 'omgevingsvergunning'):
                raise ValueError('Dubbele of onverwachte KOOP-publicatie')
            ids.add(code)
            rijen.append(dict(id=code, titel=titel, datum=datum,
                              gewijzigd=veld('modified'), url=f'https://zoek.officielebekendmakingen.nl/{code}.html'))
        if len(rijen) == totaal:
            return urls, totaal, rijen
        if not records:
            break
    raise ValueError('KOOP-antwoord onvolledig of paginalimiet bereikt')


def regelingen(vandaag, fetch=haal):
    urls, rijen, ids = [], [], set()
    for pagina in range(40):
        url = f'{RVO}?page={pagina}'
        urls.append(url)
        data = json.loads(fetch(url))
        if not isinstance(data, list) or len(data) > 50:
            raise ValueError('RVO-paginavorm gewijzigd')
        for record in data:
            uid, titel, pad = record['id'], record['title'], record['url']
            if not uid or uid in ids or not titel:
                raise ValueError('Dubbele of onvolledige RVO-pagina')
            ids.add(uid)
            if not isinstance(pad, str) or not pad.startswith('/') or pad.startswith('//') or '\\' in pad:
                raise ValueError('Onverwacht RVO-adres')
            parts = urlsplit(pad).path.split('/')
            if not (TERMEN.search(titel) or (len(parts) == 3 and parts[1] == 'subsidies-financiering' and parts[2] in SLUGS)):
                continue
            stamp = datetime.fromisoformat(record['changed'].replace('Z', '+00:00'))
            if not stamp.tzinfo:
                raise ValueError('RVO-tijdzone ontbreekt')
            rijen.append(dict(id=uid, titel=titel, datum=stamp.astimezone(ZoneInfo('Europe/Amsterdam')).date().isoformat(),
                              gewijzigd=record['changed'], url='https://www.rvo.nl' + pad))
        if len(data) < 50:
            if not ids or not rijen:
                raise ValueError('RVO-register of selectie onverwacht leeg')
            return urls, len(ids), rijen
    raise ValueError('RVO-paginalimiet bereikt')


def bewaar(pad, data):
    with tempfile.NamedTemporaryFile('w', encoding='utf-8', dir=pad.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')
    Path(f.name).replace(pad)


def vergelijk(rijen, pad):
    oud = json.loads(pad.read_text(encoding='utf-8')) if pad.exists() else None
    if oud is not None and not isinstance(oud, dict):
        raise ValueError('Ongeldig vergelijkingsbestand')
    nieuw = {}
    for rij in rijen:
        uid = rij['id']
        nieuw[uid] = hashlib.sha256(json.dumps(rij, sort_keys=True).encode()).hexdigest()
        rij['status'] = ('nulmeting' if oud is None else 'nieuw in selectie' if uid not in oud
                         else 'gewijzigd' if oud[uid] != nieuw[uid] else 'gelijk')
    return nieuw


def uitvoeren(mapnaam, bronnen, vandaag, limiet=5):
    mapnaam.mkdir(parents=True, exist_ok=True)
    alles = {'peildatum_nl': str(vandaag), 'bronnen': {}}
    fout = False
    for naam, functie in bronnen.items():
        pad = mapnaam / f'{naam}.index.json'
        try:
            urls, totaal, rijen = functie(vandaag)
            nieuw = vergelijk(rijen, pad)
            rijen.sort(key=lambda r: (r['status'] != 'gelijk', r['datum'], r['gewijzigd'], r['id']), reverse=True)
            mutaties = sum(r['status'] in {'nieuw in selectie', 'gewijzigd'} for r in rijen)
            resultaat = dict(status='opgehaald', eerste_meting=not pad.exists(), gelezen=totaal,
                             selectie=len(rijen), mutaties=mutaties, getoond=min(len(rijen),limiet),
                             signalen=rijen[:limiet], bron_urls=urls)
            bewaar(mapnaam / f'{naam}.selectie.json', rijen)
            bewaar(pad, nieuw)
        except Exception as exc:
            fout = True
            resultaat = dict(status='onbekend', fout=type(exc).__name__,
                             toelichting=str(exc)[:160] if type(exc) is ValueError else 'Controleer netwerk of bronformaat.',
                             signalen=[])
        resultaat['tijd_utc'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
        alles['bronnen'][naam] = resultaat
    bewaar(mapnaam / 'signalen.json', alles)
    return alles, fout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--uit', type=Path, default=Path('uitvoer'))
    parser.add_argument('--bron', choices=['koop','rvo','beide'], default='beide')
    parser.add_argument('--toon', type=int, default=5, choices=range(1,21), metavar='1-20')
    args = parser.parse_args()
    bronnen = {k:v for k,v in [('koop',publicaties),('rvo',regelingen)] if args.bron in ('beide',k)}
    rapport, fout = uitvoeren(args.uit, bronnen, datetime.now(ZoneInfo('Europe/Amsterdam')).date(), args.toon)
    for naam, bron in rapport['bronnen'].items():
        if bron['status'] == 'onbekend':
            print(naam, bron['fout'], bron['toelichting'], file=sys.stderr)
        else:
            print(naam, bron['gelezen'], 'gelezen,', bron['selectie'], 'in selectie,',
                  'nulmeting' if bron['eerste_meting'] else str(bron['mutaties']) + ' nieuw of gewijzigd')
            for rij in bron['signalen']:
                print(rij['datum'], rij['titel'], rij['url'])
    return 2 if fout else 0


if __name__ == '__main__':
    sys.exit(main())
