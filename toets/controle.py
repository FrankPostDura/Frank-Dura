"""Lokale rekenproef voor fictieve dossiers. Geen vrijgave of externe acties."""
import argparse
import datetime as dt
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys

ASPECT = dict(zip("ABCDEFGHIJ", (
    "Opdracht en positie", "Gebouw en techniek", "Planologie en vergunning",
    "Locatie en omgeving", "Markt en programma", "Ontwerp en varianten",
    "Geld en financiering", "Duurzaamheid en sociaal", "Contract en recht",
    "Proces en stakeholders",
)))

SCRIPTS = [
    ("AG", "Blijft de berekende investering inclusief koop binnen het mandaat?", "Ontwikkelaar"),
    ("BF", "Past het ingetekende GBO binnen de beschikbare gebouwruimte?", "Ontwerper"),
    ("BH", "Past het gevraagde PV-oppervlak op het bruikbare dak?", "Installatieadviseur"),
    ("CG", "Dekt de begroting de minimale procedurepost bij functiewijziging?", "Planeconoom"),
    ("CJ", "Valt de bouwstart buiten de gereserveerde proceduretijd?", "Procesmanager"),
    ("EF", "Sluit het programma aan op het ingetekende GBO?", "Ontwerper"),
    ("EG", "Sluit de opgegeven eindwaarde aan op de segmentprijzen en het programma?", "Marktspecialist"),
    ("FG", "Sluit de opgegeven investering aan op ontwerp, kosten en koop?", "Planeconoom"),
    ("FH", "Voldoet het aandeel sociale huur aan de projectambitie bij woningbouw?", "Ontwikkelaar"),
    ("GI", "Komt de in de berekening gebruikte koopprijs overeen met de conceptovereenkomst?", "Jurist"),
]
VRAGEN = [
    ("AE", "Welke klantvraag dekt elke variant en welke variant valt buiten het mandaat?", "Business Developer"),
    ("BC", "Welke ingrepen aan constructie of gevel vragen aanvullend onderzoek voor vergunningverlening?", "Technisch specialist"),
    ("BG", "Welke onzekerheid over asbest, fundering of installaties ontbreekt in de kostenraming?", "Kostendeskundige"),
    ("CE", "Welke regel beperkt de beoogde functie, woningmix of gebruiksintensiteit?", "Planoloog"),
    ("CI", "Welke ontbindende voorwaarde ontbreekt als de vergunning uitblijft?", "Jurist"),
    ("CJ", "Wie bewaakt inspraak, bezwaar en beroep en wat is de uiterste actiedatum?", "Procesmanager"),
    ("DE", "Welke vergelijkbare transacties in het verzorgingsgebied ondersteunen de afzet en prijs?", "Marktspecialist"),
    ("DH", "Welke bewonersgroepen profiteren of ondervinden hinder en welke buurtgegevens staven dit?", "Adviseur sociale duurzaamheid"),
    ("EI", "Welke afzet- of huurafspraken zijn afdwingbaar en waar berust de prognose op intenties?", "Jurist"),
    ("GH", "Welke investering voor energie of betaalbaarheid ontbreekt bij het wegvallen van subsidie?", "Planeconoom"),
    ("GI", "Hoe zijn indexatie, fiscaliteit en meerwerk verdeeld en waar is dit financieel verwerkt?", "Jurist en fiscalist"),
]
MENS = ("CD", "Zijn ruimtelijke gevolgen en belangen van omwonenden aanvaardbaar, en onder welke voorwaarden? Leg uw afweging schriftelijk vast.", "Onafhankelijke tegenlezer")

BASIS = ("mandaat_eur bvo_m2 overig_m2 dak_bruikbaar_m2 procedure_min_eur procedure_dagen "
         "sociaal_min_pct koop_contract_eur prijs_kantoor_m2 prijs_sociaal_m2 prijs_vrij_m2 "
         "pv_eur_m2 marge_pct opslag_pct")
VELDEN = ("woningen sociaal woning_m2 kantoor_m2 gbo_m2 pv_m2 bouw_eur_m2 procedure_eur "
          "koop_eur eindwaarde_eur investering_eur")


def eisen(ok, fout):
    if not ok:
        raise ValueError(fout)


