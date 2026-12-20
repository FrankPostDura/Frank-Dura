"""Genereer de vaste offline demonstratie met herleidbare meetwaarden."""
from pathlib import Path
import json
from html import escape as h
from toets.controle import toets
root=Path(__file__).parent
def read(n):
    return (root/n).read_text(encoding="utf-8")
def data(n):
    return json.loads(read(n))
def fmt(n):
    return f"{n:,}".replace(',','.')
fout=toets(data('toets/fout.json'))
goed=toets(data('toets/herstel.json'))
scan=data('bronnen/voorbeeld.json')
monitor=data('monitor/voorbeeld.json')['bronnen']
buurt=data('extra/buurt.json')
perceel=data('perceel/voorbeeld.json')
rollen=[r.split('|') for r in read('kader/rollen.txt').splitlines()]
v=goed['varianten'][4]
s=fout['varianten'][4]['controles'][5]
assert s['code']=='S06' and not s['klopt'] and goed['afwijkingen']==0
def link(url,tekst):
    assert url.startswith('https://')
    return '<a target="_blank" rel="noopener noreferrer" href="'+h(url)+'">'+h(tekst)+' ↗</a>'
def frame(content):
    return '<iframe title="Rotterdams stadhuis in 3D" sandbox="allow-scripts" srcdoc="'+h(content)+'"></iframe>'
def cel(x):
    return '<td>'+str(x)+'</td>'
def tabel(kop,rijen):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+k+'</th>' for k in kop)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(map(cel,row))+'</tr>' for row in rijen)+'</tbody></table></div>'
def kop(soort,titel,sub):
    return f'<small>{soort}</small><h1>{titel}</h1><p class="intro">{sub}</p>'
def vak(tag,titel,inhoud):
    return '<article><small>'+tag+'</small><h2>'+titel+'</h2>'+inhoud+'</article>'
