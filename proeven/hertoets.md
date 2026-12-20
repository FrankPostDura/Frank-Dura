# V04 hersteld · tegenrapport voor rol 16

**Rol 14 · doorlopende toets · fictief kantoor · concept zonder vrijgave**

**De rekenfout is hersteld.** Bij 54 woningen van 60 m² en 0 m² kantoor is het GBO 3.240 m². De investering stijgt door het herstel met € 111.864. De ontwerper moet de 54 woningen en maatvoering nog staven met een woningstaat en tekeningen.

| V04 | R1 | R2 | Eigen berekening R2 |
|---|---:|---:|---:|
| GBO | 3.180 m² | 3.240 m² | 3.240 m² |
| Investering | € 9.375.080 | € 9.486.944 | € 9.486.944 |
| Eindwaarde | € 13.170.000 | € 13.170.000 | € 13.170.000 |

Een apart Python-script berekende het GBO, de investering en de eindwaarde uit aantallen, oppervlakten en tarieven. Bij alle negen varianten komen deze uitkomsten overeen met R2. Voor V04 is gerekend met 18% opslag op bouw en PV als aanname.

- Investering in euro’s = 3.200.000 + 150.000 + 1,18 × (3.240 × 1.580 + 340 × 240).
- Eindwaarde in euro’s = 60 × (17 × 2.900 + 37 × 4.600).

## Open voor besluitvorming

Alle elf vragen blijven geheel of gedeeltelijk open. De ernst is hoog voor de besluitvorming. De genoemde herstelhouders zijn voorstellen.

| Vraag | Ontbrekend bewijs en vervolgactie |
|---|---|
| R01 | Opdrachtgever bevestigt klantvraag en mandaat per variant. V08 houdt slechts € 57.712 over van € 12 miljoen. |
| R02–03 | Constructeur en architect toetsen dak en gevel. Kostendeskundige specificeert dekking voor asbest, fundering en installaties. |
| R04 | Planjurist toetst functie, intensiteit en bindende mix. V04 haalt de rekennorm van 30% met 17 van 54 woningen (31,48%). |
| R05–06 | Jurist controleert ontbinding bij uitblijven vergunning. Vergunningencoördinator onderbouwt € 0 procedurekosten bij V00 tegenover € 150.000 minimum en legt termijnen en verantwoordelijken vast voor inspraak, bezwaar en beroep. |
| R07–09 | Marktteam staaft prijzen en afzet met transacties en getekende afspraken. Omgevingsmanager onderbouwt effecten voor bewoners met buurtgegevens. |
| R10–11 | Planeconoom rekent zonder subsidie en bevestigt de grondslag van 8% marge. Jurist en fiscalist koppelen indexatie, fiscaliteit en meerwerk aan contract en begroting. |

**M01 blijft open.** Een onafhankelijke menselijke tegenlezer moet de ruimtelijke gevolgen en belangen van omwonenden schriftelijk afwegen. Deze AI-hertoets kende R1 en de opgegeven totalen en was dus niet blind.

**Bronnen.** DEMO-KANTOOR-01-R2, `toets/herstel.json`, `basis` voor grenzen en tarieven, `varianten` V00–V08 voor hoeveelheden, kosten, planning en totalen. DEMO-KANTOOR-01-R1, [eerder tegenrapport](../kader/tegenrapport.md), onderdeel V04 en R01–R11. Toetskader `.codex/agents/vgo_14.toml`. Afzonderlijke projectcode en prijspeil ontbreken. Het jaar 2027 betreft de planning.
