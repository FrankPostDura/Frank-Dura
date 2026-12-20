# Openbare buurtscan en gebouwgegevens

De Gebiedsagent en Gebouwagent kunnen dezelfde gecontroleerde adresinvoer gebruiken. De demonstratie gebruikt het **stadhuis van Rotterdam** aan de Coolsingel 40. Dit is een openbaar voorbeeld zonder veronderstelde vastgoedopgave. De scan leest publieke bronnen en schrijft JSON naar standaarduitvoer. Hij maakt geen dossier of CRM-record aan.

## Probeer de pilot

Gebruik Python 3.10 of hoger vanuit de hoofdmap van het pakket. De scan zelf gebruikt alleen de standaardbibliotheek. Op Windows kan `py -3` de opdracht `python` vervangen.

```sh
python bronnen/buurtscan.py --voorbeeld
python bronnen/buurtscan.py 3011AD 40
python -B -m unittest discover -s bronnen -v
```

De eerste opdracht gebruikt [het vastgelegde resultaat](voorbeeld.json) van 20 december 2026 en geeft `offline_voorbeeld` als modus. Bij live gebruik staat `live` in het resultaat. De derde opdracht test de controles zonder internet. Open [het 3D-voorbeeld](stadhuis.html) rechtstreeks in een browser. Dit model hoort bij het voorbeeld en verandert niet door een nieuwe scan. Test het openen op de presentatiecomputer. De beheerde testbrowser blokkeerde lokale bestandslinks. De bediening is wel getest met de HTML in het browsergeheugen. Bij een blokkade is er een [reserveafbeelding](stadhuis-voorbeeld.png). IT kan de HTML ook intern aanbieden.

