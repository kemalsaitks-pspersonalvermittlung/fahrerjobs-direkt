#!/usr/bin/env python3
"""WhatsApp-Jobalarm für Fahrerjobs direkt.

Ablauf (bei jedem Lauf, z. B. nach dem nächtlichen Neubau):
  1. Neue Stellen ermitteln: aktive Stellen aus src/jobs.json, die nach der Anmeldung online gingen und noch nicht im Versandprotokoll stehen.
  2. Passende Abonnenten finden: Berufsgruppe, Führerschein, Region (Stichwort im Ort), nur mit gültiger Einwilligung.
  3. Nachricht senden über die WhatsApp Business Platform (Meta Cloud API) mit einer freigegebenen Vorlage.
  4. Zustellung und Fehler protokollieren; abgemeldete Nummern (STOP) werden nie angeschrieben.

Datenschutz: Abonnenten, Abmeldeliste und Protokoll liegen NIE im öffentlichen Repo.
Pfade und Zugangsdaten kommen ausschließlich aus Umgebungsvariablen:
  FJ_ALARM_DIR      privater Ordner mit abonnenten.csv, stop.csv, versand.csv
  WA_TOKEN          dauerhaftes Zugriffstoken der WhatsApp Business Platform
  WA_PHONE_ID       Phone-Number-ID der Absendernummer
  WA_TEMPLATE       Name der freigegebenen Vorlage (Parameter: Titel, Ort, Lohn, Link)
  WA_LANG           Sprachcode der Vorlage, Standard "de"
Ohne --senden ist jeder Lauf ein Probelauf: es wird nur angezeigt, wer welche Nachricht bekäme.

abonnenten.csv (Spalten): whatsapp,berufsgruppe,fuehrerschein,region,umkreis,arbeitszeit,einwilligung_am,einwilligungstext
  fuehrerschein mehrere Werte mit "|" getrennt, einwilligung_am im Format JJJJ-MM-TT
stop.csv (Spalten): whatsapp,abgemeldet_am
"""
import csv, datetime, json, os, re, sys, urllib.request

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
SITE = "https://www.fahrerjobs-direkt.de/"
KAT = {"LKW": "lkw", "Bus": "bus", "Zustellung & Transporter": "zustellung", "Stapler": "stapler", "Taxi": "taxi",
       "Krankentransport": "krankentransport", "Bagger": "bagger", "Kran": "kran"}
IMPL = {"CE": {"CE", "C", "C1", "B"}, "C": {"C", "C1", "B"}, "C1": {"C1", "B"}, "DE": {"DE", "D", "B"}, "D": {"D", "B"}}
EXTRA = {"Code 95", "ADR", "Fahrerkarte"}


def norm_tel(t):
    t = re.sub(r"[^\d+]", "", t or "")
    return t if re.fullmatch(r"\+\d{8,15}", t) else ""


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def passt(job, abo):
    if KAT.get(abo.get("berufsgruppe", ""), abo.get("berufsgruppe", "")) != job["kategorie"]:
        return False
    hat = {x.strip() for x in (abo.get("fuehrerschein") or "").split("|") if x.strip()}
    if hat:
        alle = set()
        for h in hat:
            alle |= IMPL.get(h, {h})
        noetig = [x for x in job["fuehrerschein"] if x not in EXTRA]
        if not all(n in alle for n in noetig):
            return False
    region = (abo.get("region") or "").strip().lower()
    weit = (abo.get("umkreis") or "") in ("ganz Deutschland", "auch Ausland")
    if region and not weit and region not in (job["ort"] + " " + json.dumps(job.get("google", {}), ensure_ascii=False)).lower():
        return False
    if (abo.get("umkreis") or "") != "auch Ausland" and job.get("land", "DE") != "DE" and not region:
        return False
    return True


def sende(tel, job):
    body = {"messaging_product": "whatsapp", "to": tel.lstrip("+"), "type": "template",
            "template": {"name": os.environ["WA_TEMPLATE"], "language": {"code": os.environ.get("WA_LANG", "de")},
                         "components": [{"type": "body", "parameters": [{"type": "text", "text": v} for v in
                                        (job["titel"], job["ort"], job.get("lohn") or "auf Anfrage", f'{SITE}stellen/{job["id"]}.html')]}]}}
    req = urllib.request.Request(f'https://graph.facebook.com/v21.0/{os.environ["WA_PHONE_ID"]}/messages',
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + os.environ["WA_TOKEN"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode()).get("messages", [{}])[0].get("id", "")


def main():
    senden = "--senden" in sys.argv
    d = os.environ.get("FJ_ALARM_DIR")
    if not d:
        sys.exit("FJ_ALARM_DIR fehlt (privater Ordner mit abonnenten.csv). Abbruch – nichts gesendet.")
    if senden and not all(os.environ.get(k) for k in ("WA_TOKEN", "WA_PHONE_ID", "WA_TEMPLATE")):
        sys.exit("WA_TOKEN, WA_PHONE_ID oder WA_TEMPLATE fehlt. Abbruch – nichts gesendet.")
    heute = datetime.date.today().isoformat()
    jobs = [j for j in json.load(open(f"{SRC}/jobs.json", encoding="utf8")) if not j.get("online_bis") or j["online_bis"] >= heute]
    stop = {norm_tel(r["whatsapp"]) for r in read_csv(f"{d}/stop.csv")}
    log_path = f"{d}/versand.csv"
    schon = {(r["whatsapp"], r["job"]) for r in read_csv(log_path)}
    abos = [a for a in read_csv(f"{d}/abonnenten.csv") if norm_tel(a.get("whatsapp")) and a.get("einwilligung_am")]
    neu = not os.path.exists(log_path)
    with open(log_path, "a", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        if neu:
            w.writerow(["zeit", "whatsapp", "job", "status", "nachricht_id_oder_fehler"])
        n = 0
        for a in abos:
            tel = norm_tel(a["whatsapp"])
            if tel in stop:
                continue
            for j in jobs:
                if (tel, j["id"]) in schon or j.get("online_seit", "") < a["einwilligung_am"] or not passt(j, a):
                    continue
                zeit = datetime.datetime.now().isoformat(timespec="seconds")
                if not senden:
                    print(f"PROBELAUF  {tel} ← {j['titel']} ({j['ort']})")
                    continue
                try:
                    mid = sende(tel, j); w.writerow([zeit, tel, j["id"], "gesendet", mid]); n += 1
                except Exception as e:  # Fehler protokollieren, nächster Empfänger
                    w.writerow([zeit, tel, j["id"], "fehler", str(e)[:300]])
        print(f"{'Gesendet' if senden else 'Probelauf'}: {n} Nachrichten, {len(abos)} Abonnenten, {len(stop)} abgemeldet.")


if __name__ == "__main__":
    main()
