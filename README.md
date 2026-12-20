# Heyma VGO · openbare proef 0.1.1

**Openbare demonstratie.** Hier staan 17 Codex-rollen, een buurtscan, een rekenproef en het dagelijkse ochtendrapport. Gebruik uitsluitend openbare of fictieve gegevens. Bestanden, issues, logboeken en rapporten kunnen voor iedereen zichtbaar zijn.

[**Open het laatste ochtendrapport**](https://github.com/FrankPostDura/Frank-Dura/blob/rapport/Ochtendrapport.md) · [Bekijk de vijf rolproeven](proeven/README.md)

[Download de demonstratie](https://raw.githubusercontent.com/FrankPostDura/Frank-Dura/main/Heyma-demo.html) en open het opgeslagen HTML-bestand in je browser. Bekijk ook [het ochtendrapport in Actions](https://github.com/FrankPostDura/Frank-Dura/actions/workflows/ochtend.yml), [de 17 rollen](kader/rollen.txt) en [de rekenproef](toets/README.md).

Open **Heyma-demo.html** voor de vaste demonstratie van 20 december 2026. Het model is illustratief. De voorbeelddossiers staan los van elkaar. Werkt zonder extern JavaScript. Een beheerde browser kan lokale HTML blokkeren. Gebruik dan de losse rapporten in toets/ en de afbeelding in bronnen/.

## GitHub Actions
Een wijziging van de ochtendworkflow op main start een bronproef. Gebruik voor een losse run **Actions → Ochtendrapport Heyma → Run workflow** op main. De taak is begrensd tot deze repository. Het schema start vervolgens dagelijks om 07.00 uur in Europe/Amsterdam op de standaardbranch main. GitHub kan de start uitstellen of overslaan bij drukte. Voor een harde levertermijn is bewaking op een beheerde host nodig. Er kunnen Actions-minuten en opslag worden verbruikt.

De samenvatting verschijnt in de uitgevoerde taak. Een afzonderlijke publicatiestap werkt alleen Ochtendrapport.md op de branch rapport bij. Dat bestand krijgt ook op maandag de weekselectie. Bij een mislukte bronmeting verschijnt een waarschuwing. Controleer de datum omdat ook de publicatiestap kan mislukken. Dit bestand en de geschiedenis zijn openbaar. Het downloadbare archief bevat ochtend.md en bewijs.json, op maandag ook week.md. De bewaartermijn voor het archief is zeven dagen. Logs, samenvattingen en caches volgen GitHub-instellingen. De taak verstuurt geen mail en werkt geen ChatGPT-pagina bij. Stop de planning via Actions → Ochtendrapport Heyma → Disable workflow. Activeer niet tegelijk de alternatieve systeemdienst.

De taak vergelijkt openbare publicaties en RVO-pagina’s met de laatst bewaarde index per bron. Bij ontbrekende of verlopen cache is de volgende run een nulmeting. Geen volledige historie. Controleer uitval in de samenvatting en de status van de taak. Controleer wijzigingen aan agents en workflows vóór samenvoegen. Er zijn geen API-sleutels nodig.

## Lokaal installeren in Codex
Open een terminal in de uitgepakte repository met een recente Codex CLI. Gebruik een door jezelf gecontroleerde bronmap. De ingevoerde map blijft nodig als lokale pluginbron.

```sh
codex plugin marketplace add .
codex plugin add heyma-vgo@heyma-pilot
codex plugin list
```

Controleer of de lijst de versie 0.1.1 en de status installed, enabled toont. Start een nieuwe sessie in deze projectmap om de profielen te gebruiken. De lokale installatie geldt uitsluitend voor deze Codex-omgeving. De privéplugin in ChatGPT heeft een aparte installatie.

## Snelstart
Python 3.11+ met IANA-tijdzones, getest onder Linux, uitsluitend standaardbibliotheek voor de basis. Voer vanuit de hoofdmap uit.

```sh
python3 -B testen.py
python3 -B werkdag.py
python3 -B ochtend.py
python3 -B werkdag.py --live
```

Gebruik python3 -B ochtend.py --live voor de openbare ochtendtaak met vergelijking en een aparte map uitvoer/ochtend. De laatste opdracht hierboven ververst uitsluitend de openbare voorbeeldbronnen en schrijft ook een fictieve rekenproef in een eigen JSON-bestand. Geen API-model of e-mail. De mappen uitvoer/<UTC-tijd>/ bevatten ochtend.md en bewijs.json plus beide rekenrevisies. De monitor vergelijkt met de vorige geslaagde meting per bron in uitvoer/monitor. Bij code 2 ontbreekt een onderdeel. Code 0 betekent technische afloop. Lees altijd de waarschuwingen. De vaste HTML wordt niet automatisch vernieuwd. demo_maken.py bouwt hem opnieuw uit de bijgeleverde vaste voorbeelden. Pas de demonstratieteksten aan bij wijziging van voorbeelden.

- bronnen/README.md geeft de adresroute. Alleen publieke voorbeelden gebruiken. Opvragen stuurt adres, coördinaten en/of objectcodes naar de bron.
- extra/indicator.py BU05990110 leest de Leefbaarometer 2024. Een 16-cijferig BAG-verblijfsobject-ID gebruikt EP-online v5. Laat alleen een bevoegde beheerder EP_ONLINE_KEY via de geheimenkluis in de runtime plaatsen. De sleutel hoort nooit in de commandoregel, chat of Git. Er is geen gekwalificeerde labelopvraag uitgevoerd. Controleer geldigheid en status apart.
- perceel/, monitor/, corporatie/ en toets/ hebben eigen uitleg en bronnen. De Havensteder-controle staat los van de dagtaak.
- kader/rollen.txt bevat taak en overdracht. beheer/ beschrijft de optionele systeemdienst en GitHub-inrichting.
- Open het gecontroleerde project in een vertrouwde Codex-omgeving met ondersteuning voor aangepaste agents. Het bevat 17 alleen-lezen profielen in .codex/agents/, met regie via AGENTS.md. Probeer “Gebruik vgo_04 en vgo_05 op bronnen/voorbeeld.json. Geef per rol één feit, één beperking en de eerstvolgende vraag.” Controleer in de interface of aparte agents werkelijk gestart zijn. Een rolbeschrijving is geen eigen beveiligingsgrens.
- heyma-vgo/ is de draagbare pluginbron. Wie toegang heeft tot de afzonderlijke ChatGPT-plugin kan Heyma VGO | Agententeam selecteren. Vraag “Start de Heyma-demo offline. Toon het ochtendrapport, de V04-afwijking en wat de mens nog moet beoordelen.” Bij ontbrekende bestands- of scripttoegang is alleen een gelabelde eerdere meting mogelijk. Werk bij bronwijzigingen de scripts in beide mappen bij en test voor een nieuwe release.

## Proefbewijs
Zie kader/ochtend.md voor de werkelijke gezamenlijke bronopvraag. kader/tegenrapport.md is het onafhankelijke AI-perspectief op de eerste invoer. De uitzondering op de procedurepost bij de nulvariant en de marge over de eindwaarde zijn aannamen van het rekenvoorbeeld. Laat deze door de planoloog en planeconoom beoordelen.
