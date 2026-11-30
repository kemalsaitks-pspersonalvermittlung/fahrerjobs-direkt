# Fahrerjobs direkt

Live: https://www.fahrerjobs-direkt.de/ (GitHub Pages, Branch main, Root)

- Quellen: `_quelle/` (build.py, social.py, src/jobs.json, src/config.json, src/news.json, src/logos/ …)
- Bauen: `cd _quelle && python3 build.py` → schreibt die fertige Seite ins Repo-Root (inkl. CNAME).
  Erhalten bleiben: `_quelle/`, `fonts/`, `README.md`, `CNAME` und alle Punkt-Dateien.
- Medien (Videos/Bilder) kommen weiter per jsDelivr aus dem Repo ps-media.
- Keine Kundendaten ins Repo – das Repo ist öffentlich.
