# WhatsApp-Jobalarm – Stand 05.12.2026

## Was schon läuft (ohne Zusatzkosten)
- Anmeldeformular auf der Startseite (`#alarm`): Mobilnummer mit Ländervorwahl, Berufsgruppe, Führerschein/Schein, Wunschregion, Umkreis, Arbeitszeit.
- Eigene, getrennte Einwilligung (Text-Version „Jobalarm-Einwilligung v1 (05.12.2026)“), kein Häkchen vorausgewählt.
- Nachweis: Die Anmeldung kommt per FormSubmit als E-Mail an info@ps-personalvermittlung.de – mit Zeitstempel, Einwilligungstext und ggf. Kampagne (UTM).
- Danke-Seite: `danke-fahrer.html?alarm=1`.

## Automatischer Versand (vorbereitet, braucht Freigabe + Zugang)
Skript: `_quelle/jobalarm.py` – Probelauf ohne `--senden`, echter Versand nur mit `--senden`.
1. Neue aktive Stelle (online seit nach der Anmeldung) → passende Abonnenten (Berufsgruppe, Führerschein inkl. höherer Klassen, Region) → Nachricht über eine freigegebene WhatsApp-Vorlage.
2. Jede Nachricht und jeder Fehler landet in `versand.csv`; dieselbe Stelle geht nie zweimal an dieselbe Nummer.
3. Nummern in `stop.csv` werden nie angeschrieben.

Private Daten (`abonnenten.csv`, `stop.csv`, `versand.csv`) liegen NICHT in diesem öffentlichen Repo, sondern in einem privaten Ordner (`FJ_ALARM_DIR`).

## Was Kemalj dafür braucht
| Was | Wo | Status |
|---|---|---|
| Meta Business-Konto (verifiziert) | business.facebook.com | offen |
| WhatsApp Business Platform / Cloud API mit eigener Nummer (nicht die private WhatsApp-Nummer) | developers.facebook.com | offen |
| Freigegebene Vorlage (Kategorie „Utility“), z. B.: „Neuer Fahrerjob für dich: {{1}} in {{2}}, {{3}}. Details: {{4}} – Abmelden: STOP“ | WhatsApp Manager | offen |
| Dauerhaftes Zugriffstoken + Phone-Number-ID | Meta-App | offen – nie ins Repo, nur als Geheimnis |
| Ort für den automatischen Lauf (z. B. privates GitHub-Repo mit Actions-Secrets oder eigener Rechner) | – | offen |
| STOP-Erkennung automatisch: Webhook-Empfänger (kleiner Server, z. B. Cloudflare Worker); bis dahin STOP-Nachrichten manuell in `stop.csv` eintragen | – | offen |

Kosten: Meta berechnet Vorlagen-Nachrichten je Gespräch nach Land und Kategorie – vor dem Start aktuelle Preise bei Meta prüfen.
