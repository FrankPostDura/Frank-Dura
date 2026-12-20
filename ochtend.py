"""GitHub-ochtendrapport met publieke bronnen. Geen account- of mailgegevens."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
from urllib.parse import quote, urlsplit
import werkdag

def tekst(waarde):
    # Externe titels zijn tekst, nooit GitHub-opmaak of taakopdrachten.
    schoon=' '.join(re.sub(r'[^\w .,/–’äöéëü-]', ' ', str(waarde)).split())
    return schoon if len(schoon)<=190 else schoon[:189].rsplit(' ',1)[0]+'…'

def link(bron, item):
    adres = urlsplit(item["url"])
    host = {"koop":"zoek.officielebekendmakingen.nl","rvo":"www.rvo.nl"}[bron]
    if adres.scheme != 'https' or adres.netloc != host or not adres.path.startswith('/'):
        raise ValueError('Bronadres afgewezen')
    pad = quote(adres.path, safe='/%-_')
    return f"[{tekst(item['titel'])}](https://{host}{pad})"

def rang(item):
    return (item['status'] in {'nieuw in selectie','gewijzigd'},
            bool(re.search(r'transform|functiewijzig|woning|verduurzam|herbestem|renovatie|huur|isolatie', item['titel'],re.I)),
            item['datum'],item['id'])

def aanleiding(titel):
    """Zoeksporen uit de titel, ook waar het type ingreep ontbreekt."""
    if re.search(r'\b(?:kappen|kapvergunning|bomenkap|nieuwbouw\w*)\b',titel,re.I):
        return None
    for reden,patroon in [
        ('Functiewijziging',r'\b(?:herbestem\w*|functiewijzig\w*|transformati\w*|transformeren|herontwikkeling)\b'),
        ('Bestaande bouw',r'\b(?:verbouw\w*|renovat\w*|renoveren|optoppen|splitsen|verduurzam\w*|isolatie)\b'),
        ('Meerdere nummers in titel',r'\b\d{1,4}[a-z]?\s+en\s+\d{1,4}[a-z]?\b|\b\d{4}\s?[a-z]{2}\b.+\b\d{4}\s?[a-z]{2}\b')]:
        if re.search(patroon,titel,re.I):
            return reden
    return None

def fase(titel):
    if re.match(r'^Aangevraagde omgevingsvergunning\b',titel,re.I):
        return 'Aanvraag'
    if re.match(r'^Verleende omgevingsvergunning\b',titel,re.I):
        return 'Verlening'
    return 'Status te toetsen'

def statusregel(bron,item):
    label={'gelijk':'ongewijzigd','nulmeting':'nulmeting','nieuw in selectie':'nieuw in selectie',
           'gewijzigd':'gewijzigd'}.get(item['status'],'onbekend')
    return f"{tekst(item['datum'])} · {link(bron,item)} · {label}"

def uitlichten(rijen):
    keuzes=[]
    gezien=set()
    for item in rijen:
        titel=' '.join(item['titel'].casefold().split())
        reden=aanleiding(titel)
        if reden and titel not in gezien:
            keuzes.append((reden,item))
            gezien.add(titel)
    # Eerst inhoudelijke termen, dan zwakkere signalen op adresniveau.
    return sorted(keuzes,key=lambda paar:paar[0]=='Meerdere nummers in titel')[:3]

def samenstellen(obj,buurt,perceel,monitor,selecties,live):
    _,fouten=werkdag.rapport(obj,buurt,perceel,monitor,live)
    dag=dt.date.fromisoformat(monitor['peildatum_nl'])
    label='Openbare bronopvraag' if live else 'Opgeslagen voorbeeld'
    regels=[f'# Ochtendrapport Heyma · {dag:%d-%m-%Y}',f'**{label} · Rotterdam · concept**',
            '## Nieuws en ontwikkelingen']
    week=[f'# Weekselectie · {dag-dt.timedelta(days=6):%d-%m-%Y} t/m {dag:%d-%m-%Y}',
          'Rotterdamse publicaties in zeven dagen en de huidige landelijke RVO-selectie. Controleer toepasselijkheid per dossier.']
    if fouten:
        regels.insert(2,'**Onvolledig** · Controleer handmatig — '+', '.join(fouten))
    for k,naam in [('koop','Vergunningspublicaties Rotterdam'),('rvo','RVO-pagina’s landelijk')]:
        status=monitor['bronnen'][k]
        week.append('## '+naam)
        if status['status']!='opgehaald':
            regels.append(f'**{naam}** · bron niet bereikbaar. Controleer handmatig.')
            week.append('Geen nieuwe bronmeting beschikbaar.')
            continue
        rijen=sorted(selecties[k],key=rang,reverse=True)
        if live and len(rijen)!=status['selectie']:
            raise ValueError('De selectie en de rapporttelling verschillen.')
        verschil=('nulmeting' if status['eerste_meting'] else f"{status['mutaties']} nieuw of gewijzigd sinds de vorige geslaagde meting")
        regels.append(f"**{naam}** · {status['selectie']} geselecteerd uit {status['gelezen']} · {verschil}.")
        week.append(verschil.capitalize()+'.')
        if k=='koop':
            keuzes=uitlichten(rijen)
            ids={item['id'] for _,item in keuzes}
            overig=[r for r in rijen if r['status'] in {'nieuw in selectie','gewijzigd'} and r['id'] not in ids]
            if overig:
                regels.append('**Overige mutaties · maximaal drie**')
                regels.extend('- '+statusregel(k,item) for item in overig[:3])
            if keuzes:
                regels.append('**Bestaande bouw · te onderzoeken op basis van de titel**')
                for reden,item in keuzes:
                    regels.append(f"- {fase(item['titel'])} · {reden} · {statusregel(k,item)}")
                regels.append('Lees de volledige publicatie. Meerdere nummers alleen bewijzen geen herontwikkeling of beschikbare opdracht.')
            else:
                regels.append('Geen aanwijzingen voor herontwikkeling in de bekeken titels. De ingreep kan alleen in de publicatietekst staan.')
            week.extend('- '+statusregel(k,item) for item in rijen[:12])
        else:
            opties=sorted(rijen,key=lambda r:(r['status'] in {'nieuw in selectie','gewijzigd'},
                         urlsplit(r['url']).path.rstrip('/').split('/')[-1] in {'svoh','svve','dumava'}),reverse=True)
            optie=next((r for r in opties if re.search(r'\b(?:SVOH|SVVE|DUMAVA|huurwoningen|vastgoed)\b',r['titel'],re.I)),None)
            if optie:
                regel='**Te verifiëren optie** · '+statusregel(k,optie)
                regels.append(regel)
                week.append(regel)
            else:
                regels.append('Geen specifieke optie geselecteerd voor huurwoningen, VvE’s of maatschappelijk vastgoed.')
    regels+=['**Business Developer** · Controleer bij de eigenaar of een concrete opdracht openstaat. Laat de subsidiespecialist de regelingstekst en openstelling toetsen.',
             '## Risico’s en onzekerheden']
    if obj.get('controlepunten'):
        regels.append('**Technisch specialist** · Controle nodig bij de openbare adresproef Coolsingel 40. Zie de controlepunten hieronder.')
        regels.extend('- '+tekst(s) for s in obj['controlepunten'])
    elif not fouten:
        regels.append('De automatische adrescontrole gaf geen waarschuwingen. Controle van de maatvoering door een specialist blijft nodig.')
    regels+=['**Planoloog** · Controleer besluit, status en termijnen in de bron. Een aanvraag is geen vergunning.',
             '## Uit onze gesprekken',
             'Geen interne gespreksbron geraadpleegd. De projectleider bevestigt eventuele afspraken.',
             '## Besluiten en portefeuille',
             'Geen interne portefeuille ingelezen. De ontwikkelaar selecteert met de Business Developer de te onderzoeken signalen. Er is niets verzonden of vrijgegeven.']
    if dag.weekday()==0:
        regels.append('Maandag · bespreek ook de aparte weekselectie.')
    return '\n\n'.join(regels)+'\n', '\n\n'.join(week)+'\n' if dag.weekday()==0 else None, fouten

def maak(uit,live):
    uit.mkdir(parents=True,exist_ok=True)
    obj,b,p,m=werkdag.verzamel(live,uit)
    selecties={}
    for bron,r in m['bronnen'].items():
        if r['status']=='opgehaald':
            selecties[bron]=(json.loads((uit/'monitor'/f'{bron}.selectie.json').read_text(encoding='utf-8'))
                             if live else r['signalen'])
    inhoud,week,fouten=samenstellen(obj,b,p,m,selecties,live)
    # Elke uitvoering krijgt een eigen map. Alleen de twee indexen zijn herbruikbaar.
    run=uit/dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run.mkdir()
    (run/'ochtend.md').write_text(inhoud,encoding='utf-8')
    if week:
        (run/'week.md').write_text(week,encoding='utf-8')
    (run/'bewijs.json').write_text(json.dumps(dict(live=live,object=obj,buurt=b,perceel=p,monitor=m,
        selectie=selecties,onvolledig=fouten),indent=2,ensure_ascii=False),encoding='utf-8')
    print(run)
    return 2 if fouten else 0

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--live',action='store_true')
    arg.add_argument('--uit',type=Path,default=Path('uitvoer/ochtend'))
    args=arg.parse_args()
    raise SystemExit(maak(args.uit,args.live))