out="""<!doctype html><html lang="nl"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Heyma • Agententeam in de praktijk</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#113730;background:#f1f5f0;font:17px/1.49 system-ui,sans-serif}
header{background:#092f29;color:white}header>div,main{max-width:1250px;margin:auto;padding:21px 4%}
header>div{display:flex;align-items:center;justify-content:space-between;font-size:14px;letter-spacing:1px}header b{font-size:19px;color:#e0fa60}nav{background:#092f29;display:flex;justify-content:center;flex-wrap:wrap;padding:6px 6px 12px;gap:4px}button{background:none;color:#ebfffa;border:0;border-radius:6px;font:inherit;font-weight:600;cursor:pointer;padding:9px 16px}button[aria-selected=true]{background:#e2fa66;color:#102c27}button:hover{box-shadow:0 0 0 1px #89b790 inset}
section{padding:10px 0}h1{font-size:clamp(30px,4vw,48px);letter-spacing:-.04em;margin:4px 0 8px;line-height:1.07}small{font-size:13px;font-weight:750;color:#006953;letter-spacing:1.2px;text-transform:uppercase}h2{font-size:25px;line-height:1.2;letter-spacing:-.025em;margin:8px 0 14px}p{margin:8px 0}.intro{font-size:18px;color:#47665d;margin-bottom:22px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:15px}article,details,.scroll{background:white;border:1px solid #d5e0dc;border-radius:12px;padding:22px 26px;min-width:0}article:nth-child(2) small,.warn{color:#943b15}a{color:#00634e;font-weight:600}aside{background:#0b453b;color:white;padding:16px 22px;margin:17px 0;border-radius:10px}aside b{color:#def365}details{padding:13px 20px;margin:8px 0}summary{cursor:pointer;font-weight:650}summary span{color:#0a715c;margin-right:15px}iframe{width:100%;height:84vh;border:none;border-radius:14px}table{border-collapse:collapse;width:100%;font-size:16px;font-variant-numeric:tabular-nums}th,td{padding:9px 12px;text-align:left;border-bottom:1px solid #dfebe5}th{background:#dcece4}tr:hover{background:#f6faf1}.scroll{overflow:auto;padding:0;margin:16px 0}#casus button{background:#11584c;margin:2px}#casus button[aria-selected=true]{background:#e2fa66}footer{margin-top:24px;padding-top:14px;border-top:1px solid #b9d1c7;color:#48675d;font-size:14px}
@media(max-width:740px){body{font-size:16px}.grid{grid-template-columns:1fr}nav{justify-content:flex-start}button{padding:7px 10px;font-size:14px}header>div{font-size:11px}article{padding:16px}td{min-width:100px}}
@media print{header,nav,button,footer{display:none}body{font-size:12pt}article{break-inside:avoid}main{padding:0}}
</style>
<header><div><b>HEYMA &nbsp; / &nbsp; VGO</b><span>DEMONSTRATIE &nbsp; • &nbsp; OPEN DATA</span></div></header><nav>"""
tabs=['Ochtendrapport','Gebied & gebouw','3D-maquette','Rekenproef','22 controles','17 rollen']
out+=''.join(f'<button onclick="toon({i})" aria-selected="{str(i==0).lower()}">{n}</button>' for i,n in enumerate(tabs))
out+='</nav><main><section>'+kop('07.00 uur &nbsp; / &nbsp; voorbeeld · 20 december 2026','Waar is vandaag een mens nodig?','Opgeslagen bronmeting voor Rotterdam. Het rapport is op verzoek gemaakt. Er draait geen automatische dienst.')
out+='<div class="grid">'+vak('01 &nbsp; Nieuws en ontwikkelingen',f"{monitor['koop']['selectie']} publicaties in zeven dagen",f"""<p>De Kansenagent selecteert berichten over omgevingsvergunningen. Een aanvraag is nog geen verlening.</p><p>{link(monitor['koop']['signalen'][0]['url'],'KOOP · voorbeeld Europaweg')} &nbsp; · &nbsp; 18 december</p>""")
out+=vak('02 &nbsp; Risico’s en onzekerheden','De geometrie vraagt controle','<p>3DBAG meldt code 303 bij het stadhuis. Laat de technisch specialist de maatvoering controleren vóór een ontwerp of kostenraming.</p><p><b>Gebouwagent</b> · Coolsingel 40 · model LoD 2.2</p>')
out+=vak('03 &nbsp; Uit onze gesprekken','Gespreksbron ontbreekt','<p>De proef gebruikt geen mailboxinhoud, opnamen of CRM-notities. Vraag de projectleider om een geaccordeerd verslag.</p><p><b>Dossieragent</b> · afspraken onbekend</p>')
out+=vak('04 &nbsp; Besluiten en portefeuille','Wie beoordeelt de kansen?',f"""<p>De Subsidie-agent vindt {monitor['rvo']['selectie']} mogelijke treffers op {fmt(monitor['rvo']['gelezen'])} landelijke RVO-pagina’s. Laat doelgroep en openstelling toetsen.</p><p><b>Business Developer</b> · geen portefeuille ingelezen</p>""")+'</div><aside><b>Bespreekpunt</b> &nbsp; Welk dossier is geschikt voor de proef en wie is verantwoordelijk voor de broncontrole?</aside></section>'
out+='<section hidden>'+kop('Openbare adresproef &nbsp; / &nbsp; Coolsingel 40','Van adrespunt naar buurt en gebouw','Stadhuis Rotterdam · demonstratie van broncontrole. Er is geen ontwikkelopdracht voor dit object.')
out+='<div class="grid">'+vak('BAG · verblijfsobject',fmt(scan['verblijfsobject']['gebruiksoppervlakte_m2'])+' m² gebruiksoppervlakte',f"""<p>Pand {scan['pand']['id']} · bouwjaar {scan['pand']['bouwjaar']}. Controleer de meetstaat voor BVO en VVO.</p><p>{link(scan['bronnen']['verblijfsobject']['url'],'BAG')} &nbsp; {link(scan['bronnen']['3dbag']['url'],'3DBAG')}</p>""")
out+=vak('Kadaster · openbare kaart',fmt(perceel['grootte_m2'])+' m² perceeloppervlakte',f"""<p>Het adrespunt valt in Rotterdam AD 6. Dit geeft geen uitsluitsel over eigendom of andere betrokken percelen.</p>{link(perceel['url'],'PDOK perceelkaart')}""")+'</div>'
out+='<h2 style="margin-top:25px">Stadsdriehoek · BU05990110 · 2024</h2><p>'+link(scan['bronnen']['cbs']['url'],'CBS 85984NED')+' &nbsp; '+link(buurt['url'],'Leefbaarometer')+' · klasse '+str(buurt['resultaat']['kscore'])+'</p>'
out+=tabel(['Buurtindicator','Waarde','Eenheid','CBS-code'],[(x['naam'],fmt(x['waarde']),x['eenheid'],x['code']) for x in scan['feiten']])
out+='<aside><b>Vraag aan de corporatie</b> &nbsp; Hoe sluit de beschikbare woningmix aan op het aantal eenpersoonshuishoudens en hun betaalruimte?</aside><p>Bronnen per 20 december 2026. BAG en Kadaster via PDOK, CBS Wijk- en Buurtkaart en kerncijfers 2024, Leefbaarometer. Bewerking van ligging en selectie. Kaartgegevens onder CC BY 4.0 waar van toepassing.</p></section>'
out+='<section hidden>'+frame(read('bronnen/stadhuis.html'))+'</section>'
out+='<section id="casus" hidden>'+kop('Afzonderlijk fictief kantoor &nbsp; / &nbsp; 8 opties + nulvariant','Een fout van 60 m² verandert de raming','Deze bedragen horen bij een oefendossier. Het stadhuis en de buurtcijfers spelen hierin geen rol.')
for i,t in enumerate(['1 · Fout vinden','2 · Herstel doorrekenen','3 · Markt onder druk']):
    out+=f'<button aria-selected="{str(i==0).lower()}" onclick="stap({i})">{t}</button>'
