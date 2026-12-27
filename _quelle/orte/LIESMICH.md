# Ortsdaten (../src/orte.txt)

Neu erzeugen: `python3 -I erzeugen.py <cities.pbf> <zipcodes.de.csv>`

- Orte: GeoNames (https://www.geonames.org), Lizenz CC BY 4.0 (Namensnennung nötig), bezogen über das npm-Paket `all-the-cities` 3.1.0 (Paket: MIT), Datei `cities.pbf`.
  Deutschland ab 1.000 Einwohner, 30 weitere Länder ab 10.000, ohne Stadtteile. Gekürzt, gerundet, einige Namen ersetzt.
- PLZ: ebenfalls GeoNames (Postal Codes), Lizenz CC BY 4.0, bezogen über https://github.com/zauberware/postal-codes-json-xml-csv (`data/DE.zip`, darin `zipcodes.de.csv`).
  Bei mehreren Orten je PLZ das Mittel der Koordinaten, dazu der Ortsname, wenn er in der Ortsliste steht.
- `stellen.json`: Stellenorte von Hand, Schlüssel "Ort|Bundesland"; `null` = bewusst ohne Entfernung.