def structuur(obj, velden, extra, naam):
    eisen(type(obj) is dict, f"{naam} moet een object zijn")
    velden = set(velden.split())
    verschil = set(obj) ^ (velden | set(extra))
    eisen(not verschil, f"{naam} ontbrekende of onbekende velden {sorted(verschil)}")
    for sleutel in velden:
        x = obj[sleutel]
        eisen(type(x) is int and 0 <= x <= 10**10, f"{naam}.{sleutel} moet een niet-negatief geheel getal zijn")


def valideer(data):
    structuur(data, "", ("bron", "basis", "varianten"), "dossier")
    bron = data["bron"]
    eisen(type(bron) is str and re.fullmatch(r"DEMO-[A-Z0-9-]{1,48}", bron), "Fictieve broncode DEMO-… vereist")
    b = data["basis"]
    structuur(b, BASIS, (), "basis")
    eisen(all(0 <= b[k] <= 100 for k in b if k.endswith("_pct")), "Ongeldig percentage")
    eisen(b["overig_m2"] < b["bvo_m2"] and b["procedure_dagen"] <= 3650, "Ongeldige ruimte of termijn")
    eisen(all(b[k] > 0 for k in b if not k.endswith("_pct")), "Positieve referentiewaarden vereist")
    vs = data["varianten"]
    eisen(type(vs) is list and 9 <= len(vs) <= 15, "Nulvariant plus 8 tot 14 alternatieven vereist")
    uniek = set()
    for nr, v in enumerate(vs):
        code = f"V{nr:02d}"
        structuur(v, VELDEN, ("id", "aanvraag", "bouwstart"), code)
        eisen(v["id"] == code, f"Verwacht {code}, gebruik unieke opeenvolgende codes")
        eisen(v["sociaal"] <= v["woningen"] and v["gbo_m2"] > 0, f"{code} onmogelijke aantallen")
        if nr:
            eisen(v["woningen"] and v["woning_m2"] and not v["kantoor_m2"], f"{code} moet een woonvariant zijn")
        else:
            eisen(v["kantoor_m2"] and not (v["woningen"] or v["woning_m2"]), "V00 moet een kantoor zijn")
        sleutel = tuple(v[k] for k in ("woningen", "sociaal", "woning_m2", "kantoor_m2", "pv_m2", "bouw_eur_m2"))
        eisen(sleutel not in uniek, f"{code} is geen onderscheidende variant")
        uniek.add(sleutel)
        for k in ("aanvraag", "bouwstart"):
            eisen(type(v[k]) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v[k]), f"{code} ongeldige datum")
            dt.date.fromisoformat(v[k])
        eisen(v["bouw_eur_m2"] > 0, f"{code} bouwkosten ontbreken")


def pct(n, p):
    """Positieve geldbedragen, afronding per post op hele euro's, half omhoog."""
    return (n * p + 50) // 100


