"""Combineer openbare bronnen en een afzonderlijke rekenproef. Geen schrijfacties in bronsystemen."""
from pathlib import Path
import argparse, datetime as dt, json, sys
from zoneinfo import ZoneInfo
from bronnen.buurtscan import scan
from extra.indicator import lees
from perceel.kaart import koppel
from monitor.signalen import uitvoeren, publicaties, regelingen, bewaar
from toets.controle import toets

ROOT=Path(__file__).resolve().parent
def read(p):
    return json.loads((ROOT/p).read_text(encoding="utf-8"))

def verzamel(live,uit):
    if not live:
        return read('bronnen/voorbeeld.json'),read('extra/buurt.json'),read('perceel/voorbeeld.json'),read('monitor/voorbeeld.json')
    dag=dt.datetime.now(ZoneInfo("Europe/Amsterdam")).date()
    monitor,_=uitvoeren(uit/'monitor',{'koop':publicaties,'rvo':regelingen},dag,3)
    obj=scan('3011AD','40')
    try:
        buurt=lees(obj['adres']['buurtcode'])
    except Exception as e:
        buurt={'fout':type(e).__name__}
    try:
        perceel=koppel(obj)
    except Exception as e:
        perceel={'fout':type(e).__name__}
    return obj,buurt,perceel,monitor

def rapport(obj,buurt,perceel,monitor,live):
    dag=monitor['peildatum_nl']
    regels=['# Ochtendrapport · Rotterdam · '+dag,
        '**'+('Nieuwe bronopvraag' if live else 'Opgeslagen voorbeeld van 20 december 2026')+' · concept voor Business Developer en Ontwikkelaar · geen vrijgave**',
        '## Nieuws en ontwikkelingen']
    ontbreekt=[]
    for code,naam,duiding in [('koop','Kansenagent','publicaties over omgevingsvergunningen in Rotterdam in zeven dagen. Controleer type en locatie.'),('rvo','Subsidie-agent','mogelijke regelingspagina’s landelijk. Verifieer doelgroep en openstelling.')]:
        r=monitor['bronnen'][code]
        if r['status']!='opgehaald':
            ontbreekt.append(code)
            regels.append(f'- {naam} · {code.upper()} onbereikbaar. Controleer de bron handmatig.')
            continue
        stand='nulmeting' if r['eerste_meting'] else str(r['mutaties'])+' nieuw of gewijzigd t.o.v. vorige meting'
        regels.append(f"- {naam} · {code.upper()} · {r['selectie']} {duiding} {stand}.")
        for s in r['signalen'][:1]:
            regels.append('  - Voorbeeld-ID '+s['id']+' · '+s['url'])
    regels.append('## Risico’s en onzekerheden')
    feiten={f['code']:f['waarde'] for f in obj.get('feiten',[])}
    if 'T001036' in feiten and 'M000297' in feiten and obj['adres']['buurtcode']=='BU05990110':
        regels.append(f"- Gebiedsagent · CBS 85984NED, 2024 · Stadsdriehoek telt {feiten['T001036']} inwoners en {feiten['M000297']} woningen. Toets actualiteit.")
    else:
        ontbreekt.append('gebied')
    if 'resultaat' in buurt and buurt['resultaat']['id']==obj.get('adres',{}).get('buurtcode'):
        regels.append(f"- Gebiedsagent · Leefbaarometer 2024 · buurtklasse {buurt['resultaat']['kscore']}. Geen individueel oordeel.")
    else:
        ontbreekt.append('Leefbaarometer')
    if 'grootte_m2' in perceel and perceel['nummeraanduiding_id']==obj.get('adres',{}).get('nummeraanduiding_id'):
        regels.append(f"- Gebouwagent · Kadaster via PDOK · adrespunt Coolsingel 40 op {perceel['akr']} {perceel['sectie']} {perceel['perceelnummer']}. Eigendom en omvang dossier onbekend.")
    else:
        ontbreekt.append('perceel')
    if not ('3dbag' in obj and 'verblijfsobject' in obj and len(feiten)==12):
        ontbreekt.append('pand of buurtgegevens')
    for s in obj['controlepunten']:
        regels.append('- Gebouwagent · '+s)
    if ontbreekt:
        regels.append('- **Onvolledig** · '+', '.join(ontbreekt)+'. Geen conclusies over deze bronnen.')
    regels+=['## Uit onze gesprekken','- Dossieragent · Geen gespreksbron geraadpleegd. Laat de projectleider eventuele afspraken bevestigen.',
             '## Besluiten en portefeuille','- Procesagent · Alleen een openbare adresproef. Geen portefeuille of MT-besluit ingelezen. Laat de ontwikkelaar de scope kiezen.',
             '- Business Developer · Toets wekelijks de signalen op strategische fit en beschikbaarheid. Geen externe actie.']
    return '\n\n'.join(regels)+'\n',ontbreekt

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',help='Ververs alleen openbare bronnen voor het vaste Rotterdamse voorbeeld')
    parser.add_argument('--uit',type=Path,default=Path('uitvoer'))
    args=parser.parse_args()
    args.uit.mkdir(exist_ok=True,parents=True)
    obj,b,p,m=verzamel(args.live,args.uit)
    tekst,fouten=rapport(obj,b,p,m,args.live)
    run=args.uit/dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run.mkdir()
    (run/'ochtend.md').write_text(tekst,encoding='utf-8')
    bewaar(run/'bewijs.json',dict(live=args.live,object=obj,buurt=b,perceel=p,monitor=m,onvolledig=fouten))
    print(tekst)
    for rev in ('fout','herstel'):
        r=toets(read('toets/'+rev+'.json'))
        bewaar(run/(rev+'.json'),r)
        print('Afzonderlijk fictief kantoor',r['bron'],r['status'],'· vrijgave',r['vrijgave'])
    print('Bewijsmap:',run)
    return 2 if fouten else 0
if __name__=='__main__':
    sys.exit(main())
