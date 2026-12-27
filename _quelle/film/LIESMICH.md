# Scroll-Film und Filmszenen

Der Film ist aus echten Videoclips gebaut (ein Teil davon laut Urheber mit KI erzeugt). Lkw-Farbe, Beschriftung und Schild sind
nachträglich eingesetzt. **Für neue Stellen, News oder Preise wird dieser Ordner nicht gebraucht**, `build.py` kopiert nur die
fertigen Dateien aus `../src/film/` und `../src/bild/`.

## Quellen
Pixabay, Pixabay-Inhaltslizenz (https://pixabay.com/service/license-summary/). Die Lizenz erlaubt die bearbeitete Nutzung, aber
nicht die Weitergabe der unveränderten Clips. **Deshalb liegen hier keine Clips** und es dürfen auch keine ins Repo (es ist öffentlich).

| Nr. | Urheber | Inhalt | Verwendet für |
|---|---|---|---|
| 341087 | doktorkleinmusic (laut Urheber KI) | Lkw im Nebel, schräg von hinten | Nebel-Szene am Anfang |
| 336725 | doktorkleinmusic (laut Urheber KI) | Lkw fährt nach rechts | „vorbei“ im Arbeitgeberteil |
| 148077 | Matthias_Groeneveld | Autobahn von oben (Drohne) | Dach, Draufsicht, Brücke |
| 8829 | DorianKrauss | Fahrt durch einen Straßentunnel, Blick aus dem Auto | Tunnel („Feierabend.“) |
| 230577 | nicht ermittelt | Autobahn im Sonnenuntergang | Abendszene mit Schild, nur Quellbilder 590–764 (davor und danach fahren Lkw mit lesbaren Firmennamen durchs Bild) |
| 174746 | nicht ermittelt | Dorf von oben (Drohne) | Schlussbild „heim“ |

Die Nennung für Besucher steht im Impressum (`../src/legal.json`, „Bildnachweis“). Bei neuen Clips dort mit ändern.

## Schritte
1. **Nachführen:** Merkmale Bild für Bild verfolgen (optischer Fluss, Homographie, zeitlich geglättet) und das Bild ruhig stellen.
2. **Lackieren:** Maske für Führerhaus und Aufliegerwand, Umfärben in linearem Licht auf das Logo-Gelb #FFC21A, Licht und Glanz bleiben.
3. **Beschriften:** „FAHRER JOBS DIREKT“ in DINish perspektivisch auf die Wand bzw. das Dach gelegt, vorhandene Zeichen wegretuschiert.
4. **Erweitern ins Querformat:** Die Clips sind hochkant. Nebel und Fahrbahn werden seitlich aus den Randspalten fortgesetzt (Zeitschnitt).
5. **Schleifen:** Die letzten Bilder werden in den Anfang geblendet.
6. **Kodieren:** H.264 (BT.709) mit ffmpeg, so stark komprimiert, dass die Dateien klein bleiben; erstes Bild als WebP-Standbild.

## Übergänge
- **Rad im O → Lkw:** Das O gibt den Blick auf das echte Rad des Lkw frei, die Kamera fährt zurück.
- **Wand → Dach:** Beide Male steht dasselbe F gleich groß in der Bildmitte. `kino.js` richtet das schräge F der Wand gerade (Matrix `F.M`) und gleicht das Schwanken des Aufliegers aus.
- **Brücke → Tunnel → Abend:** Der Schatten der Brücke nimmt das Bild mit, am Ende des Tunnels wächst ein Licht aus dem Fluchtpunkt, daraus kommt der Abendhimmel.

## Skripte
| Datei | Zweck |
|---|---|
| `lack.py` | Umrisse, Farbe und Schrift für Clip 341087 (von den anderen Skripten importiert) |
| `spur2.py` | Nachführen 341087, Führerhaus und Wand getrennt → `spur2_341087.npz` |
| `lackfilm.py` | 341087 ruhig stellen, lackieren, beschriften (`von bis ziel`) |
| `hochkant.py` | daraus die Hochkant-Schleife |
| `quer3.py` | daraus das Querformat (`probe` für Testbilder) |
| `zwei.py` | 336725 nachführen (`spur`), Testbild (`bild`), lackieren und beschriften (`von bis ziel`) |
| `quer4.py` | Querformat der zweiten Szene |
| `m_vorbei.py` | Filmszene „vorbei“ nach `../src/bild/` |
| `oben1.py` | 148077: leere Fahrbahn ohne Fahrzeuge |
| `oben2.py` | Farbstimmung und kachelbare Fahrbahn |
| `oben3.py` | Lkw freistellen, lackieren, Dach beschriften, Schatten, übrige Fahrzeuge |
| `schildbau.py` | leeres Autobahnschild (der Ortsname kommt erst im Browser darauf) |
| `anlagen.py` | Bilder und Nebel-Filme für den Scroll-Film nach `../src/film/` |
| `abendprobe.py` | Farbstimmung der Abendszene und Probebild |
| `m_abend.py` | Abendszene kodieren nach `../src/bild/` |
| `tunnelbau.py` | 8829: Schleife suchen, entrauschen, Farbe |
| `wandspur.py` | misst, wo das F der Wandschrift in jedem Bild steht (Tabelle WX/WY in `kino.js`) |
| `m_lib.py` | gemeinsame Helfer zum Lesen und Kodieren |
| `schriftzug.py` | Schriftzug als Umrisse nach `../src/film/zug.json` |

## Ausführen
Python mit opencv-python, numpy, scipy, Pillow (für `schriftzug.py` auch fonttools) und ffmpeg. Aus einem Arbeitsordner
**außerhalb des Repos** starten, in dem `gross/<Nr>.mp4` (die bei Pixabay geladenen Clips) und `roh/` (Zwischendateien) liegen.

Die Skripte dokumentieren die Arbeitsschritte, sie sind keine Ein-Knopf-Kette: Umrisse und Ausschnitte sind Zahlen von Hand und
passen nur zu genau diesen Clips. Das Zusammenfügen von Teilstücken (ffmpeg concat) und das Zwischenbild `roh/oben_leer2.png`
sind nicht als Skript enthalten.