def reken(b, v):
    n, s, m = v["woningen"], v["sociaal"], v["woning_m2"]
    programma = v["kantoor_m2"] + n*m
    waarde = (v["kantoor_m2"] * b["prijs_kantoor_m2"] + m * (
        s * b["prijs_sociaal_m2"] + (n-s) * b["prijs_vrij_m2"]))
    bouw = v["gbo_m2"] * v["bouw_eur_m2"] + v["pv_m2"] * b["pv_eur_m2"]

    def kosten(hard):
        return hard + pct(hard, b["opslag_pct"]) + v["procedure_eur"]

    def residu(eind, hard):
        return eind - pct(eind, b["marge_pct"]) - kosten(hard)

    investering = kosten(bouw) + v["koop_eur"]
    dagen = (dt.date.fromisoformat(v["bouwstart"]) - dt.date.fromisoformat(v["aanvraag"])).days
    controles = [
        (investering, "≤", b["mandaat_eur"], "€"),
        (v["gbo_m2"], "≤", b["bvo_m2"] - b["overig_m2"], "m²"),
        (v["pv_m2"], "≤", b["dak_bruikbaar_m2"], "m²"),
        (v["procedure_eur"], "≥", b["procedure_min_eur"] if n else 0, "€"),
        (dagen, "≥", b["procedure_dagen"] if n else 0, "dagen"),
        (v["gbo_m2"], "=", programma, "m²"),
        (v["eindwaarde_eur"], "=", waarde, "€"),
        (v["investering_eur"], "=", investering, "€"),
        (s, "≥", (n * b["sociaal_min_pct"] + 99) // 100, "sociale woningen"),
        (v["koop_eur"], "=", b["koop_contract_eur"], "€"),
    ]
    regels = []
    for i, (x, op, y, eenheid) in enumerate(controles, 1):
        klopt = {"≤": x <= y, "≥": x >= y, "=": x == y}[op]
        regels.append(dict(code=f"S{i:02d}", waarde=x, operator=op, norm=y, eenheid=eenheid, klopt=klopt))
    basis = residu(waarde, bouw)
    druk = residu(pct(waarde, 95), pct(bouw, 110))
    return dict(id=v["id"], controles=regels, eindwaarde_eur=waarde, investering_eur=investering,
                residu_eur=basis, ruimte_eur=basis-b["koop_contract_eur"],
                stress_residu_eur=druk, stress_ruimte_eur=druk-b["koop_contract_eur"])


def toets(data):
    valideer(data)
    rijen = [reken(data["basis"], v) for v in data["varianten"]]
    register = []
    for soort, lijst in [("S", SCRIPTS), ("R", VRAGEN), ("M", [MENS])]:
        for nr, (paar, vraag, eigenaar) in enumerate(lijst, 1):
            code = f"{soort}{nr:02d}"
            fouten = [v["id"] for v in rijen for k in v["controles"] if k["code"] == code and not k["klopt"]]
            status = ("AFWIJKING" if fouten else "SLUIT AAN") if soort == "S" else "OPEN"
            register.append(dict(code=code, relatie=paar, vraag=vraag, eigenaar=eigenaar, status=status, fouten=fouten))
    afwijkingen = sum(len(x["fouten"]) for x in register)
    return dict(bron=data["bron"], invoer=data, aspecten=ASPECT, register=register, varianten=rijen, afwijkingen=afwijkingen,
                status="HERSTEL NODIG" if afwijkingen else "WACHT OP TOETSING", vrijgave=False)


def getal(n):
    return f"{n:,}".replace(",", ".")


def html(r):
    def tabel(kop, regels):
        return ("<div><table><thead><tr>" + "".join(f"<th>{escape(k)}</th>" for k in kop) +
                "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{escape(str(x))}</td>" for x in rij) +
                "</tr>" for rij in regels) + "</tbody></table></div>")

    vs = r["varianten"]
    fout = [(v["id"], k["code"], getal(k["waarde"]), k["operator"], getal(k["norm"]), k["eenheid"])
            for v in vs for k in v["controles"] if not k["klopt"]]
    inhoud = ["""<!doctype html><html lang="nl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Variantencontrole · Heyma</title><style>
*{box-sizing:border-box}body{max-width:1120px;margin:auto;padding:3%;font:16px/1.5 system-ui;color:#122d2b}
header{background:#0b3836;color:white;padding:2em;border-radius:12px}strong{color:#d8f78f;letter-spacing:1px}
h1{font-size:clamp(24px,4vw,36px);margin:.35em 0}h2{margin:1.6em 0 .4em;font-size:21px}
div{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:.6em;border-bottom:1px solid #d5ddda;vertical-align:top}
th{background:#e8f3ef}td:first-child{font-weight:bold}tr:nth-child(even){background:#f7faf9}small{overflow-wrap:anywhere}
article{padding:1em;background:#fff2d6;margin-top:1em}section td:not(:first-child){text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}section th{text-align:right}
@media print{body{padding:0}header,strong{color:black}tr{break-inside:avoid}div{overflow:visible}table{font-size:10px}}
</style><header><strong>HEYMA &nbsp; / &nbsp; FICTIEVE REKENPROEF</strong>""",
        f"<h1>{r['status'].capitalize()} · geen vrijgave</h1>{len(fout)} afwijking(en) in {len(vs)*10} controles over {len(vs)} varianten. "
        "De elf reviewvragen en het onafhankelijke oordeel staan open.</header>"]
    if fout:
        inhoud += ["<article>Herstel eerst de brongegevens. De uitkomsten hieronder kunnen vertekend zijn.</article>",
                   "<h2>Afwijkingen</h2>", tabel(["Variant", "Toets", "Waarde", "Eis", "Norm", "Eenheid"], fout)]
    inhoud += ["<h2>Kantoor behouden of verbouwen tot woningen?</h2>",
                "<p>V00 is het bestaande kantoor. Alle bedragen zijn in hele euro’s. Het residu is de beschikbare koopruimte na kosten en doelmarge. De kolommen ‘over’ trekken daar de contractprijs van af.</p><section>",
                tabel(["Variant", "Eindwaarde", "Investering", "Residu", "Over", "Residu bij stress", "Over bij stress"],
                      [[v["id"]] + [getal(v[k]) for k in ("eindwaarde_eur", "investering_eur", "residu_eur",
                                                           "ruimte_eur", "stress_residu_eur", "stress_ruimte_eur")] for v in vs]),
                "</section><p>Stress combineert 5% lagere eindwaarde met 10% hogere bouwkosten inclusief zonnepanelen. "
                "Een negatieve uitkomst vraagt beoordeling. Het script toetst de aansluiting op de invoer en kiest geen variant. "
                "Deze vereenvoudiging vervangt de BEO niet.</p>"]
    inhoud += ["<h2>Uitgangspunten per variant</h2><section>",
                tabel(["Variant", "Woningen", "Sociaal", "m² per woning", "Kantoor m²", "GBO m²", "PV m²", "Bouw €/m²", "Procedure €"],
                      [[v["id"]] + [getal(v[k]) for k in ("woningen", "sociaal", "woning_m2", "kantoor_m2",
                                                           "gbo_m2", "pv_m2", "bouw_eur_m2", "procedure_eur")]
                       for v in r["invoer"]["varianten"]]), "</section>"]
    b = r["invoer"]["basis"]
    inhoud.append("<p>Waarde per m² GBO in euro’s · kantoor " + getal(b["prijs_kantoor_m2"]) +
                  " · sociaal " + getal(b["prijs_sociaal_m2"]) + " · vrije sector " + getal(b["prijs_vrij_m2"]) +
                  ". PV kost € " + getal(b["pv_eur_m2"]) + " per m² paneel. De kostenopslag bedraagt " +
                  getal(b["opslag_pct"]) + "% over de bouwsom inclusief PV. De marge bedraagt " +
                  getal(b["marge_pct"]) + "% van de eindwaarde. De contractprijs is € " + getal(b["koop_contract_eur"]) + ".</p>")
    for titel, letter in [("Rekencontroles", "S"), ("Vragen voor onafhankelijke review", "R"), ("Schriftelijk oordeel", "M")]:
        inhoud += [f"<h2>{titel}</h2>", tabel(["Code", "Samenhang", "Vraag", "Vakrol", "Status"],
                    [(k["code"], " × ".join(ASPECT[c] for c in k["relatie"]), k["vraag"], k["eigenaar"],
                      k["status"] + " " + ", ".join(k["fouten"])) for k in r["register"] if k["code"].startswith(letter)])]
    inhoud.append("<p>Vermeld bij elke bevinding de variant, bron, versie, vindplaats, risico, herstelactie en verantwoordelijke. "
                  "De tegenlezer legt het oordeel vast. Het MT beslist afzonderlijk.</p>"
                  f"<small>Fictieve bron {escape(r['bron'])} · SHA-256 van het invoerbestand {r['sha256']}</small></html>")
    return "".join(inhoud)