for i,r in enumerate([fout,goed,goed]):
    msg=[f"""<b>S06 blokkeert V04</b> &nbsp; 54 woningen × 60 m² vragen {fmt(s['norm'])} m². Ingetekend is {fmt(s['waarde'])} m². Laat de ontwerper de meetstaat controleren.""",f"""<b>V04 na herstel</b> &nbsp; De investering stijgt € {fmt(v['investering_eur']-fout['varianten'][4]['investering_eur'])}. Alle rekenregels sluiten aan. Elf reviewvragen en een schriftelijk oordeel staan open.""",'<b>De rangorde draait om</b> &nbsp; Bij 5% lagere eindwaarde en 10% hogere directe bouwkosten heeft V02 het hoogste residu. De opdrachtgever weegt afzet en risico.'][i]
    out+='<div class="stap" '+('hidden' if i else '')+'><aside>'+msg+'</aside>'
    col='stress_residu_eur' if i==2 else 'residu_eur'
    rows=sorted(r['varianten'],key=lambda x:-x[col]) if i else r['varianten']
    out+=tabel(['Variant','Investering basis','Residu basis','Residu bij stress','Scripttoets'],[(('<b>'+x['id']+'</b>') if x['id']=='V04' or (i and x==rows[0]) else x['id'],'€ '+fmt(x['investering_eur']),'€ '+fmt(x['residu_eur']),'€ '+fmt(x['stress_residu_eur']),'Aansluiting' if all(c['klopt'] for c in x['controles']) else '<b class="warn">Afwijking</b>') for x in rows])
    out+='</div>'
out+='<p>Statische rekenproef. Residu is de eindwaarde na aftrek van marge en kosten vóór verwerving. De investering is inclusief aankoop. Geen WWS-berekening of goedgekeurde BEO.</p></section>'
out+='<section hidden>'+kop('Voorstel &nbsp; / &nbsp; na herstel','Welke vragen blijven open?','Tien regels zijn op negen varianten uitgevoerd. Elf reviewvragen en één menselijk oordeel vragen om bewijs. De film geeft de aantallen. De toetsinhoud is een voorstel.')
out+=tabel(['Code','Relatie','Vraag','Verantwoordelijke','Status'],[(q['code'],q['relatie'],q['vraag'],q['eigenaar'],q['status']) for q in goed['register']])
out+='<p>'+' · '.join(k+' '+x for k,x in goed['aspecten'].items())+'</p></section>'
out+='<section hidden>'+kop('Kantoren &nbsp; / &nbsp; Goede Buurt','Wie doet wat?','Open een rol voor de taak en de menselijke beoordelaar. De rollen zijn aanroepbaar op verzoek. Ze draaien hier niet zelfstandig.')
for i,(naam,fase,mens,taak,prod) in enumerate(rollen,1):
    out+=f'<details><summary><span>{i:02} · {fase}</span> {naam}</summary><p>{taak}</p><p><b>Resultaat</b> &nbsp; {prod}</p><p><b>Menselijke toets</b> &nbsp; {mens}</p></details>'
out+='''</section><footer>OPENBARE PROEF &nbsp; / &nbsp; Heyma · Vastgoedontwikkeling bestaande bouw &nbsp; / &nbsp; Openbare en fictieve gegevens · geen besluit of verzending</footer></main>
<script>
function kies(n,knoppen,vlakken){
 document.querySelectorAll(knoppen).forEach((el,i)=>el.setAttribute('aria-selected',i===n));
 document.querySelectorAll(vlakken).forEach((el,i)=>el.hidden=i!==n);
 window.dispatchEvent(new Event('resize'))
}
function toon(n){kies(n,'nav button','main>section');if(n===2){let f=document.querySelector('iframe');if(!f.srcdoc) f.srcdoc=f.dataset.doc}}
function stap(n){kies(n,'#casus button','.stap')}
</script></html>'''
(root/'Heyma-demo.html').write_text(out.replace('sandbox="allow-scripts" srcdoc=', 'sandbox="allow-scripts" data-doc='),encoding='utf-8')