De beheerder kan de maquette opnieuw opbouwen in een werkkopie van deze map. Download het openbare [CityJSON-bronbestand](https://api.3dbag.nl/collections/pand/items/NL.IMBAG.Pand.0599100000701897) als `stadhuis.json` en voer `python bronnen/ververs_stadhuis.py stadhuis.json JJJJ-MM-DD` uit met de echte raadpleegdatum. Deze opdracht vervangt de modeldata in `stadhuis.html`. Hij stopt bij afwijkingen van de vastgelegde modelkenmerken. Controleer het resultaat en actualiseer de reserveafbeelding afzonderlijk.

Voor een nieuwe scan zijn een Nederlandse postcode en een huisnummer zonder toevoeging nodig. De pilot ondersteunt één uniek hoofdadres met één bijbehorend pand. Controleer het teruggegeven adres, de BAG-status en het gebruiksdoel vóór interpretatie. Ga bij meerdere treffers, gesplitste gebouwen of een andere status dan ‘in gebruik’ eerst terug naar de registratie en de gebouweigenaar.

**Gegevensuitwisseling.** De postcode en het nummer gaan naar PDOK. De buurtcode gaat naar PDOK en CBS, het objectnummer naar PDOK en het pandnummer naar 3DBAG. Deze gegevens komen ook in de uitvoer. Gebruik uitsluitend adressen waarvan de organisatie deze doorgifte toestaat. Alleen uitgaand HTTPS naar `api.pdok.nl`, `datasets.cbs.nl` en `api.3dbag.nl` is nodig. De test vereiste vrijgave van netwerkverkeer in de uitvoeromgeving. Er is geen wachtwoord of API-sleutel gebruikt. Bij een netwerkfout toont het script de fout expliciet. Het wisselt nooit stilzwijgend naar voorbeelddata.

## Wat de proef aantoont

| Stap | Resultaat van de openbare proef | Controle of betekenis |
|---|---|---|
| [PDOK Locatieserver](https://api.pdok.nl/bzk/locatieserver/search/v3_1/free?q=3011AD+40&fq=type%3Aadres&fq=postcode%3A3011AD&fq=huisnummer%3A40&rows=10) | Coolsingel 40, Rotterdam | Unieke treffer, BAG-nummeraanduiding en objectnummer |
| [CBS Wijk- en Buurtkaart 2024 via PDOK](https://api.pdok.nl/cbs/wijken-en-buurten-2024/ogc/v1/collections/buurten/items?buurtcode=BU05990110&limit=2&f=json) | Stadsdriehoek, BU05990110 | Het adrespunt valt binnen de buurtgrens van het tabeljaar. De scan vergelijkt ook buurtnaam en gemeente- en buurtcode. |
| [CBS Kerncijfers wijken en buurten 2024](https://datasets.cbs.nl/odata/v1/CBS/85984NED/Properties) | 20.440 inwoners en 11.131 woningen | Beide cijfers komen overeen met de CBS-kaart. Dat is een interne consistentiecontrole binnen dezelfde bronhouder. De beide tabellen leveren geen twee onafhankelijke tellingen. |
| [BAG-verblijfsobject](https://api.pdok.nl/kadaster/bag/ogc/v2/collections/verblijfsobject/items?identificatie=0599010000156729&f=json&limit=2) | Kantoorfunctie, 29.319 m² gebruiksoppervlakte | Geldt voor verblijfsobject 0599010000156729. Voor BVO en verhuurbaar oppervlak zijn aparte metingen nodig. |
| [BAG-pand](https://api.pdok.nl/kadaster/bag/ogc/v2/collections/pand/items/e3390311-2ee6-5b18-8e81-aabafdaf9d6a?f=json) | Pand 0599100000701897, bouwjaar 1920 | Wederzijdse verwijzing tussen verblijfsobject en pand |
| [3DBAG](https://api.3dbag.nl/collections/pand/items/NL.IMBAG.Pand.0599100000701897) | Dak P50 op 24,705 m NAP, maaiveld op 0,325 m NAP, verschil 24,38 m | AHN5, meetjaar 2023. De mediaan geeft een indicatie. Voor de maximale bouwhoogte of maatvoering is toetsing nodig. De geometrie van LoD2.2 heeft validatiecode 303. |

De CBS-tabel is vastgezet op **2024** om de definities en de bijbehorende buurtgeometrie te kunnen controleren. Live ophalen ververst de tabelversie binnen dit jaar. De scan claimt geen actuele stand van de woningmarkt. Voor een nieuw jaar moeten tabelnummer, meetcodes, eenheden, jaar, buurtgrenzen en proefresultaat samen worden gecontroleerd. De twaalf indicatoren hebben elk een eigen identificatie, eenheid en gebied in `feiten`. De exacte URL en opvraagtijd per dienst staan in `bronnen`. Raadpleeg voor interpretatie ook de [CBS-definities](https://datasets.cbs.nl/odata/v1/CBS/85984NED/MeasureCodes).

**Voorbeeld van een vervolgvraag.** Voor deze buurt meldt CBS 7.815 eenpersoonshuishoudens op 12.360 huishoudens. Toets met de corporatie hoe de woningtypen en betaalbaarheid aansluiten op hun vraag. Corporatiebezit van 17% is een eigendomscategorie. Gebruik huurprijzen om het sociale aandeel te bepalen. De 7% onbewoonde woningen betekent dat op de peildatum niemand stond ingeschreven. Feitelijke leegstand en beschikbaarheid vragen veldonderzoek. Afstanden zijn buurtgemiddelden over de weg.

## Hoe de uitkomst wordt beoordeeld

- Een bronstatus `ontvangen` betreft de technische ontvangst. Raadpleeg altijd ook `status`, `controlepunten` en de bronvelden.
- `geblokkeerd` betekent dat er geen betrouwbaar adres is. `controle_nodig` geeft een afwijking of ontbrekende gegevens aan. Het resultaat behoudt de overige, afzonderlijk gecontroleerde onderdelen. `opgehaald` betekent dat de ingebouwde controles geen afwijking hebben gevonden. Ieder resultaat vereist menselijke beoordeling.
- Exitcode 0 betekent dat alle twaalf indicatoren en gebouwgegevens beschikbaar zijn. Deze code kan samengaan met een geometriewaarschuwing zoals bij het stadhuis. Exitcode 2 duidt op onvolledige data of ongeldige invoer. Controleer in automatisering dus zowel de exitcode als de rapportstatus.
- De scan stopt de betreffende deelstroom bij een dubbelzinnige match, onjuist gebied, ontbrekende controlecijfers, gewijzigde eenheid of tegenstrijdige bronwaarden. Een onderdrukt cijfer blijft onbekend. Vrijgave, projectselectie en een bod vereisen een afzonderlijk besluit.

## Bronvermelding bij hergebruik

BAG via Kadaster en PDOK, [Public Domain Mark 1.0](https://creativecommons.org/publicdomain/mark/1.0/deed.nl). CBS, kerncijfers en Wijk- en Buurtkaart 2024 via PDOK. De gebiedscontrole en selectie van de cijfers zijn bewerkingen. [3DBAG](https://3dbag.nl) door de [3D geoinformation research group van de TU Delft](https://3d.bk.tudelft.nl/) en [3DGI](https://3dgi.xyz/), selectie van hoogtekenmerken, berekend verschil en omzetting naar een interactief model. Voor de CBS-kaart en 3DBAG geldt [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Neem bron, bewerking, raadpleegdatum en toepasselijke licentie over bij verdere verspreiding.
