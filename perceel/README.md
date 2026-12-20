# Kadastrale kaart rond het adrespunt

De [live proef](voorbeeld.json) koppelde het adrespunt van Coolsingel 40 in Rotterdam aan het kadastrale perceel Rotterdam (RTD08), sectie AD, nummer 6. Het Kadaster geeft 8.520 m² als vastgestelde grootte. Die oppervlakte betreft het perceel. Tel deze nooit op bij de gebruiksoppervlakte van het gebouw.

Bron [Kadaster via PDOK, Kadastrale Kaart](https://api.pdok.nl/kadaster/brk-kadastrale-kaart/ogc/v1/collections) onder [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.nl). De uitvoer selecteert kenmerken na een lokale geometrische toets. De opgenomen URL en tijden horen bij de uitgevoerde proef.

## Gebruik

Draai vanuit de map `pilot` met Python 3.10 of hoger. Voor de eerste twee opdrachten is uitgaand HTTPS naar `api.pdok.nl` nodig. De tests werken offline.

```sh
python3 -B perceel/kaart.py
python3 -B perceel/kaart.py --invoer bronnen/voorbeeld.json --uit perceel/nieuwe-meting.json
python3 -B -m unittest discover -s perceel -v
```

Gebruik uitsluitend openbare oefenlocaties. Naar PDOK gaat een klein zoekvak rond het adrespunt uit de buurtscan. Ook coördinaten kunnen een locatie onthullen. Het script vraagt geen eigendomsgegevens op. Het accepteert precies één perceelvlak waarin het punt ligt, controleert op binnenringen en blokkeert bij een positie op of vlak bij de grens. De technische tolerantie van 0,000001 graad geeft geen garantie over de nauwkeurigheid van de bronkaart. De retourcode is 2 bij een fout of bestaande uitvoernaam en 0 bij een indicatieve koppeling.

Controleer de aansluiting op het volledige gebouw en eventuele andere percelen met een deskundige. Voor juridische grenzen, rechten of eigendom is afzonderlijk bevoegd onderzoek nodig.
