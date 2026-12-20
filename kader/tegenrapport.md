# Tegenrapport voor 16 · Fictieve kantoortransformatie

**Concept · fase doorlopend · geen vrijgave**
Bron-ID **DEMO-KANTOOR-01-R1**, `toets/fout.json`. Een afzonderlijke projectcode en het prijspeil ontbreken. Het jaar 2027 betreft de planning. In de tabel verwijst B naar `basis` en V00–V08 naar `varianten` op `id`. Het toetskader is `.codex/agents/vgo_14.toml`, R01–R11 en M01.

Een afzonderlijke AI-agent las uitsluitend het toetskader en het fictieve bestand, zonder voorkeursvariant. De aangeleverde totalen waren zichtbaar. De berekening is zelfstandig opgebouwd. Een apart concept voor vergelijking ontbreekt. Dit is geen externe menselijke toets.

## V04 moet terug naar de opsteller

**Blokkerend voor de financiële vergelijking.** V04 bevat 54 woningen van 60 m² en 0 m² kantoor. Dat geeft 3.240 m² GBO. Het veld `gbo_m2` vermeldt 3.180 m². De eindwaarde van € 13.170.000 past bij 17 sociale en 37 vrije woningen. De investering van € 9.375.080 volgt juist de lagere oppervlakte.

Bij behoud van de 54 woningen komt de investering uit op **€ 9.486.944**, een stijging van **€ 111.864** (60 m² × € 1.580/m² × 1,18). De ontwerper moet de woningstaat en oppervlaktestaat vergelijken. De kostendeskundige moet daarna kosten en opbrengsten opnieuw berekenen. De bron is ongewijzigd.

De scriptcontrole gebruikt als aanname aankoop plus procedure plus 1,18 × (GBO × bouwprijs per m² + PV-oppervlak × € 240/m²). Die formule reproduceert alle opgegeven investeringen bij het opgegeven GBO. De eindwaarden volgen uit de aantallen, oppervlakten en prijzen per functie. Zie B `opslag_pct`, `pv_eur_m2`, `prijs_*_m2` en V00–V08 `woningen`, `sociaal`, `woning_m2`, `kantoor_m2`, `gbo_m2`, `bouw_eur_m2`, `pv_m2`, `koop_eur`, `procedure_eur`, `investering_eur` en `eindwaarde_eur`. De grondslag van B `marge_pct` (8%) is onbekend.

## Elf vragen en openstaande acties

De genoemde herstelhouders zijn voorstellen. De bron wijst geen personen aan.

| Vraag | Status en ernst | Bewijs en afwijking | Herstelhouder en noodzakelijke actie |
|---|---|---|---|
| R01 Klantvraag en mandaat | Deels getoetst · hoog | V00 biedt 3.600 m² kantoor. V01–V08 bieden 44–64 woningen. Alle investeringen blijven onder B `mandaat_eur` van € 12 miljoen, ook bij de herberekening van V04. V08 houdt € 57.712 ruimte. De klantvraag ontbreekt. | Opdrachtgever legt per variant het doel en de reikwijdte van het mandaat vast. |
| R02 Constructie en gevel | Open · hoog | V00–V08 `pv_m2` beslaat 100–580 m² bij B `dak_bruikbaar_m2` van 700 m². Draagkracht en gevelopeningen zijn onbekend. | Constructeur toetst dakbelasting. Architect benoemt gevelingrepen en vereiste vergunningstukken. |
| R03 Technische risico’s | Open · hoog | V00–V08 `bouw_eur_m2` en B `opslag_pct` maken dekking voor asbest, fundering of installaties niet herleidbaar. | Kostendeskundige koppelt onderzoeksresultaten aan afzonderlijke posten en risicoreserves. |
| R04 Functie en woningmix | Deels getoetst · hoog | B `sociaal_min_pct` is 30%. V01–V08 halen dit op aantallen, V03 precies met 15 van 50. De juridische grondslag en regels voor functiewijziging en intensiteit ontbreken. | Planjurist controleert omgevingsplan, bindende woningmix en gebruiksgrenzen. |
| R05 Ontbinding | Open · hoog | B `koop_contract_eur` geeft € 3,2 miljoen. Geen contracttekst toont wat gebeurt bij uitblijven van een vergunning. | Contractjurist controleert het ontbindingsrecht, de vergunningseis, de einddatum en de wijze van inroepen. |
| R06 Rechtsbescherming | Open · hoog | V00–V08 `aanvraag` en `bouwstart` liggen 239 dagen uiteen. B `procedure_dagen` is 180. Bekendmaking, procedurevorm, verantwoordelijke en uiterste actiedatum ontbreken. V00 `procedure_eur` is € 0 tegenover B `procedure_min_eur` van € 150.000. | Vergunningencoördinator onderbouwt of het minimum voor V00 geldt en registreert per fase de publicatie, termijn en verantwoordelijke voor inspraak, bezwaar en beroep. |
| R07 Marktprijzen | Open · hoog | B `prijs_*_m2` geeft € 1.900 voor kantoor, € 2.900 voor sociaal en € 4.600 voor vrij. Locatie, peildatum en transacties ontbreken. | Marktonderzoeker onderbouwt per segment het afzettempo en de prijs met lokale transacties. |
| R08 Bewoners | Open · hoog | V01–V08 `sociaal` geeft 14–26 sociale woningen. Woningzoekenden zijn mogelijke begunstigden en omwonenden kunnen bouwhinder ervaren. Buurtgegevens ontbreken. | Omgevingsmanager toetst deze aannamen met woningvraag, verkeersgegevens en bewonersinbreng. |
| R09 Afzetzekerheid | Open · hoog | V00–V08 `eindwaarde_eur` is rekenkundig herleidbaar. Er is geen bewijs voor afdwingbare afname, huur of intenties. | Commercieel verantwoordelijke koppelt bedragen aan getekende afspraken, voorwaarden en onbevestigde aannamen. |
| R10 Subsidie | Open · hoog | B `pv_eur_m2` en V00–V08 `pv_m2` verklaren € 24.000–€ 139.200 aan PV vóór opslag. Subsidie en een begroting zonder steun ontbreken. Het tekort is onbekend. | Financieel adviseur rekent energie- en betaalbaarheidseisen door zonder subsidie en benoemt de resterende dekking. |
| R11 Kostenverdeling | Geblokkeerd · kritiek | B `opslag_pct` van 18% verklaart de opslag. Verdeling van indexatie, belasting en meerwerk ontbreekt. V04 gebruikt tegenstrijdige hoeveelheden voor kosten en opbrengsten. | Kostendeskundige herstelt V04 na verificatie. Contractjurist en fiscalist koppelen de risicoverdeling aan contractartikelen en begrotingsposten. |

**M01 blijft aan een onafhankelijke menselijke tegenlezer.** Leg de ruimtelijke gevolgen, belangen van omwonenden en voorwaarden voor aanvaardbaarheid schriftelijk vast zodra de ontbrekende gegevens beschikbaar zijn. Rol 16 ontvangt alle open punten voor opvolging.