def uniek(pairs):
    d = dict(pairs)
    eisen(len(d) == len(pairs), "Dubbele JSON-sleutel")
    return d


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("invoer", type=Path)
    parser.add_argument("--uit", type=Path, help="Nieuw pad zonder extensie voor HTML en JSON")
    args = parser.parse_args()
    try:
        raw = args.invoer.read_bytes()
        r = toets(json.loads(raw.decode("utf-8"), object_pairs_hook=uniek))
        r["sha256"] = hashlib.sha256(raw).hexdigest()
        if args.uit:
            json_pad = Path(str(args.uit) + ".json")
            html_pad = Path(str(args.uit) + ".html")
            eisen(not any(p.exists() for p in (json_pad, html_pad)), "Kies een nieuw uitvoerpad")
            rapport = html(r)
            with json_pad.open("x", encoding="utf-8") as f:
                json.dump(r, f, indent=2, ensure_ascii=False)
            with html_pad.open("x", encoding="utf-8") as f:
                f.write(rapport)
        print(f"{r['status']} · {r['afwijkingen']} afwijking(en) · 11 vragen en 1 oordeel open · geen vrijgave")
        for k in r["register"]:
            if k["fouten"]:
                print(k["code"], ", ".join(k["fouten"]), k["vraag"])
        return int(bool(r["afwijkingen"]))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"GEBLOKKEERD · geen vrijgave · {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
