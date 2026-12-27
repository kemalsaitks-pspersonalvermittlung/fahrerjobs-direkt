# Änderungen vom 26.12.2026

## Direktvermittlung und Preis
- Honorar 3.999 € zzgl. MwSt. je LKW-Fahrer, fällig bei Arbeitsantritt. Einzige Stelle für den Preis: `src/config.json` → `vermittlung.preis` (AGB und Zahlungsseite nutzen den Platzhalter `{{HONORAR}}`). In `config.json` steht der Betrag zusätzlich in `preise.abo.features` und `ps_aktion`.
- Neues Formular `#bedarf` auf `arbeitgeber.html`. Mail-Betreff: `Fahrer-Anfrage (Direktvermittlung): Firma – Anzahl Fahrer, Ort`. Danke-Seite: `danke-arbeitgeber.html?paket=vermittlung`.
- Feld `Profile_per_E-Mail` = freiwillige Einwilligung in künftige Profil-Mails. Vor der ersten Mail bestätigen lassen (Double-Opt-in).

## Richtiggestellte Aussagen
- Lohn und Heimkehr stehen nicht mehr „auf jeder Stelle“, sondern: Fehlt eine Angabe, steht es dran.
- „Geprüft“ gilt nur für Profile, deren Original wir gesehen haben. Keine „geprüften Profile“ mehr als Werbeaussage.
- Restplätze der Gratis-Aktion erscheinen erst, wenn `noch_frei` kleiner als `plaetze` ist.
- Entwurfs-Kasten in den AGB entfernt. Die AGB sind weiterhin nicht anwaltlich geprüft.

## Sprachen
- `i18n.py`: feste Texte (Menü, Fuß, Stellenseite, Formular). `src/stellen_i18n.json`: übersetzte Stellen und feste Werte.
- Jede Stelle gibt es unter `/{en,pl,ro,sq,bs}/stellen/<id>.html`. Google-for-Jobs-Daten stehen nur auf der deutschen Seite.
- Neue oder geänderte Stelle: Eintrag in `src/stellen_i18n.json` ergänzen (`t`, `p`, `stand`). `build.py` meldet fehlende oder veraltete Übersetzungen mit dem richtigen `stand`. Bis dahin zeigt die Seite den deutschen Text.
- Übersetzungen sind von der KI, noch nicht von Muttersprachlern gelesen.

## Beim Livegang
- `src/jobs.json` und `src/news.json` kommen aus dem Repo (nicht in diesem Paket).
- Der tägliche Anzeigen-Service muss neue Stellen auch in `src/stellen_i18n.json` übersetzen.

## 27.12.2026: Eine Vorlage, sechs Sprachen
- Alle Seiten entstehen in de, en, pl, ro, sq, bs aus derselben deutschen Vorlage (build.py, Liste SPRACHSEITEN). uebersetzen.py ersetzt die Texte aus src/texte.json. Ein Block kann in einer Sprache nicht mehr fehlen.
- Nach jeder Änderung an deutschen Texten (News, Preise, Rechtstexte): bauen, die Meldung „Texte ohne Übersetzung“ lesen, in src/texte.json ergänzen. Bis dahin steht dort der deutsche Text.
- Wichtig nach dem Live-Gang: Die Aufgabe „Fahrerjobs-News“ und der Anzeigen-Service müssen neue Meldungen und Stellen in allen Sprachen eintragen (texte.json, stellen_i18n.json).
- Texte nach der USt-Umstellung („zzgl. 19 % USt.“) sind schon übersetzt.
- visum/<land>.html ist jetzt Deutsch, die bisherigen Fassungen liegen unter sq/, bs/, en/visum/.
- Übersetzungen sind von KI, nicht von Muttersprachlern gelesen; Rechtstexte verweisen auf die deutsche Fassung.
- social.py ist die neue Fassung (Bilder als jpg und png), die Schriften dazu liegen in fonts_ttf/DINish-*.ttf (OFL).
