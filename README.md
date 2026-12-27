# Fahrerjobs direkt

Live: https://www.fahrerjobs-direkt.de/ (GitHub Pages, Branch main, Root)

- Quellen: `_quelle/` (build.py, social.py, src/jobs.json, src/config.json, src/news.json, src/logos/ …)
- Bauen: `cd _quelle && python3 build.py` → schreibt die fertige Seite ins Repo-Root (inkl. CNAME).
  Erhalten bleiben: `_quelle/`, `fonts/`, `README.md`, `CNAME` und alle Punkt-Dateien.
- Medien (Videos/Bilder) liegen in `_quelle/src/bild` und `_quelle/src/film` und werden beim Bauen kopiert.
- Sprachen: neue Texte in `_quelle/src/texte.json`, neue Stellen in `_quelle/src/stellen_i18n.json` übersetzen (siehe `_quelle/AENDERUNGEN.md`).
- Rückweg: Branch `vor-redesign-2026-12-27` enthält den Live-Stand vor dem Redesign.
- Keine Kundendaten ins Repo – das Repo ist öffentlich.
