# Rekenproef voor bestaande bouw

**Demonstratie met fictieve gegevens.** De film toont rond 01:34 tien aspecten, twintig relaties en 22 controles. De relaties zijn afgelezen uit dat beeld. De vragen, formules, drempels en eigenaren zijn hier ingevuld als voorstel. Laat de ontwikkelaar, planeconoom en onafhankelijke tegenlezer deze invulling toetsen voor toepassing.

## In één minuut

1. Open [rapport-fout.html](rapport-fout.html). S06 signaleert dat er in V04 3.180 m² gebruiksoppervlakte (GBO) is ingetekend. Het programma vergt 54 woningen van 60 m², samen 3.240 m². Laat de ontwerper de meetstaat en het programma vergelijken.
2. Open [rapport-herstel.html](rapport-herstel.html). De fictieve meetstaat is gecorrigeerd naar 3.240 m². De investering stijgt € 111.864 naar € 9.486.944. Tien rekenregels sluiten nu aan voor alle negen varianten. **Elf reviewvragen en een schriftelijk oordeel blijven open.**
3. Vergelijk de kolommen ‘Residu’ en ‘Residu bij stress’. V04 heeft in de basis het hoogste residu van € 5.829.456. Bij 5% lagere eindwaarde en 10% hogere bouwkosten staat V02 met € 4.639.932 boven V04 met € 4.609.942. Het MT weegt de uitkomst met de vakinhoudelijke beoordeling.

## Zelf uitvoeren

Python 3.10 of hoger, alleen standaardbibliotheek. Voer de opdrachten afzonderlijk uit vanuit de map `pilot`. Het eerste commando meldt opzettelijk een fout. De optionele vlag `--uit` vereist een nieuwe naam per uitvoering.

```sh
python3 -B toets/controle.py toets/fout.json --uit toets/proef-1
python3 -B toets/controle.py toets/herstel.json --uit toets/proef-2
python3 -B -m unittest discover -s toets -v
```

| Retourcode | Betekenis | Actie |
|---|---|---|
| 1 | Script vindt een of meer afwijkingen | Corrigeer de bron, maak een nieuwe revisie en toets opnieuw |
| 0 | Rekenkundige aansluitingen in orde | Start de onafhankelijke toets. Vrijgave blijft uit |
| 2 | Invoer, pad of verwerking ongeldig | Stop en controleer bestanden en uitvoerpad |

Laat een vervolgproces bij elke afwijkende retourcode stoppen. **Ook bij code 0 blijft `vrijgave` altijd `false`.** Deze module heeft geen functie waarmee iemand een besluit kan registreren, een bestand kan verzenden of een BEO kan bijwerken. Er is geen authenticatie of formeel accorderingssysteem. Het resultaat beschrijft de aangeleverde gegevens. Het bewijst geen juistheid of herkomst.

## Invoer, herkomst en uitvoer

- `fout.json` en `herstel.json` zijn volledige fictieve bronbestanden voor revisies R1 en R2. Onder `basis` staan de gezamenlijke aannames en normen. Onder `varianten` staan de invoer per ontwerp en de opgegeven bedragen. De demonstratie ondersteunt één kantoor als V00 plus 8 tot 14 onderscheidende woonvarianten met één woningmaat per variant. Gehele euro's, gehele m², gehele percentages en datums in JJJJ-MM-DD. Een procedure van 180 kalenderdagen en 30% sociale huur zijn scenarioaannames. Hiervoor geldt geen uitspraak over lokale voorschriften.
- `rapport-*.json` bevat de brongegevens, een SHA-256-controlesom van de oorspronkelijke invoerbytes, de 22 regels, de afzonderlijke vergelijkingen en de uitkomsten per variant. De controlesom is bedoeld voor versiecontrole. De HTML toont een leesbaar overzicht. De uitvoer bevat dus invoergegevens. Gebruik uitsluitend oefenmateriaal.
- In het register staat S voor script, R voor de Reviewagent en M voor mens. C–J en G–I worden elk door een script en een reviewvraag bestreken. M01 betreft planologie en locatie. De Reviewagent bereidt per vraag en variant een antwoord met bron, versie, vindplaats, risico, actie en eigenaar voor. Een onafhankelijke specialist controleert het antwoord. Een externe tegenlezer legt het oordeel schriftelijk vast voorafgaand aan de besluiten over haalbaarheid en voorlopig ontwerp.
- Voor ingebruikname moeten bronregister, identiteit, scheiding van rollen, dossierbeveiliging, bewaartermijnen, logging en een apart beslisproces worden ingericht. Vergelijk de berekening eerst met een gecontroleerde kopie van het leidende model. Onderzoek afwijkingen per post.

## Rekenwijze

Het ontwerp levert het ingetekende GBO en de vierkante meters zonnepanelen (PV). Het programma bepaalt de eindwaarde. De prijs per m² verschilt tussen kantoor, sociaal en vrije sector. Deze vereenvoudigde eindwaarde is een oefenaanname.

| Bedrag | Berekening |
|---|---|
| Bouwsom | Ingetekend GBO × bouwkosten per m² + PV-oppervlak × PV-kosten per m² |
| Kosten exclusief koop | Bouwsom + opslag over bouwsom + procedurekosten |
| Investering | Kosten exclusief koop + opgegeven koopprijs |
| Residu | Eindwaarde − marge over eindwaarde − kosten exclusief koop |
| Over | Residu − koopprijs in fictieve conceptovereenkomst |
| Stress | Eindwaarde × 0,95 en bouwsom × 1,10. Opslag en marge worden opnieuw berekend |

Geldposten worden per stap op hele euro’s afgerond, een halve euro naar boven. De minimumomvang van het sociale segment wordt naar boven afgerond op hele woningen. De nulvariant heeft geen functiewijziging en geen minimumaantal sociale woningen. De ruimtecontrole gebruikt de bruto vloeroppervlakte na aftrek van de vaste ruimte buiten het GBO.

Het residu is een indicatie bij statische aannames. Het model mist onder meer tijdwaarde, financieringslasten, belastingen, exploitatiefasen en een uitgewerkte risicovoorziening. Een negatief saldo is een aandachtspunt voor de vakinhoudelijke afweging en kan rekenkundig juist zijn. Gebruik voor besluiten de door de planeconoom beheerde BEO.
