#!/usr/bin/env python3
"""Baut fahrerjobs-direkt (statische Seite) aus src/ ins Repo-Root (eine Ebene über _quelle/)."""
import json, os, re, shutil, html, datetime, hashlib, urllib.parse
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ort, i18n, uebersetzen as UE
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
OUT = os.environ.get("FJ_OUT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEEP = ("fonts","_quelle","marketing","README.md","CNAME")  # bleibt beim Neubau erhalten (dazu alle Punkt-Dateien wie .git, .nojekyll, und die Google-Bestätigungsdatei google*.html)
MEDIA = "https://cdn.jsdelivr.net/gh/kemalsaitks-pspersonalvermittlung/ps-media@main/"
SITE = "https://www.fahrerjobs-direkt.de/"
MAIL = "info@ps-personalvermittlung.de"
TEL = "+49 173 9505568"
WA = "https://wa.me/491739505568"
JOBS_ALL = json.load(open(f"{SRC}/jobs.json", encoding="utf8"))
_today = datetime.date.today().isoformat()
JOBS = [j for j in JOBS_ALL if not j.get("online_bis") or j["online_bis"] >= _today]
for _j in JOBS:
    if _j.get("top_bis"): _j["top"] = _j["top_bis"] >= _today
CFG = json.load(open(f"{SRC}/config.json", encoding="utf8"))
NEWS = sorted(json.load(open(f"{SRC}/news.json", encoding="utf8")), key=lambda n: n["datum"], reverse=True)
PARTNER = json.load(open(f"{SRC}/partner.json", encoding="utf8"))
WP = CFG.get("werbepartner", {})
_wpf = f"{SRC}/werbepartner.json"
WPL = [x for x in (json.load(open(_wpf, encoding="utf8")) if os.path.exists(_wpf) else []) if (not x.get("bis") or x["bis"] >= _today) and (not x.get("ab") or x["ab"] <= _today)]
TODAY = datetime.date.today()
WERBUNG_AKTIV = TODAY >= datetime.date.fromisoformat(CFG["werbung"]["start"])
G = CFG.get("gratis", {})
GRATIS_AKTIV = bool(G.get("aktiv")) and int(G.get("noch_frei", 0)) > 0 and TODAY <= datetime.date.fromisoformat(G.get("bis", "2000-01-01"))

if os.environ.get("FJ_ALLES"): WERBUNG_AKTIV = GRATIS_AKTIV = True
V = CFG["vermittlung"]  # Honorar der Direktvermittlung: einzige Stelle für den Preis (AGB: Platzhalter {{HONORAR}})
def wa_text(t): return WA + "?text=" + urllib.parse.quote(t)
PA = CFG.get("ps_aktion", {})
PA_AKTIV = bool(PA.get("aktiv")) and TODAY <= datetime.date.fromisoformat(PA.get("bis", "2000-01-01"))
def _pa_link(p=""):
    l = PA["link"]; return l if l.startswith("http") else p + l
def ps_aktion(p=""):
    if not PA_AKTIV: return ""
    pz = "".join(f'<div{" class=\'st\'" if (x[2] if len(x)>2 else "") else ""}><small>{E(x[0])}</small><b>{E(x[1])}</b></div>' for x in PA["preise"])
    return f'''<div class="psa"><div class="psa-l"><p class="eye">{E(PA["eye"])}</p><h3>{E(PA["titel"])}</h3><p>{E(PA["text"])}</p></div>
<div class="psa-r"><div class="psa-p">{pz}</div><a class="btn y" href="{_pa_link(p)}">{E(PA["cta"])}</a><p class="note">{E(PA["hinweis"])}</p></div></div>'''
def ps_aktion_kachel(p=""):
    if not PA_AKTIV: return ""
    return f'<a class="adx pool" href="{_pa_link(p)}"><span class="ad">Für Arbeitgeber</span><div class="hd"><b>0 € heute, zahlen bei Arbeitsantritt</b></div><p>{E(PA["kachel"])}</p><span class="go">{E(PA["cta"])}</span></a>'

WA_GRATIS = WA + "?text=" + __import__("urllib.parse").parse.quote("Guten Tag, wir möchten unsere Fahrerstellen gratis bei Fahrerjobs direkt einstellen.\nFirma: \nLink zu unserer Anzeige: ")
# Restplätze erst zeigen, wenn wirklich welche vergeben sind
GRATIS_REST = f'noch {G["noch_frei"]} von {G["plaetze"]} Plätzen frei' if int(G.get("noch_frei", 0)) < int(G.get("plaetze", 0)) else ""
GRATIS_TITEL = "Gründer-Aktion: " + (GRATIS_REST or f'Die ersten {G.get("plaetze", 10)} Firmen inserieren gratis')
def gratis_box():
    if not GRATIS_AKTIV: return ""
    return f'<div class="gratis"><div><h2>{GRATIS_TITEL}</h2><p>{E(G["text"])}</p></div><div class="ctas"><a class="btn y" href="{WA_GRATIS}" target="_blank" rel="noopener">Link per WhatsApp schicken</a><a class="btn o" href="arbeitgeber.html?paket=gratis#anzeige">Formular ausfüllen</a></div><p class="note">Mit dem Zusenden erlauben Sie uns, Text und Logo für Ihre Anzeige zu verwenden. Es gelten unsere <a href="agb.html">AGB</a>.</p></div>'
LANGS = ["de","en","pl","ro","sq","bs"]
LNAME = {"de":"Deutsch","en":"English","pl":"Polski","ro":"Română","sq":"Shqip","bs":"BHS"}
def wz(p, l): return p if l == "de" else p + "../"
def seite(h, pfad, l="de"):
    """Fertige Seite in Sprache l: Texte übersetzen, eigene Adresse und Verweise auf die anderen Sprachen eintragen"""
    u = pfad[:-10] if pfad.endswith("index.html") else pfad; tief = "../" * pfad.count("/")
    kan = f'<link rel="canonical" href="{SITE}{u}">'; assert h.count(kan) == 1, pfad
    neu = f'<link rel="canonical" href="{SITE}{"" if l == "de" else l + "/"}{u}">'
    if pfad in UE.SEITEN and "hreflang=\"x-default\"" not in h and 'content="noindex"' not in h:
        neu += "".join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{"" if x == "de" else x + "/"}{u}">' for x in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{u}">'
    if l != "de": h = h.replace("</head>", UE.fertig(f'<script src="{tief}txt.js?v={TXT_VER}"></script>') + "</head>", 1)
    return UE.um(h.replace(kan, UE.fertig(neu)), l, pfad)
JS_T = re.compile(r'\b_t\("((?:[^"\\]|\\.)*)"\)')
def js_texte(): return sorted({json.loads(f'"{x}"') for x in JS_T.findall(js() + open(f"{SRC}/schild.js", encoding="utf8").read() + open(__file__, encoding="utf8").read())})
def txt_js(l):
    """Texte, die erst im Browser entstehen (app.js, schild.js): dort steht T("deutscher Text")"""
    return "window.LANG=" + json.dumps(l) + ";window.TXT=" + json.dumps({k: UE.text(k, l, "app.js") for k in js_texte()}, ensure_ascii=False) + ";"
def up(h):
    for a in ('style.css','fonts/','manifest.webmanifest','icons/'):
        h = h.replace(f'href="{a}', f'href="../{a}')
    return h
def hreflang(path_de="index.html"):
    out = f'<link rel="alternate" hreflang="de" href="{SITE}">' + "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{l}/">' for l in LANGS[1:])
    return out + f'<link rel="alternate" hreflang="x-default" href="{SITE}">'
def fakten_ok(j):
    import re
    return bool(re.search(r"\d", j.get("lohn",""))) and not re.search(r"anfrage|absprache|gespräch", j.get("heimkehr","")+" ", re.I) and bool(j.get("fahrzeug","").strip())
def badges(j, L=None):
    L = L or {"fakt":"Fakten komplett","ans":"Antwort in 48 h"}
    out = ""
    if fakten_ok(j): out += f'<span class="fb">✓ {L["fakt"]}</span>'
    if j.get("antwort48"): out += f'<span class="fb">⏱ {L["ans"]}</span>'
    return f'<div class="fbs">{out}</div>' if out else ""
# ---------------- Stellenkarten im Ortsschild-Look (einzige Vorlage für alle Seiten; app.js filtert nur) ----------------
LBL_DE = {"fakt":"Fakten komplett","ans":"Antwort in 48 h","lic":"Führerschein","tour":"Tour","home":"Heimkehr","veh":"Fahrzeug","go":"Details & bewerben","top":"Top-Job","job":"Stelle","pay":"Lohn","save":"Merken","saved":"Gemerkt","share":"Teilen","cmp":"Vergleichen","all":"Alle {n} Stellen zeigen","mine":"Gemerkte Stellen","rm":"Entfernen","close":"Schließen","max":"Es werden die ersten 3 gemerkten Stellen verglichen."}
LBL_X = {
 "en":{"job":"Job","pay":"Pay","save":"Save","saved":"Saved","share":"Share","cmp":"Compare","all":"Show all {n} jobs","mine":"Saved jobs","rm":"Remove","close":"Close","max":"The first 3 saved jobs are compared."},
 "pl":{"job":"Oferta","pay":"Płaca","save":"Zapisz","saved":"Zapisano","share":"Udostępnij","cmp":"Porównaj","all":"Pokaż wszystkie oferty ({n})","mine":"Zapisane oferty","rm":"Usuń","close":"Zamknij","max":"Porównujemy 3 pierwsze zapisane oferty."},
 "ro":{"job":"Ofertă","pay":"Salariu","save":"Salvează","saved":"Salvat","share":"Distribuie","cmp":"Compară","all":"Arată toate ofertele ({n})","mine":"Oferte salvate","rm":"Șterge","close":"Închide","max":"Se compară primele 3 oferte salvate."},
 "sq":{"job":"Vendi i punës","pay":"Paga","save":"Ruaj","saved":"U ruajt","share":"Shpërndaj","cmp":"Krahaso","all":"Shfaq të gjitha ofertat ({n})","mine":"Ofertat e ruajtura","rm":"Hiq","close":"Mbyll","max":"Krahasohen 3 ofertat e para të ruajtura."},
 "bs":{"job":"Posao","pay":"Plata","save":"Sačuvaj","saved":"Sačuvano","share":"Podijeli","cmp":"Uporedi","all":"Prikaži sve oglase ({n})","mine":"Sačuvani oglasi","rm":"Ukloni","close":"Zatvori","max":"Porede se prva 3 sačuvana oglasa."}}
def lbl(l="de"): return LBL_DE if l == "de" else {**LBL_DE, **LP[l]["lbl"], **LBL_X[l], **i18n.LISTE[l]}
def _svg(d): return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
I_HOME = _svg('<path d="M4 11.5 12 4l8 7.5M6 10v10h12V10M10 20v-6h4v6"/>')
I_LIC = _svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 15c.5-1.6 3.5-1.6 4 0M9 11.6a1.4 1.4 0 1 0 0-2.8 1.4 1.4 0 0 0 0 2.8M14 10h4M14 14h3"/>')
I_VEH = _svg('<path d="M2 6h12v10H2zM14 10h4l4 3.5V16h-8z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>')
I_TOUR = _svg('<path d="M8 21 10 3M16 21 14 3M12 5v2M12 11v2M12 17v2"/>')
I_SAVE = _svg('<path d="M6 4h12v16l-6-4.5L6 20z"/>')
I_GLOBE = _svg('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.4 5.5 12 3z"/>')
I_SHARE = _svg('<circle cx="6" cy="12" r="2.5"/><circle cx="17" cy="6" r="2.5"/><circle cx="17" cy="18" r="2.5"/><path d="m8.2 10.8 6.6-3.6M8.2 13.2l6.6 3.6"/>')
def schild(j, l="de"):
    """Ort -> (große Zeile, kleine Zeile) wie auf einem Ortsschild. Nur vorhandene Angaben. Ortsnamen bleiben deutsch wie auf dem echten Schild."""
    import re
    o = j["ort"].strip(); orte = j.get("google", {}).get("orte") or []
    if len(orte) > 1: return i18n.standorte(len(orte), l), ", ".join(x["ort"] for x in orte)
    m = re.match(r"^(.*?)\s*\((.*)\)$", o) or re.match(r"^(.*?) (bei .*)$", o) or re.match(r"^(.*?), (.*)$", o)
    a, b = (m.group(1), m.group(2)) if m else (o, "")
    reg = orte[0].get("region", "") if orte else ""
    return i18n.wert(a, l)[0], ", ".join(x for x in (i18n.wert(b, l)[0], reg if reg != a else "") if x)
def ort_l(j, l):
    """Ort in einer Zeile für Titel und Vergleich"""
    if l == "de": return j["ort"]
    a, b = schild(j, l); return f"{a} ({b})" if b else a
def lohn_teile(t):
    """Lohntext -> (Zahl groß, Rest klein). Es wird nichts umgerechnet oder ergänzt."""
    import re
    m = re.match(r"^((?:ab |bis |ca\. )?[\d.,]+(?:\s?–\s?[\d.,]+)? €)\s*(.*)$", t.strip())
    if not m: return t.strip(), ""
    r = re.sub(r"/\s?(Std\.|Stunde)", " pro Stunde", m.group(2)); r = re.sub(r"/\s?Monat", " im Monat", r)
    return m.group(1), r.strip()
def lohn_satz(j):
    t = j["lohn"].strip(); return t if any(c.isdigit() for c in t) or "lohn" in t.lower() else "Lohn " + t[0].lower() + t[1:]
def lohn_l(j, l="de"):
    """Lohn in Sprache l -> (Zahl groß, Rest klein, übersetzt?)"""
    if l != "de":
        v, ok = i18n.wert(j["lohn"], l)
        if ok: z, _, r = v.partition("|"); return z, r, True
    z, r = lohn_teile(j["lohn"])
    if not any(c.isdigit() for c in z) and "lohn" not in z.lower(): z = "Lohn " + z[0].lower() + z[1:]
    return z, r, l == "de"
def titel_kurz(j, l="de"):
    u = i18n.stelle(j, l); return re.sub(r" \(m/[wfkž]/d\)", "", u["t"] if u else j["titel"])
def scheine(j, l="de"): return " + ".join(i18n.wert(x, l)[0] for x in j["fuehrerschein"])
def heim_stufe(j):
    h = j.get("heimkehr", "").lower()
    return "t" if "täglich" in h else "w" if "wochenende" in h else ""
def kl_noetig(j):
    """Führerscheinklassen für den Abgleich; „C/CE“ im Titel heißt: C genügt."""
    k = [x for x in j["fuehrerschein"] if x not in ("Code 95","ADR","Fahrerkarte")]
    return ["C"] if "C/CE" in j["titel"] else k
def sign_html(j, tag="span", l="de"):
    a, b = schild(j, l)
    return f'<{tag} class="sign{" lang" if len(a) > 13 else ""}"><b>{E(a)}</b>{f"<small>{E(b)}</small>" if b else ""}</{tag}>'
def tools(j, L, p="", l="de"):
    return f'<span class="tls"><button type="button" class="tl sv" data-save="{E(j["id"])}" aria-pressed="false" aria-label="{E(L["save"])}: {E(titel_kurz(j, l))}, {E(schild(j, l)[0])}">{I_SAVE}<span>{E(L["save"])}</span></button><button type="button" class="tl" data-share="{E(j["id"])}" aria-label="{E(L["share"])}: {E(titel_kurz(j, l))}, {E(schild(j, l)[0])}">{I_SHARE}<span>{E(L["share"])}</span></button></span>'
def job_card(j, p="", l="de", sp=None):
    """p = Pfad zur Wurzel, sp = Pfad zum Ordner mit stellen/ in dieser Sprache (Standard: p)"""
    L = lbl(l); sp = p if sp is None else sp; z, r, lok = lohn_l(j, l); num = any(c.isdigit() for c in lohn_teile(j["lohn"])[0])
    top = f'<span class="tp">{E(L["top"])}</span>' if j.get("top") and j.get("paket") != "ps" else ""  # nur gebuchte Top-Plätze
    DT = ' lang="de"'; u = i18n.stelle(j, l); dt = "" if u else DT  # ohne Übersetzung bleibt der deutsche Text, richtig ausgezeichnet
    def f(ic, k, v):
        t, ok = i18n.wert(v, l); return f'<li>{ic}<span><small>{E(k)}</small><b{"" if ok else DT}>{E(t)}</b></span></li>'
    logo = f'<img class="lgo" src="{E(j["logo"] if j["logo"].startswith("http") else p + j["logo"])}" alt="" loading="lazy">' if j.get("logo") else ""
    return f'''<article class="jc" data-id="{E(j["id"])}" data-bis="{E(j.get("online_bis",""))}" data-seit="{E(j.get("online_seit",""))}" data-cat="{E(j["kategorie"])}" data-heim="{heim_stufe(j)}" data-lohn="{1 if num else 0}" data-kl="{E(",".join(kl_noetig(j)))}" data-zu="{E(",".join(x for x in j["fuehrerschein"] if x in ("Code 95","ADR")))}"{ort.geo_attr(j)}>
{sign_html(j, l=l)}{top}<div class="bd"><h3{dt}><a href="{sp}stellen/{E(j["id"])}.html">{E(u["t"] if u else j["titel"])}</a></h3>
<p class="py{"" if num else " no"}"{"" if lok else DT}><b>{E(z)}</b> <span>{E(r)}</span></p>
<ul class="fx">{f(I_HOME, L["home"], j["heimkehr"])}{f(I_TOUR, L["tour"], j["tour"])}<li>{I_LIC}<span><small>{E(L["lic"])}</small><b>{E(scheine(j, l))}</b></span></li>{f(I_VEH, L["veh"], j["fahrzeug"])}</ul>
<p class="mt" hidden></p>
<p class="ag">{logo}{E(i18n.wert(j["arbeitgeber"], l)[0])}{", " + E(L["ans"]) if j.get("antwort48") else ""}</p>
<div class="ft"><span class="go">{E(L["go"])}</span>{tools(j, L, p, l)}</div></div></article>'''
def job_list(js, p="", l="de", sp=None): return "\n".join(job_card(j, p, l, sp) for j in sorted(js, key=lambda j: (bool(j.get("top")) and j.get("paket") != "ps", bool(j.get("top"))), reverse=True))
def jobs_js(l="de"):
    """window.JOBS: auf den Sprachseiten mit übersetzten Angaben; titel_de und ort_de stehen in der Bewerbungsmail"""
    if l == "de": return JOBS
    out = []
    for j in JOBS:
        u = i18n.stelle(j, l); z, r, _ = lohn_l(j, l)
        out.append({**j, "titel_de":j["titel"], "ort_de":j["ort"], "titel":u["t"] if u else j["titel"], "punkte":u["p"] if u else j["punkte"], "ort":ort_l(j, l), "lohn":(z + " " + r).strip(),
                    "fuehrerschein":[i18n.wert(x, l)[0] for x in j["fuehrerschein"]], **{k: i18n.wert(j[k], l)[0] for k in ("heimkehr","tour","fahrzeug","anstellung","arbeitgeber")}})
    return out
def fmt_d(d): y,m,t = d.split("-"); return f"{t}.{m}.{y}"
def news_cards(items, p=""):
    return "".join(f'''<article class="nw"><div class="nw-m"><time datetime="{n["datum"]}">{fmt_d(n["datum"])}</time><span>{E(n["tag"])}</span></div><h3>{E(n["titel"])}</h3><p>{E(n["text"])}</p><a href="{E(n["url"])}" target="_blank" rel="noopener nofollow">Quelle: <span translate="no">{E(n["quelle"])}</span> ↗</a></article>''' for n in items)
E = html.escape
def css(): return "\n".join(open(f"{SRC}/{n}", encoding="utf8").read() for n in ("style.css","seite.css","ort.css"))
def js(): return "\n".join(open(f"{SRC}/{n}", encoding="utf8").read() for n in ("app.js","ort.js"))
VER = hashlib.md5((css() + js() + open(f"{SRC}/film/kino.js", encoding="utf8").read()).encode()).hexdigest()[:8]
TXT_VER = hashlib.md5(open(f"{SRC}/texte.json", "rb").read()).hexdigest()[:8]

MARK = '<path d="M440 110 500 126 378 578 318 562Z M525 126 583 110 706 562 648 578Z M488 180h49v82h-49Z M488 323h49v82h-49Z M488 468h49v82h-49Z"/>'
LOGO = '<svg viewBox="0 0 1024 1024" aria-hidden="true"><rect width="1024" height="1024" rx="200" fill="#FFC21A"/><g fill="#111" transform="translate(512 512) scale(1.32) translate(-512 -344)">'+MARK+'</g></svg>'
KATS = [("lkw","LKW","C · CE · Code 95"),("bus","Bus","D · DE · Linie & Reise"),("zustellung","Zustellung & Transporter","B · Kurier & Paket"),
        ("stapler","Stapler","Staplerschein · Lager"),("taxi","Taxi","B + P-Schein"),("krankentransport","Krankentransport","B + P-Schein · Sanität"),
        ("bagger","Bagger","Baumaschinen · Erdbau"),("kran","Kran","Kranschein · Mobil- & Turmkran")]
LICS = ["B","C1","C","CE","D","DE","Code 95","ADR","P-Schein","Staplerschein","Kranschein","Baumaschinen"]
def ph(h1, inhalt="", pfad="", klein="", cls=""):
    """Kopf der Unterseiten: Schild und Zusatzschild vor einem Foto (bild/strasse.webp, Gestaltung in seite.css)."""
    k = f'<nav class="crumb" aria-label="Pfad">{pfad}</nav>' if pfad else ""
    s = f'<small class="eye">{klein}</small>' if klein else ""
    z = f'<div class="zz">{inhalt}</div>' if inhalt else ""
    return f'<section class="ph {cls}"><div class="w">{k}<div class="mast tafel"><div class="sign"><h1>{h1}</h1>{s}</div>{z}</div></div></section>'
RUHE = {"de":"Bewegung anhalten|Bewegung starten","en":"Pause motion|Start motion","pl":"Zatrzymaj ruch|Uruchom ruch","ro":"Oprește mișcarea|Pornește mișcarea","sq":"Ndalo lëvizjen|Nis lëvizjen","bs":"Zaustavi kretanje|Pokreni kretanje"}
FILM = json.load(open(os.path.join(SRC, "film.json"), encoding="utf8")); ZUG = json.load(open(os.path.join(SRC, "film", "zug.json"))); ORT_T = json.load(open(os.path.join(SRC, "ort.json"), encoding="utf8"))
def stellen_wort(l, n):
    """„17 offene Stellen“ in der richtigen Mehrzahl"""
    e, z = n % 10, n % 100
    if l == "de": return "offene Stelle" if n == 1 else "offene Stellen"
    if l == "en": return "open job" if n == 1 else "open jobs"
    if l == "pl": return "oferta pracy" if n == 1 else "oferty pracy" if e in (2,3,4) and z not in (12,13,14) else "ofert pracy"
    if l == "ro": return "loc de muncă" if n == 1 else "locuri de muncă" if 0 < z < 20 or n == 0 else "de locuri de muncă"
    if l == "sq": return "vend i lirë pune" if n == 1 else "vende të lira pune"
    return "slobodan posao" if e == 1 and z != 11 else "slobodna posla" if e in (2,3,4) and z not in (12,13,14) else "slobodnih poslova"

def hero(h1, sub, aktion, links, p="", l="de"):
    """Start: Scroll-Film (src/film/kino.js, Entstehung in _quelle/film). Gelbe Fläche mit dem Schriftzug, im O dreht sich ein Lkw-Rad;
    beim Scrollen Flug hindurch, Lkw im Nebel, Autobahn von oben, Tunnel, am Abend das Schild mit dem eingetippten Ort und die drei Schilder.
    Bei Datensparen, langsamem Netz oder reduzierter Bewegung stehen Schriftzug und Schlussbild einfach untereinander."""
    a, b = RUHE[l].split("|"); t = FILM["texte"][l]; n = len(JOBS); o = ORT_T.get(l, ORT_T["de"])
    def zug(k):
        v = ZUG[k]; x, y, r = v["o"]
        return f'<svg class="{k}" viewBox="0 0 {v["b"]} {v["h"]:g}" data-o="{x:g} {y:g} {r:g}" aria-hidden="true"><image href="{p}film/rad.webp" x="{x-r:g}" y="{y-r:g}" width="{2*r:g}" height="{2*r:g}" preserveAspectRatio="none" style="clip-path:circle(50%)"/><path class="s" d="{v["p"]}"/></svg>'
    def bild(q, h, w, hh, w2, h2, alt="", laden="lazy"):
        return f'<picture class="po"><source media="(max-aspect-ratio:999/1000)" srcset="{p}{h}" width="{w2}" height="{h2}"><img src="{p}{q}" width="{w}" height="{hh}" alt="{E(alt)}" loading="{laden}" decoding="async"></picture>'
    return f'''<section class="kino" id="start" data-base="{p}" data-schild="{E("|".join((o["leer"], o["job"], o["nah"])))}"><div class="kb">
<div class="fz fz1"><div class="tf">{bild("film/nebel.webp", "film/nebel-m.webp", 1920, 1080, 1080, 1888, UE.text("Gelber Sattelzug von Fahrerjobs direkt fährt durch den Morgennebel", l), "eager").replace("<img ",'<img fetchpriority="low" ')}</div></div>
<canvas class="k3" aria-hidden="true"></canvas>
<div class="fz fz2" aria-hidden="true"><div class="tf"><img src="{p}film/tunnel.webp" width="864" height="1536" alt="" loading="lazy" decoding="async"></div></div>
<div class="fz fz3"><div class="tf">{bild("bild/abend.webp", "bild/abend-m.webp", 1920, 1080, 1080, 1920, UE.text("Autobahn im Sonnenuntergang", l))}</div>
<div class="as" aria-hidden="true"><img src="{p}film/schild.webp" width="1032" height="1382" alt="" loading="lazy"><i class="pf" style="background-image:url({p}film/schild.webp)"></i><div class="at leer"><b>{E(o["leer"])}</b><span class="l">{E(o["job"])}</span><span class="r">? km</span></div><i class="gl"></i></div></div>
<i class="licht" aria-hidden="true"></i><canvas class="kt" aria-hidden="true"></canvas><i class="korn" aria-hidden="true"></i>
<div class="ktitel"><div class="lw"><h1 class="lk"><span class="nurton">Fahrerjobs direkt</span>{zug("hoch")}{zug("quer")}</h1>
<div class="ku"><p>{E(t["unter"])}</p><a class="btn k" href="#jobs">{E(t["los"])}</a></div></div><p class="roll" aria-hidden="true"><i></i>{E(t["roll"])}</p></div>
<p class="kz z1" data-a=".270" data-e=".372"><b data-zahl="{n}">{n}</b>{E(stellen_wort(l, n))}</p><p class="kz z2" data-a=".565" data-e=".668">{E(t["heim"])}</p><p class="kz z2 z3" data-a=".742" data-e=".806">{E(t["feier"])}</p>
<div class="tx"><h2>{E(t["frage"])}</h2>{ort.ort_feld(l, p)}<p class="wann">{E(h1)}</p><p class="sub">{E(sub)}</p>
{aktion}
<p class="mehr">{links}</p><p class="kih">{E(t["ki"])}</p></div>
<a class="kskip" href="#jobs"><i></i>{E(t["los"])}</a>
<button class="vbtn" type="button" id="hzp" data-an="{E(b)}" data-aus="{E(a)}" aria-label="{E(a)}" title="{E(a)}" hidden></button>
<button class="vbtn hupe" type="button" id="hupe" aria-label="{E(t["hupe"])}" title="{E(t["hupe"])}" hidden><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M2 14.6h11.2c5.9 0 9.7-2.5 12.4-6.8 1.3 5.3 1.3 11.1 0 16.4-2.7-4.3-6.5-6.8-12.4-6.8H2z"/><path d="M7 17v4.6M14 17v4.6M4.5 22h12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M29.4 11.6c1 2.9 1 5.9 0 8.8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button></div></section><div class="weiss" id="weiss"></div>'''

def head(title, desc, path="", extra="", cls=""):
    return f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{SITE}bild/teilen.jpg"><meta name="theme-color" content="{"#FFC21A" if cls == "home" else "#FFFFFF"}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icons/icon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="/icons/favicon-32.png" type="image/png" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<noscript><style>.ortf,.wann,.heim,.con{{display:none!important}}</style></noscript><link rel="preload" href="fonts/dinish.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="style.css?v={VER}"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Fahrerjobs"><meta name="apple-mobile-web-app-status-bar-style" content="default">{extra}</head><body class="{cls}">'''

def lang_wahl(p="", l="de", pfad="index.html"):
    """Sprachumschalter im Kopf. pfad = Seite, die es in jeder Sprache gibt; sonst führt er auf die Startseite."""
    links = "".join(f'<a href="{p}{"" if x == "de" else x + "/"}{pfad}" lang="{x}" hreflang="{x}" data-lang="{x}"{AKT if x == l else ""}>{LNAME[x]}</a>' for x in LANGS)
    return f'<details class="ls"><summary aria-label="{E(i18n.NAV[l]["sprache"])}: {LNAME[l]}">{I_GLOBE}<b>{"BHS" if l == "bs" else l.upper()}</b></summary><div>{links}</div></details>'
AKT = ' aria-current="true"'
def nav(prefix="", l="de", pfad="index.html", heim=False):
    """Kopf mit Menü, in allen Sprachen gleich. prefix = Weg zur Startseite der eigenen Sprache; heim = Startseite: Menüpunkte springen auf der Seite"""
    p = prefix; b = "" if heim else p + "index.html"
    return f'''<header class="nav" id="nav"><div class="w">
<a class="logo" href="{p}index.html" aria-label="Fahrerjobs direkt – Startseite">{LOGO}<span class="wm"><b>FAHRERJOBS</b> <b>DIREKT</b></span></a>{UE.fertig(lang_wahl(wz(p, l), l, pfad))}
<button class="burger" id="burger" aria-label="Menü öffnen" aria-expanded="false" aria-controls="menu"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7h18M3 12h18M3 17h18"/></svg></button>
<nav id="menu" aria-label="Hauptmenü"><a href="{b}#jobs">Jobs</a><a href="{b}#bewerben">Für Fahrer</a>{f'<a href="{p}empfehlen.html">{EMPF["praemie"]} € Prämie</a>' if EMPF["aktiv"] else ""}<a href="{p}arbeitgeber.html">Für Arbeitgeber</a><a href="{p}arbeitgeber.html#preise">Preise</a><a href="{p}werben.html">Werbung</a><a href="{p}news.html">News</a><button class="inst" type="button" data-inst hidden>App laden</button><a class="btn y" href="{p}arbeitgeber.html">Fahrer gesucht?</a></nav>
</div></header>'''

# ---------------- Marken-Icons (Simple Icons, CC0) ----------------
def _brand(n):
    t = open(os.path.join(SRC, "brand", n + ".svg"), encoding="utf8").read()
    return re.search(r'<path d="([^"]+)"', t).group(1)
LI_PATH = "M6.9 8.9H3.6V20h3.3V8.9zM5.2 3.6a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM20.4 13.6c0-3-1.6-4.9-4.3-4.9-1.6 0-2.6.9-3 1.6V8.9H9.9V20h3.3v-5.8c0-1.5.3-3 2.2-3s1.9 1.8 1.9 3.1V20h3.3l-.2-6.4z"
PAY_STYLE = {"visa":("Visa","#1A1F71","#fff","0 8.12 24 7.75"),"mastercard":("Mastercard","#EB001B","#fff","0 4.58 24 14.83"),"applepay":("Apple Pay","#000","#fff","0 4.32 24 15.37"),"klarna":("Klarna","#0B051D","#FFB3C7","-1 1 26 22")}
def pay_badges():
    out = ""
    for k in CFG.get("zahlungsarten", []):
        name, fg, bg, vb = PAY_STYLE[k]
        out += f'<span class="pb" style="background:{bg}" title="{name}" role="img" aria-label="{name}"><svg viewBox="{vb}" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><path fill="{fg}" d="{_brand(k)}"/></svg></span>'
    return out + '<span class="pb pt">Überweisung</span>'
def social_links():
    S = CFG.get("social", {}); out = ""
    for k, lab, path, bg in (("instagram","Instagram",_brand("instagram"),"radial-gradient(circle at 30% 110%,#fdf497 0,#fd5949 45%,#d6249f 60%,#285AEB 95%)"),("facebook","Facebook",_brand("facebook"),"#1877F2"),("linkedin","LinkedIn",LI_PATH,"#0A66C2")):
        if S.get(k): out += f'<a class="so" href="{S[k]}" target="_blank" rel="noopener" aria-label="{lab}" style="background:{bg}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="{path}"/></svg></a>'
    return out
def wa_fab(l="de"):
    return f'<a class="wa-fab" href="{WA}?text=' + urllib.parse.quote("Hallo, ich habe eine Frage zu Fahrerjobs direkt." if l == "de" else i18n.FUSS[l]["wa"]) + f'" target="_blank" rel="noopener" aria-label="WhatsApp: {TEL}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="{_brand("whatsapp")}"/></svg></a>'

def foot_js(p): return f'''
<script>window.SWP="{p}";window.SEITEN_L=1;window.FJ_TIKTOK={json.dumps(CFG.get("tracking",{}).get("tiktok_pixel",""))};window.FJ_GADS={json.dumps(CFG.get("tracking",{}).get("google_ads",""))};window.FJ_GADS_CONV={json.dumps(CFG.get("tracking",{}).get("google_ads_conversion",""))};</script><script src="{p}app.js?v={VER}"></script></body></html>'''
def foot(p="", l="de", pfad="index.html"):
    """Seitenfuß, in allen Sprachen gleich. p = Weg zur Startseite der eigenen Sprache"""
    y = datetime.date.today().year; w = wz(p, l)
    return f'''<footer><div class="w"><div><a class="logo" href="{p}index.html">{LOGO}<span class="wm"><b>FAHRERJOBS</b> <b>DIREKT</b></span></a>
<p style="max-width:420px">Das Stellenportal nur für Fahrer – LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran. Ein Angebot von PS Personalvermittlung, Sulzfeld.</p>
<p>© {y} PS Personalvermittlung · Inhaber Kemalj Sait</p></div>
<div><nav aria-label="Alle Seiten"><a href="{p}index.html#jobs">Jobs</a><a href="{p}lkw-fahrer-jobs.html">LKW-Fahrer Jobs</a><a href="{p}busfahrer-jobs.html">Busfahrer Jobs</a><a href="{p}zustellfahrer-jobs.html">Zustellfahrer Jobs</a>{f'<a href="{p}empfehlen.html">Fahrer empfehlen</a>' if EMPF["aktiv"] else ""}<a href="{p}arbeitgeber.html">Arbeitgeber</a><a href="{p}schild.html">Ortsschild-Generator</a><a href="{p}impressum.html">Impressum</a><a href="{p}datenschutz.html">Datenschutz</a><a href="{p}werben.html">Werbung schalten</a><a href="{p}agb.html">AGB</a><a href="{p}zahlung.html">Zahlung &amp; Erstattung</a><a href="{p}visum/index.html">Visum-Lotse</a><a href="https://www.ps-personalvermittlung.de/">PS Personalvermittlung</a><a href="{p}kontakt.html">Kontakt</a><button type="button" class="lnk" data-cookie>Cookie-Einstellungen</button></nav>
<p><a href="tel:{TEL.replace(' ','')}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a> · <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></p><div class="soc">{social_links()}</div>{UE.fertig('<p class="lng">' + " · ".join(f'<a href="{w}{"" if x=="de" else x+"/"}{pfad}" hreflang="{x}" lang="{x}">{LNAME[x]}</a>' for x in LANGS) + "</p>")}</div></div>
<div class="w pays"><span class="pl">Sicher bezahlen</span>{pay_badges()}<span class="pl">Für Fahrer immer kostenlos.</span></div>{UE.fertig(wa_fab(l))}</footer>
<div class="ios" id="iosHint" hidden role="dialog" aria-label="App installieren"><div><b>App auf den Home-Bildschirm</b><p>Tippe unten auf <span class="sh" aria-label="Teilen">⬆︎</span> <b>Teilen</b> und dann auf <b>„Zum Home-Bildschirm“</b>.</p><button type="button" class="btn y" id="iosOk">Verstanden</button></div></div>''' + UE.fertig(foot_js(w))

# ---------------- Bewerbungsformular (mehrsprachig) ----------------
EU = ["Belgien","Bulgarien","Dänemark","Deutschland","Estland","Finnland","Frankreich","Griechenland","Irland","Italien","Kroatien","Lettland","Litauen","Luxemburg","Malta","Niederlande","Österreich","Polen","Portugal","Rumänien","Schweden","Slowakei","Slowenien","Spanien","Tschechien","Ungarn","Zypern"]
WB = ["Albanien","Bosnien und Herzegowina","Kosovo","Montenegro","Nordmazedonien","Serbien"]
def opts(lst): return "".join(f'<option value="{c}" data-c="{i18n.LAND[c]}">{c}</option>' for c in lst)
COUNTRY_SELECT = f'<option value="">–</option><optgroup label="EU" data-o="EU">{opts(EU)}</optgroup><optgroup label="Westbalkan" data-o="Westbalkan">{opts(WB)}</optgroup><optgroup label="Weitere" data-o="Weitere">{opts(["Vereinigtes Königreich"])}</optgroup><option value="anderes" data-o="Anderes Land">Anderes Land</option>'
def wahl(*w): return '<option value="">–</option>' + "".join(f'<option value="{x}" data-o="{x}">{x}</option>' if x in i18n.OPT["en"] else f'<option>{x}</option>' for x in w)

APPLY = f'''<form class="f" id="apply" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data" novalidate>
<div class="langs" role="group" aria-label="Sprache">
<button type="button" data-l="de" aria-pressed="true">Deutsch</button><button type="button" data-l="en" aria-pressed="false">English</button><button type="button" data-l="pl" aria-pressed="false">Polski</button><button type="button" data-l="ro" aria-pressed="false">Română</button><button type="button" data-l="sq" aria-pressed="false">Shqip</button><button type="button" data-l="bs" aria-pressed="false">BHS / Srpski</button></div>
<input type="hidden" name="_subject" value="Neue Bewerbung (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<input type="hidden" name="Quelle" value="fahrerjobs-direkt.de"><input type="hidden" name="Sprache" value="DE"><input type="hidden" name="Job" value="Initiativ">
<label><span data-t="name">Vor- und Nachname *</span><input name="Name" autocomplete="name" required></label>
<div class="r2"><label><span data-t="tel">Telefon / WhatsApp *</span><input name="Telefon" type="tel" inputmode="tel" autocomplete="tel" placeholder="+49 …" required></label>
<label><span data-t="mail">E-Mail (optional)</span><input name="email" type="email" autocomplete="email"></label></div>
<div><span class="fl" data-t="lic">Führerschein &amp; Nachweise</span><div class="ck">
{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">' + (f'<span data-o="{k}">{k}</span>' if k in i18n.OPT["en"] else k) + "</label>" for k in ["B","C1","C","CE","D","DE","Code 95","ADR","Fahrerkarte","P-Schein","Staplerschein","Kranschein","Baumaschinen"])}</div></div>
<div class="r2"><label><span data-t="exp">Berufserfahrung als Fahrer</span><select name="Erfahrung">{wahl("unter 1 Jahr","1–3 Jahre","3–10 Jahre","über 10 Jahre")}</select></label>
<label><span data-t="de">Deutschkenntnisse</span><select name="Deutsch">{wahl("keine","A1","A2","B1","B2 oder besser")}</select></label></div>
<div class="r2"><label><span data-t="live">Ich wohne in *</span><select name="Wohnland" required>{COUNTRY_SELECT}</select></label>
<label><span data-t="nat">Staatsangehörigkeit *</span><select name="Staatsangehoerigkeit" required>{COUNTRY_SELECT}</select></label></div>
<p class="note" id="geo" hidden data-t="geo">Wir vermitteln aktuell nur Fahrer mit Wohnsitz oder Staatsangehörigkeit in der EU, im Westbalkan oder im Vereinigten Königreich.</p>
<label><span data-t="tour">Wunsch</span><select name="Wunsch">{wahl("Nahverkehr – jeden Abend zu Hause","Fernverkehr","Linienbus / Reisebus","Zustellung / Kurier","Staplerfahrer","Taxifahrer","Krankentransport","Baggerfahrer","Kranfahrer","Egal – Hauptsache guter Job")}</select></label>
<div class="r2"><label class="file"><span data-t="cv">Lebenslauf (optional)</span><input type="file" name="Lebenslauf" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png,.heic"></label>
<label class="file"><span data-t="lf">Führerschein-Foto (optional)</span><input type="file" name="Fuehrerschein_Foto" accept=".pdf,.jpg,.jpeg,.png,.heic"></label></div>
<label class="cons"><input type="checkbox" name="JobAlarm" value="JA"><span data-t="alarm">Ja, schickt mir neue passende Jobs per WhatsApp (Job-Alarm, jederzeit abbestellbar).</span></label>
<label class="cons"><input type="checkbox" name="Einwilligung" value="JA" required><span data-t="cons">Ich bin einverstanden, dass PS Personalvermittlung meine Angaben speichert, mir passende Fahrerjobs vorschlägt und ein anonymisiertes Profil (ohne Name, Kontaktdaten und Foto) an Arbeitgeber zeigt. Meine Kontaktdaten gibt es erst nach meinem OK. Kostenlos für mich. Widerruf jederzeit per Nachricht. Details: Datenschutz.</span></label>
<button class="btn y" type="submit" data-t="send">Bewerbung abschicken</button>
<p class="note" data-t="free">100 % kostenlos für Fahrer. Kein Konto, kein Passwort.</p></form>'''

I18N = {
 "en":{"alarm":"Yes, send me new matching jobs via WhatsApp (job alert, cancel any time).","name":"First and last name *","tel":"Phone / WhatsApp *","mail":"Email (optional)","lic":"Licence & documents","exp":"Experience as a driver","de":"German level","live":"I live in *","nat":"Nationality *","geo":"We currently only place drivers who live in or are citizens of the EU, the UK or the Western Balkans.","tour":"Preference","cv":"CV (optional)","lf":"Photo of driving licence (optional)","cons":"I agree that PS Personalvermittlung stores my data, suggests suitable driver jobs and shows an anonymous profile (no name, contact details or photo) to employers. My contact details are only shared after my OK. Free for me. I can withdraw at any time.","send":"Send application","free":"100 % free for drivers. No account, no password."},
 "pl":{"alarm":"Tak, wysyłajcie mi nowe pasujące oferty przez WhatsApp (można zrezygnować w każdej chwili).","name":"Imię i nazwisko *","tel":"Telefon / WhatsApp *","mail":"E-mail (opcjonalnie)","lic":"Prawo jazdy i dokumenty","exp":"Doświadczenie jako kierowca","de":"Znajomość niemieckiego","live":"Mieszkam w *","nat":"Obywatelstwo *","geo":"Obecnie pośredniczymy w zatrudnieniu tylko kierowców z UE, Wielkiej Brytanii lub Bałkanów Zachodnich.","tour":"Preferencje","cv":"CV (opcjonalnie)","lf":"Zdjęcie prawa jazdy (opcjonalnie)","cons":"Zgadzam się, aby PS Personalvermittlung przechowywała moje dane, proponowała mi oferty i pokazywała pracodawcom anonimowy profil (bez imienia, kontaktu i zdjęcia). Dane kontaktowe tylko za moją zgodą. Bezpłatnie. Mogę w każdej chwili odwołać zgodę.","send":"Wyślij zgłoszenie","free":"100 % za darmo dla kierowców. Bez konta i hasła."},
 "ro":{"alarm":"Da, trimiteți-mi joburi noi potrivite pe WhatsApp (mă pot dezabona oricând).","name":"Nume și prenume *","tel":"Telefon / WhatsApp *","mail":"E-mail (opțional)","lic":"Permis și documente","exp":"Experiență ca șofer","de":"Nivel de germană","live":"Locuiesc în *","nat":"Cetățenie *","geo":"Momentan plasăm doar șoferi din UE, din Regatul Unit sau din Balcanii de Vest.","tour":"Preferință","cv":"CV (opțional)","lf":"Fotografie permis (opțional)","cons":"Sunt de acord ca PS Personalvermittlung să-mi păstreze datele, să-mi propună locuri de muncă și să arate angajatorilor un profil anonim (fără nume, contact și fotografie). Datele de contact doar cu acordul meu. Gratuit. Pot retrage acordul oricând.","send":"Trimite candidatura","free":"100 % gratuit pentru șoferi. Fără cont, fără parolă."},
 "sq":{"alarm":"Po, më dërgoni punë të reja të përshtatshme në WhatsApp (mund të çregjistrohem kur të dua).","name":"Emri dhe mbiemri *","tel":"Telefon / WhatsApp *","mail":"E-mail (opsionale)","lic":"Patenta dhe dokumentet","exp":"Përvoja si shofer","de":"Niveli i gjermanishtes","live":"Jetoj në *","nat":"Shtetësia *","geo":"Aktualisht ndërmjetësojmë vetëm shoferë nga BE, Mbretëria e Bashkuar ose Ballkani Perëndimor.","tour":"Dëshira","cv":"CV (opsionale)","lf":"Foto e patentës (opsionale)","cons":"Pajtohem që PS Personalvermittlung të ruajë të dhënat e mia, të më propozojë punë dhe t'u tregojë punëdhënësve një profil anonim (pa emër, kontakt dhe foto). Kontakti vetëm me miratimin tim. Falas. Mund ta tërheq pëlqimin në çdo kohë.","send":"Dërgo aplikimin","free":"100 % falas për shoferët. Pa llogari, pa fjalëkalim."},
 "bs":{"alarm":"Da, šaljite mi nove odgovarajuće poslove preko WhatsAppa (odjava bilo kada).","name":"Ime i prezime *","tel":"Telefon / WhatsApp *","mail":"E-mail (opciono)","lic":"Vozačka dozvola i dokumenti","exp":"Iskustvo kao vozač","de":"Znanje njemačkog","live":"Živim u *","nat":"Državljanstvo *","geo":"Trenutno posredujemo samo vozačima iz EU, Ujedinjenog Kraljevstva ili Zapadnog Balkana.","tour":"Želja","cv":"Biografija (opciono)","lf":"Fotografija vozačke (opciono)","cons":"Slažem se da PS Personalvermittlung čuva moje podatke, predlaže mi poslove i poslodavcima prikazuje anonimni profil (bez imena, kontakta i slike). Kontakt samo uz moju saglasnost. Besplatno. Saglasnost mogu povući bilo kada.","send":"Pošalji prijavu","free":"100 % besplatno za vozače. Bez naloga i lozinke."}}

I18N["de"] = {k: html.unescape(re.sub(r"<[^>]+>", "", v)) for k, v in re.findall(r'data-t="(\w+)">(.*?)</(?:span|button|p)>', APPLY)}
def apply_form(l="de"):
    """Formular in Sprache l. Gesendet werden immer die deutschen Werte (value), damit die Bewerbungen lesbar bleiben."""
    if l == "de": return APPLY
    h = re.sub(r'(data-t="(\w+)">)(.*?)(</(?:span|button|p)>)', lambda m: m.group(1) + E(I18N[l].get(m.group(2), html.unescape(m.group(3)))) + m.group(4), APPLY)
    O = i18n.OPT[l]
    h = re.sub(r'<optgroup label="([^"]*)" data-o="([^"]*)">', lambda m: f'<optgroup label="{E(O.get(m.group(2), m.group(1)))}" data-o="{m.group(2)}">', h)
    h = re.sub(r'(data-o="([^"]*)">)([^<]*)(<)', lambda m: m.group(1) + E(O.get(html.unescape(m.group(2)), html.unescape(m.group(3)))) + m.group(4), h)
    h = re.sub(r'(<option value="([^"]*)" data-c="\w+">)([^<]*)', lambda m: m.group(1) + E(O.get(m.group(2), LAND_L.get(l, {}).get(m.group(2), m.group(3)))), h)
    h = h.replace('data-l="de" aria-pressed="true"', 'data-l="de" aria-pressed="false"').replace(f'data-l="{l}" aria-pressed="false"', f'data-l="{l}" aria-pressed="true"').replace('name="Sprache" value="DE"', f'name="Sprache" value="{l.upper()}"')
    return h.replace('aria-label="Sprache"', f'aria-label="{E(i18n.NAV[l]["sprache"])}"')
def formular_js(): return f"window.I18N={json.dumps(I18N,ensure_ascii=False)};window.OPT={json.dumps(i18n.OPT,ensure_ascii=False)};window.FW={json.dumps(i18n.FW,ensure_ascii=False)};"
HINWEIS_JS = f"window.HINWEIS={json.dumps(i18n.HINWEIS,ensure_ascii=False)};"

# ---------------- Startseite ----------------
def org_ld():
    S = CFG.get("social", {})
    org = {"@context":"https://schema.org","@graph":[
      {"@type":"Organization","@id":SITE+"#org","name":"Fahrerjobs direkt","alternateName":"TACHOJOBS","url":SITE,
       "logo":{"@type":"ImageObject","url":SITE+"icons/icon-512.png","width":512,"height":512},
       "parentOrganization":{"@type":"Organization","name":"PS Personalvermittlung","url":"https://www.ps-personalvermittlung.de/"},
       "contactPoint":{"@type":"ContactPoint","telephone":TEL.replace(" ",""),"email":MAIL,"contactType":"customer service","availableLanguage":["de","en","pl","ro","sq","bs"]},
       "sameAs":[v for v in S.values() if v]},
      {"@type":"WebSite","@id":SITE+"#web","name":"Fahrerjobs direkt","url":SITE,"publisher":{"@id":SITE+"#org"},"inLanguage":"de"}]}
    return '<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + '</script>'

LAND_L = json.load(open(f"{SRC}/laender.json", encoding="utf8"))  # Ländernamen auf Englisch, Polnisch, Rumänisch (die anderen stehen in i18n.OPT)
def szene(name, alt="", schleife=False):
    """Kurze Filmszene über die ganze Breite (Entstehung in _quelle/film). Das Bild ist das erste Filmbild; der Film lädt erst kurz
    bevor man hinkommt (app.js) und gar nicht bei Datensparen oder reduzierter Bewegung."""
    a, b = RUHE["de"].split("|")
    return f'''<div class="szene"><picture><source media="(max-aspect-ratio:1/1)" srcset="bild/{name}-m.webp" width="640" height="880"><img src="bild/{name}.webp" width="1280" height="640" alt="{E(alt)}" loading="lazy"></picture><video muted playsinline{" loop" if schleife else ""} preload="none" disablepictureinpicture tabindex="-1" aria-hidden="true" data-quer="bild/{name}.mp4" data-hoch="bild/{name}-m.mp4"></video><button class="vbtn" type="button" data-an="{b}" data-aus="{a}" aria-label="{a}" title="{a}" hidden></button></div>'''

WORT_N = {"en":"Jobs","pl":"Oferty","ro":"Oferte","sq":"Oferta","bs":"Oglasi"}  # „Oferty: 4“ statt „4 oferty“: passt zu jeder Zahl
def zahl_stellen(k, n, l): return f'<i data-n="{k}">{n}</i> Stellen' if l == "de" else UE.fertig(f'{WORT_N[l]}: <i data-n="{k}">{n}</i>')
def index(l="de"):
    """Startseite. Steht hier auf Deutsch; für die anderen Sprachen übersetzt seite() jeden Text (src/texte.json)."""
    p = CFG["preise"]; n = len(JOBS); w = wz("", l); d = lambda h: UE.um(h, l, "index.html"); t = lambda x: UE.text(x, l, "index.html"); LS_ = lbl(l)
    kc = {k: sum(1 for j in JOBS if j["kategorie"]==k) for k,_,_ in KATS}
    ht = sum(1 for j in JOBS if heim_stufe(j) == "t"); hw = sum(1 for j in JOBS if heim_stufe(j))
    schilder = f'''<div class="heim" id="heim" role="group" aria-label="Wann willst du zu Hause sein?"><button type="button" class="sign" data-h="t" data-los><b>Jeden Abend</b><small>{zahl_stellen("t", ht, l)}</small></button><button type="button" class="sign" data-h="w" data-los><b>Am Wochenende</b><small>{zahl_stellen("w", hw, l)}</small></button><button type="button" class="sign" data-h="" data-los><b>Ist mir egal</b><small>{zahl_stellen("", n, l)}</small></button></div>'''
    titel, besch = ("Fahrerjobs direkt – LKW-, Bus-, Taxi-, Stapler- und Kranfahrer-Jobs | Nur Fahrer", "Das Jobportal nur für Fahrer: LKW CE, Bus D, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran. Bewerben in 60 Sekunden per Handy – kostenlos, ohne Konto. Für Arbeitgeber: LKW-Fahrer direkt vermittelt, 0 € bis zum Arbeitsantritt.") if l == "de" else (LP[l]["title"], LP[l]["desc"])
    kopf = head(titel, besch, "", hreflang() + org_ld(), "home")
    if l != "de": kopf = re.sub(r"<title>.*?</title>|<meta (?:name=\"description\"|property=\"og:(?:title|description)\")[^>]*>", lambda m: UE.fertig(m.group(0)), kopf)  # eigener Titel je Sprache
    return kopf + nav("", l, heim=True) + f'''
<main>
{UE.fertig(hero(t("Wann willst du zu Hause sein?"), t("Das Jobportal nur für Fahrer. Lohn, Tour und Heimkehr siehst du vor der Bewerbung. Fehlt eine Angabe, steht es dran."), d(schilder), d('<a href="#jobs">Zur Stellenliste</a><a href="#alarm">Jobalarm per WhatsApp</a>'), w, l))}

<section id="jobs" class="s-jobs"><div class="w">
<div class="sh"><h2>Aktuelle Stellen</h2></div>
<div class="con" role="search" id="suche">
{UE.fertig(ort.ort_feld(l, w, "ortl", True))}
<span class="fl" id="lh">Zu Hause</span><div class="seg" role="group" aria-labelledby="lh"><button type="button" data-h="t" aria-pressed="false">Jeden Abend <i data-n="t">{ht}</i></button><button type="button" data-h="w" aria-pressed="false">Am Wochenende <i data-n="w">{hw}</i></button><button type="button" data-h="" aria-pressed="true">Egal <i data-n="">{n}</i></button></div>
<details class="fil" id="fil" open><summary>Führerschein, Ort und Lohn</summary><div class="g">
<div><span class="fl" id="ll">Dein Führerschein / Schein</span><div class="chips" id="licChips" role="group" aria-labelledby="ll">{"".join(f'<button class="chip" type="button" aria-pressed="false" data-lic="{k}">{k}</button>' for k in ["B","C1","C","CE","D","DE","ADR","Code 95"])}</div></div>
<div><label class="fl" for="q">Einsatzort oder Stichwort</label><input class="search" id="q" type="search" placeholder="z. B. Hannover, Berlin, Polen, Container"></div>
{f"""<div><span class="fl" id="lk">Berufsgruppe</span><div class="seg" id="cat" role="group" aria-labelledby="lk"><button type="button" aria-pressed="true" data-c="">Alle <i data-z>{n}</i></button>{"".join(f'<button type="button" aria-pressed="false" data-c="{k}">{E(kt)} <i data-z>{kc[k]}</i></button>' for k,kt,_ in KATS if kc[k])}</div></div>""" if sum(1 for k in kc if kc[k]) > 1 else ""}
<label class="tog zt"><input type="checkbox" id="lohn"> Nur Stellen mit Lohnangabe</label>
</div></details></div>
<div class="sbar" id="sbar" hidden><p id="smsg" role="status"></p><button type="button" class="btn o" id="ssave">Suche merken</button></div>
<div class="jobs" id="joblist">{UE.fertig(job_list(JOBS, w, l, ""))}</div>
</div></section>

{partner_block()}

<section><div class="w zwei">
<h2>Ein Portal nur für Leute, die fahren</h2>
<ul class="li">
<li><h3>Keine Bürojobs</h3><p>Nur Stellen, bei denen du fährst oder eine Maschine bedienst: LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran.</p></li>
<li><h3>Fakten vor der Bewerbung</h3><p>Führerschein, Tour und Fahrzeug stehen auf jeder Stelle, Lohn und Heimkehr auf den meisten. Mit dem Filter siehst du nur Stellen mit Lohnangabe.</p></li>
<li><h3>In 60 Sekunden beworben</h3><p>Name, Nummer, Führerschein, fertig. Kein Konto, kein Lebenslauf nötig. Stellen und Formular gibt es in 6 Sprachen.</p></li>
<li><h3>Kostenlos für Fahrer</h3><p>Bewerbung, Beratung und Vermittlung kosten dich nichts.</p></li>
</ul></div></section>

<section class="ausgang">{szene("heim", "", True)}<div class="w"><div class="aus"><h2>Nächster Halt: dein neuer Job</h2><p class="lead">Sag uns, was du fahren darfst und wann du zu Hause sein willst. Den Rest machen wir.</p><p class="ctas"><a class="btn y" href="#bewerben">Jetzt bewerben</a><a class="btn o" href="#jobs">Stellen ansehen</a></p></div>
<div class="oa"><div class="sign" role="img" aria-label="Ortsausgangsschild: Neuer Job, Alter Job durchgestrichen"><span><b>Neuer Job</b><small>60 Sekunden</small></span><span><b>Alter Job</b></span></div></div></div></section>

<section id="bewerben" class="himmel"><div class="w ap">
<div><h2>Bewirb dich in 60 Sekunden</h2>
<p class="lead">Füll das Formular aus. Wir melden uns per WhatsApp oder Telefon und zeigen dir passende Stellen. Dein Name und deine Nummer gehen nur mit deinem OK an einen Arbeitgeber.</p>
<p><a class="btn o" href="{E(wa_text(t("Hallo, ich bin Fahrer und suche einen Job.")))}" target="_blank" rel="noopener">Lieber direkt per WhatsApp</a></p>
<p class="note">Aktuell für Fahrer mit Wohnsitz oder Staatsangehörigkeit in der EU, im Vereinigten Königreich oder im Westbalkan (Albanien, Bosnien und Herzegowina, Kosovo, Montenegro, Nordmazedonien, Serbien).</p>
<div class="tacho" id="tacho" aria-hidden="true"></div></div>
{UE.fertig(apply_form(l))}
</div></section>

<section><div class="w prof">
<div><h2>Dein Profil bleibt anonym, bis du Ja sagst</h2>
<p class="lead">Nach deiner Bewerbung sehen Arbeitgeber nur Führerschein, Erfahrung, Sprachen, Verfügbarkeit und Wunschregion. Name, Telefonnummer, Foto und Lebenslauf bleiben bei uns, bis du einem Arbeitgeber zustimmst.</p>
<p class="ctas"><a class="btn y" href="#bewerben">Profil in 60 Sekunden anlegen</a></p></div>
<figure class="pcard" id="pcard" aria-label="Beispiel eines anonymen Fahrerprofils"><figcaption>Beispiel, keine echte Person</figcaption>
<div class="pc-h"><span class="pc-av" aria-hidden="true"></span><div><b>LKW-Fahrer CE</b><span class="red" role="img" aria-label="Name verborgen"></span></div><span class="pc-ok">Code 95</span></div>
<dl><div><dt>Führerschein</dt><dd>CE, Code 95, Fahrerkarte</dd></div><div><dt>Erfahrung</dt><dd>3–10 Jahre</dd></div><div><dt>Sprachen</dt><dd>Deutsch A2, Englisch</dd></div><div><dt>Verfügbar</dt><dd>ab sofort</dd></div><div><dt>Wunschregion</dt><dd>Nahverkehr, Raum Stuttgart</dd></div><div><dt>Kontakt</dt><dd><span class="red"></span> erst nach deinem OK</dd></div></dl>
</figure></div></section>

{jobalarm_block(l)}

<section id="app"><div class="w app2">
<div><h2>Leg dir die Stellen auf den Startbildschirm</h2>
<p class="lead">Fahrerjobs direkt läuft wie eine App: mit einem Tipp öffnen, Stellen ansehen und bewerben. Keine Anmeldung, kein App-Store.</p>
<div class="instx"><button class="btn y" type="button" data-inst hidden>App installieren</button>
<div class="how"><div><b>iPhone (Safari)</b><span>Unten auf „Teilen“ tippen, dann „Zum Home-Bildschirm“.</span></div><div><b>Android (Chrome)</b><span>Menü oben rechts öffnen, dann „App installieren“ oder „Zum Startbildschirm“.</span></div></div></div></div>
<div class="phone" aria-hidden="true"><img src="bild/app.webp" width="560" height="1182" alt="" loading="lazy"></div>
</div></section>

{empfehlen_band()}
<section class="himmel"><div class="w">
<div class="sh"><h2>Was sich für Fahrer ändert</h2><p class="note">Maut, Führerschein, Visum und Arbeitsmarkt, kurz erklärt mit Quelle.</p></div>
<div class="news">{news_cards(NEWS[:3])}</div>
<p class="ctas"><a class="btn o" href="news.html">Alle Meldungen</a></p></div></section>

{visum_teaser()}

<section class="s-ag ms">{szene("vorbei", "Gelber Sattelzug mit der Aufschrift Fahrerjobs direkt fährt in der Abendsonne auf der Autobahn vorbei")}
<div class="w"><div class="agk"><h2>Sie suchen Fahrer?<br>Hier fahren sie vorbei.</h2>
<div><p class="lead">Wir vermitteln LKW-Fahrer direkt. Heute zahlen Sie 0&nbsp;€, das Honorar erst, wenn der Fahrer bei Ihnen anfängt. Oder Sie inserieren selbst, ab {p["start"]["preis"]}&nbsp;€.</p>
<p class="ctas"><a class="btn y" href="arbeitgeber.html#fahrer-anfragen">Fahrer anfragen</a></p></div></div>
{ps_aktion()}
<div class="kurzpreise">{"".join(f'<a href="arbeitgeber.html?paket={k}#anzeige"><b{"" if k == "abo" else " translate=\"no\""}>{E(p[k]["name"])}</b><span>{E(p[k]["kurz"])}</span><strong>{p[k]["preis"]} €{" im Monat" if k == "abo" else ""}</strong></a>' for k in ("start","plus","premium","abo"))}</div>
<p class="vat">{E(CFG["preishinweis"])} <a href="arbeitgeber.html#preise">Alle Leistungen vergleichen</a></p>
{schild_teaser()}
<div class="wteaser"><div><h3>Werbung schalten</h3><p>Krankenkasse, Versicherung, Fahrschule oder Werkstatt? Erreichen Sie Berufskraftfahrer genau dort, wo sie nach Jobs suchen.</p></div><a class="btn o" href="werben.html">Werbeplatz buchen</a></div>
</div></section>

<section><div class="w zwei"><h2>Häufige Fragen</h2>
<div class="faq">
<details><summary>Kostet mich als Fahrer etwas?</summary><p>Nein. Für Fahrer ist alles kostenlos – Bewerbung, Beratung und Vermittlung.</p></details>
<details><summary>Wer sieht meine Daten?</summary><p>Arbeitgeber sehen nur ein anonymes Profil: Führerschein, Erfahrung, Sprachen, Region. Name und Telefonnummer gibt es erst, wenn du zustimmst.</p></details>
<details><summary>Wie funktioniert der WhatsApp-Jobalarm?</summary><p>Du trägst deine Nummer und deine Wünsche ein. Geht eine neue passende Stelle online, bekommst du eine WhatsApp-Nachricht. Mit „STOP“ meldest du dich jederzeit ab.</p></details>
<details><summary>Gibt es eine App?</summary><p>Ja. Du kannst Fahrerjobs direkt über den Browser auf deinen Startbildschirm legen und wie eine App nutzen – ohne App-Store.</p></details>
<details><summary>Welche Fahrerjobs gibt es?</summary><p>LKW (C, CE), Bus (D, DE), Zustellung und Transporter (B), Taxi und Krankentransport (P-Schein), Stapler, Bagger und Kran. Neue Berufsgruppen zeigen wir, sobald dort Stellen online sind.</p></details>
<details><summary>Ich komme aus dem Westbalkan oder aus Großbritannien – geht das?</summary><p>Ja. Wir vermitteln Fahrer aus der EU, dem Westbalkan und Großbritannien und helfen bei Visum, Anerkennung des Führerscheins und Code 95.</p></details>
<details><summary>Wie schnell ist eine Anzeige online?</summary><p>Nach der Zahlung prüfen wir die Anzeige kurz und schalten sie in der Regel am selben Werktag frei.</p></details>
</div></div></section>

<section id="kontakt" style="padding-top:0"><div class="w"><h2>Ihr direkter Ansprechpartner</h2>
<img class="breit" src="logos/kemalj-fahrerjobs-direkt.jpg" srcset="logos/kemalj-fahrerjobs-direkt-836.jpg 836w, logos/kemalj-fahrerjobs-direkt.jpg 1672w" sizes="(max-width: 1200px) 100vw, 1200px" width="1672" height="941" loading="lazy" alt="Kemalj Sait, Inhaber von PS Personalvermittlung und Fahrerjobs direkt – Ihr nächster Job beginnt hier." style="margin-top:26px">
<p style="margin-top:22px"><b>Kemalj Sait</b>, Inhaber PS Personalvermittlung und Fahrerjobs direkt<br><a href="tel:{TEL.replace(' ','')}">{TEL}</a>, <a href="mailto:{MAIL}">{MAIL}</a></p>
<p class="acts"><a class="btn wa" href="{WA}" target="_blank" rel="noopener">Per WhatsApp schreiben</a><a class="btn o" href="kontakt.html">Alle Kontaktwege</a></p></div></section>
</main>
''' + UE.fertig(f'''<script>window.JOBS={json.dumps(jobs_js(l),ensure_ascii=False)};{formular_js()}{HINWEIS_JS if l == "de" else ""}window.LBL={json.dumps(LS_,ensure_ascii=False)};window.JOBBASE="{w}";window.STB="";window.ADS={json.dumps([UE.um(x, l, "index.html") for x in wp_ads("liste")],ensure_ascii=False)};</script>''') + foot("", l)

def spot_card():
    if not WERBUNG_AKTIV: return ""
    w = CFG["werbung"]
    return f'''<div class="abo spot"><div class="abo-l"><h3>Als Top-Arbeitgeber sichtbar</h3><p class="lead">{E(w["kurz"])}</p></div>
<div class="abo-r"><span class="nm">{w["name"]}</span><div class="pz"><b>{w["preis"]} €</b><s>{w["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in w["features"])}</ul><a class="btn y" href="arbeitgeber.html?paket=werbung#anzeige">Spotlight buchen</a></div></div>'''

def partner_block(p=""):
    if not (WERBUNG_AKTIV and PARTNER): return ""
    cards = "".join(f'''<a class="pt" href="{E(x["link"])}" target="_blank" rel="noopener sponsored"><span class="ad">Anzeige</span><div class="pt-i" style="background-image:url('{E(x["bild"])}')"></div><div class="pt-b"><img src="{E(x["logo"])}" alt="{E(x["name"])}"><b>{E(x["name"])}</b><p>{E(x["text"])}</p><span class="go">Zu den Stellen</span></div></a>''' for x in PARTNER[:3])
    return f'<section style="padding-top:0"><div class="w"><h2>Top-Arbeitgeber</h2><div class="pts">{cards}</div></div></section>'

# ---------------- Werbepartner (Krankenkassen, Versicherungen, Fahrschulen …) ----------------
def _wp_card(x, p=""):
    logo = x.get("logo","")
    if logo and not logo.startswith("http"): logo = p + logo
    img = f'<img src="{E(logo)}" alt="" loading="lazy">' if logo else ""
    return f'<a class="adx" href="{E(x["link"])}" target="_blank" rel="noopener sponsored"><span class="ad">Anzeige</span><div class="hd">{img}<b>{E(x["name"])}</b></div><p>{E(x["text"])}</p><span class="go">{E(x.get("cta","Mehr erfahren"))}</span></a>'
def _wp_house(p=""):
    ab = min(int(k["preis"]) for k in WP["pakete"])
    return f'<a class="adx house" href="{p}werben.html"><span class="ad">Werbefläche frei</span><div class="hd"><b>Ihre Werbung hier</b></div><p>Krankenkasse, Versicherung, Fahrschule oder Werkstatt? Erreichen Sie Berufskraftfahrer genau dort, wo sie nach Jobs suchen – in 6 Sprachen, ab {ab} € im Monat.</p><span class="go">Werbepartner werden</span></a>'
def _ps_card(p="", l="de"):
    """Eigenwerbung PS Personalvermittlung (originales Logo). """
    return f'<a class="adx ps" href="https://www.ps-personalvermittlung.de/" target="_blank" rel="noopener"><span class="ad">Anzeige</span><img class="pslogo" src="{p}logos/ps-personalvermittlung.webp" alt="PS Personalvermittlung – Wir bringen zusammen, was zusammenpasst" loading="lazy" width="1020" height="240"><div class="hd"><b>Personal gesucht?</b></div><p>Wir vermitteln Fahrer und Fachkräfte direkt an Arbeitgeber – deutschlandweit, auch aus der EU und dem Westbalkan. Keine Zeitarbeit.</p><span class="go">Mehr erfahren</span></a>'
def wp_ads(slot, p="", lang="de"):
    """Liste der Anzeigen-HTML für eine Fläche. slot: liste | stelle | news"""
    if not WP.get("aktiv"): return []
    ads = [x for x in WPL if slot == "liste" and (lang == "de" or x.get("paket") == "premium") or slot != "liste" and x.get("paket") == "premium"]
    # Bezahlte Werbepartner, sonst „Ihre Werbung hier“; Eigenwerbung PS immer dabei. Fahrer-Pool-Aktion nur im Arbeitgeberbereich.
    if ads: return [_wp_card(x, p) for x in ads] + [_ps_card(p, lang)]
    return [_wp_house(p), _ps_card(p)]
def wp_one(slot, p="", n=0, lang="de"):
    a = wp_ads(slot, p, lang); return a[n % len(a)] if a else ""

def werben(l="de"):
    pk = WP["pakete"]
    cards = "".join(f'''<div class="pk{' hot' if k["key"]=="premium" else ''}">{'<span class="ribbon">Mehr Reichweite</span>' if k["key"]=="premium" else ''}<span class="nm">{E(k["name"])}</span><p class="d">{E(k["kurz"])}</p>
<div class="pz"><b>{k["preis"]} €</b><s>{k["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in k["features"])}</ul>
<a class="btn {'y' if k["key"]=="premium" else 'o'}" href="?paket=wp_{k["key"]}#anfrage">{E(k["name"])} buchen</a></div>''' for k in pk)
    opts_pk = "".join(f'<option value="wp_{k["key"]}">{E(k["name"])} – {k["preis"]} € / Monat</option>' for k in pk) + '<option value="beratung">Weiß ich noch nicht – bitte beraten</option>'
    return head("Werbung schalten bei Fahrerjobs direkt – Berufskraftfahrer erreichen", "Werbepartner werden: Krankenkassen, Versicherungen, Fahrschulen und Werkstätten erreichen Berufskraftfahrer aus der EU, dem Westbalkan und Großbritannien – in 6 Sprachen, ab "+str(min(int(k["preis"]) for k in pk))+" € im Monat.", "werben.html", cls="ag") + nav("", l, "werben.html") + "\n<main>" + ph("Berufs&shy;kraftfahrer erreichen", f'''<p class="lead">Fahrerjobs direkt ist das Jobportal nur für Fahrer – LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran – in Deutsch, Englisch, Polnisch, Rumänisch, Albanisch und Bosnisch. Ihre Werbung erscheint dort, wo Fahrer nach ihrem nächsten Job suchen.</p><p class="ctas"><a class="btn y" href="#anfrage">Werbeplatz buchen</a><a class="btn o" href="#preise">Preise ansehen</a></p>''', '<a href="index.html">Start</a> / Werbung schalten', "Für Werbepartner") + f'''
<section><div class="w"><h2>Für wen sich das lohnt</h2>
<p class="lead">{E(", ".join(WP["branchen"]))}</p>
<div class="usp">
<div><h3>Klare Zielgruppe</h3><p>Das Portal richtet sich nur an Fahrer mit Führerschein B, C/CE oder D/DE. Auch an Fahrer, die neu nach Deutschland kommen und Krankenkasse, Versicherung und Anerkennung brauchen.</p></div>
<div><h3>6 Sprachen</h3><p>Premium-Partner erscheinen auch auf den Seiten für Polen, Rumänien, Albanien, Bosnien und für englischsprachige Fahrer.</p></div>
<div><h3>Seriös statt laut</h3><p>Höchstens 3 Partner pro Fläche, keine Pop-ups, keine Bannerflut. So wird Ihre Anzeige gesehen – und nicht weggeklickt.</p></div></div></div></section>
<section id="preise" class="s-ag"><div class="w"><h2>Gründungspreise</h2>
<p class="lead">Das Portal ist neu – deshalb gelten für Werbepartner Gründungspreise bei Buchung bis 31.03.2027. Monatlich kündbar, ohne Mindestlaufzeit.</p>
<div class="pr p2">{cards}</div><p class="vat">{E(CFG["preishinweis"])}</p></div></section>
<section><div class="w zwei"><h2>Werbung, die Fahrer nicht nervt</h2>
<ul class="li">{"".join(f"<li>{E(r)}</li>" for r in WP["regeln"])}</ul></div></section>
<section id="anfrage" class="himmel"><div class="w ap">
<div><h2>Werbepartner werden</h2>
<p class="lead">Paket wählen, Anzeige eintragen, Logo hochladen, bezahlen – fertig. Wir prüfen Ihre Anzeige und schalten sie frei. Lieber erst beraten lassen? Dann wählen Sie „Weiß ich noch nicht“, wir melden uns innerhalb eines Werktags.</p>
<p class="note">Lieber direkt sprechen? <a href="tel:{TEL.replace(' ','')}">{TEL}</a> oder <a href="mailto:{MAIL}">{MAIL}</a></p>
<div style="margin-top:26px;max-width:460px"><button type="button" class="adx demo" id="wpDemo" aria-expanded="false" aria-controls="wpInfo"><span class="ad">Beispiel einer Anzeige</span><div class="hd"><b>Ihr Unternehmen</b></div><p>So sieht Ihre Anzeige aus: Logo, Name, ein bis zwei Sätze und ein Link zu Ihrer Seite.</p><span class="go">Mehr erfahren</span><span class="tip">Klicken Sie hier – so funktioniert es</span></button>
<div class="wpinfo" id="wpInfo" hidden><h3>Das passiert beim Klick</h3>
<ol><li>Der Fahrer sieht Ihre Anzeige in der Jobliste, neben einer Stelle oder bei den News.</li><li>Ein Klick öffnet <b>Ihre Website</b> in einem neuen Tab – zum Beispiel Ihre Seite zur Mitgliedschaft, Ihr Kursangebot oder Ihr Kontaktformular.</li><li>Das Portal bleibt offen. Der Fahrer sucht danach einfach weiter nach Jobs.</li></ol>
<h3>Das tragen Sie im Formular ein</h3>
<ul><li>Logo (PNG oder SVG)</li><li>Name und Anzeigentext, höchstens 160 Zeichen</li><li>Link zu Ihrer Zielseite</li><li>Text für den Button, z. B. „Jetzt Mitglied werden“ oder „Kurs ansehen“</li></ul>
<p>Nach der Zahlung prüfen wir Ihre Anzeige und schalten sie in der Regel am selben Werktag frei. Änderungen am Text sind jederzeit kostenlos möglich.</p>
<a class="btn y" href="#wpForm">Jetzt Anzeige buchen</a></div></div></div>
<form class="f" id="wpForm" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data">
<input type="hidden" name="_subject" value="Werbeanfrage (Fahrerjobs direkt)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" id="wpNext" value="{SITE}werben.html?gesendet=1#anfrage">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<p class="ok" id="wpOk" hidden>Danke! Ihre Anfrage ist angekommen. Wir melden uns innerhalb eines Werktags.</p>
<label>Paket *<select name="Paket" id="wpPaket" required>{opts_pk}</select></label>
<div class="r2"><label>Firma *<input name="Firma" autocomplete="organization" required></label><label>Branche *<input name="Branche" list="wpBr" required placeholder="z. B. Krankenkasse"><datalist id="wpBr">{"".join(f"<option>{E(b)}</option>" for b in WP["branchen"])}</datalist></label></div>
<div class="r2"><label>Ansprechpartner *<input name="Ansprechpartner" autocomplete="name" required></label><label>Telefon *<input name="Telefon" type="tel" autocomplete="tel" required></label></div>
<div class="r2"><label>E-Mail (für Rechnung) *<input name="email" type="email" autocomplete="email" required></label><label>Rechnungsadresse *<input name="Rechnungsadresse" autocomplete="street-address" placeholder="Straße, PLZ Ort" required></label></div>
<div id="wpAd"><p class="fl" style="margin:6px 0 0">Ihre Anzeige – so erscheint sie im Portal</p>
<label>Name in der Anzeige *<input name="Anzeige_Name" id="wpN" maxlength="40" required placeholder="z. B. AOK Baden-Württemberg"></label>
<label>Anzeigentext * <span class="note" id="wpCnt">0/160</span><textarea name="Anzeige_Text" id="wpT" maxlength="160" required placeholder="z. B. Neu in Deutschland? Wir versichern Berufskraftfahrer ab dem ersten Arbeitstag – auch auf Polnisch und Rumänisch."></textarea></label>
<div class="r2"><label>Link zu Ihrer Seite *<input name="Ziel_Link" type="url" required placeholder="https://"></label><label>Text auf dem Button<input name="Button_Text" id="wpB" maxlength="28" placeholder="z. B. Jetzt Mitglied werden"></label></div>
<label class="file">Logo (PNG, JPG oder SVG)<input type="file" name="Logo" accept=".png,.jpg,.jpeg,.svg,.webp"></label>
<label>Wunschstart<input name="Wunschstart" type="month"></label></div>
<label>Nachricht an uns (optional)<textarea name="Nachricht" placeholder="Fragen oder Wünsche zur Anzeige"></textarea></label>
<label class="cons"><input type="checkbox" name="Unternehmer" value="JA" required><span>Ich frage als Unternehmen an (§ 14 BGB) und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen.</span></label>
<button class="btn y" type="submit" id="wpSub">Weiter zur Zahlung</button>
<p class="note" id="wpHint">Nach dem Absenden geht es direkt zur Zahlung. Monatlich kündbar. Wir prüfen Ihre Anzeige und schalten sie in der Regel am selben Werktag frei.</p></form>
</div></section></main>
<script>(function(){{var _t=function(s){{return(window.TXT||{{}})[s]||s}},q=new URLSearchParams(location.search),s=document.getElementById("wpPaket"),k=q.get("paket");if(k&&s&&s.querySelector('option[value="'+k+'"]'))s.value=k;if(q.get("gesendet")){{var o=document.getElementById("wpOk");o&&(o.hidden=false)}}var f=document.getElementById("wpForm"),ps=document.getElementById("wpPaket"),ad=document.getElementById("wpAd"),T=document.getElementById("wpT"),C=document.getElementById("wpCnt"),nx=document.getElementById("wpNext"),sb=document.getElementById("wpSub"),hn=document.getElementById("wpHint");function up(){{var b=ps.value==="beratung";ad.hidden=b;ad.querySelectorAll("[required]").forEach(function(x){{x.required=!b}});sb.textContent=b?_t("Beratung anfragen"):_t("Weiter zur Zahlung");hn.textContent=b?_t("Unverbindlich. Wir melden uns innerhalb eines Werktags."):_t("Nach dem Absenden geht es direkt zur Zahlung. Monatlich kündbar. Wir prüfen Ihre Anzeige und schalten sie in der Regel am selben Werktag frei.");nx.value=b?location.origin+location.pathname+"?gesendet=1#anfrage":new URL("danke-arbeitgeber.html?paket="+ps.value,location.href).href}}ps.addEventListener("change",up);up();T&&T.addEventListener("input",function(){{C.textContent=T.value.length+"/160"}});var d=document.getElementById("wpDemo"),i=document.getElementById("wpInfo");d&&d.addEventListener("click",function(){{var o=i.hidden;i.hidden=!o;d.setAttribute("aria-expanded",o);if(o)i.scrollIntoView({{behavior:"smooth",block:"nearest"}})}});}})();</script>''' + foot("", l, "werben.html")

EMPF = CFG["empfehlung"]
def empfehlen_band(p=""):
    """Hinweis auf die Prämie: Startseite und Danke-Seite für Fahrer"""
    if not EMPF["aktiv"]: return ""
    return f'''<section class="empf-b"><div class="w"><div class="sign"><b>{EMPF["praemie"]} €</b><small>für deinen Tipp</small></div><div><h2>Kennst du einen guten Fahrer?</h2><p class="lead">Empfiehl ihn uns. Fängt er über uns an und ist nach {EMPF["tage"]} Tagen noch dabei, bekommst du {EMPF["praemie"]} €.</p></div><a class="btn y" href="{p}empfehlen.html">Fahrer empfehlen</a></div></section>'''
def empfehlen(l="de"):
    b, t = EMPF["praemie"], EMPF["tage"]
    ziel = SITE + ("" if l == "de" else l + "/") + "index.html#bewerben"
    wa = "https://wa.me/?text=" + urllib.parse.quote(UE.text("Hallo, hier findest du Fahrerjobs direkt beim Arbeitgeber. Die Bewerbung dauert 60 Sekunden und kostet nichts:", l, "empfehlen.html") + " " + ziel)
    regeln = [f"Der Fahrer wird von uns vermittelt und arbeitet {t} Tage nach dem ersten Arbeitstag noch dort.",
      f"Wir überweisen dir die {b} €, sobald die {t} Tage um sind und der Arbeitgeber unser Vermittlungshonorar bezahlt hat.",
      "Deine Empfehlung ist bei uns, bevor sich der Fahrer bewirbt oder anders mit uns in Kontakt kommt. Empfehlen ihn mehrere, zählt die erste Empfehlung.",
      "Stellt ein Arbeitgeber den Fahrer nur über eine bei uns gebuchte Stellenanzeige ein, gibt es keine Prämie. Dafür bekommen wir kein Vermittlungshonorar.",
      "Mitmachen kann jeder ab 18 Jahren. Ausgenommen sind Empfehlungen für sich selbst, Arbeitgeber für eigene Stellen und Vermittler, die mit uns eine eigene Vereinbarung haben.",
      "Ob der Fahrer eingestellt wird, entscheidet der Arbeitgeber. Einen Anspruch auf Vermittlung gibt es nicht.",
      "Um die Versteuerung der Prämie kümmerst du dich selbst.",
      "Wir können die Aktion für neue Empfehlungen jederzeit beenden. Für Empfehlungen, die dann schon bei uns sind, gelten diese Bedingungen weiter."]
    return head(f"Fahrer empfehlen und {b} € Prämie bekommen | Fahrerjobs direkt", f"Kennst du einen guten Fahrer? Empfiehl ihn uns und bekomme {b} € Prämie, wenn er über uns anfängt und nach {t} Tagen noch dabei ist.", "empfehlen.html") + nav("", l, "empfehlen.html") + "\n<main>" + ph(f"{b} € für deinen Tipp", f'''<p class="lead">Du kennst einen guten Fahrer, der einen neuen Job sucht? Empfiehl ihn uns. Fängt er über uns an und ist nach {t} Tagen noch dabei, bekommst du {b} €.</p><p class="ctas"><a class="btn y" href="#empfehlen">Fahrer empfehlen</a><a class="btn o" href="#bedingungen">Bedingungen</a></p>''', '<a href="index.html">Start</a> / Fahrer empfehlen', "Fahrer werben Fahrer") + f'''
<section><div class="w"><h2>So kommst du an deine Prämie</h2>
<div class="steps empf-s"><div><h3>Du empfiehlst</h3><p>Du sagst uns, wen du kennst und wie wir dich erreichen. Dauert eine Minute.</p></div>
<div><h3>Er bewirbt sich</h3><p>Schick ihm den Link. Er bewirbt sich selbst, wir suchen ihm eine passende Stelle.</p></div>
<div><h3>Du bekommst {b} €</h3><p>Ist er nach {t} Tagen noch im Job und das Honorar bei uns eingegangen, überweisen wir dir das Geld.</p></div></div></div></section>
<section id="empfehlen" class="himmel"><div class="w ap">
<div><h2>Wen empfiehlst du?</h2>
<p class="lead">Die Telefonnummer des Fahrers brauchen wir nicht. Wir rufen niemanden ungefragt an.</p>
<p>Schick ihm nach dem Absenden den Link zur Bewerbung, am einfachsten per WhatsApp.</p>
<p><a class="btn o" href="{E(wa)}" target="_blank" rel="noopener">Link per WhatsApp teilen</a></p>
<p class="note">Du kannst mehrere Fahrer empfehlen. Für jeden, der anfängt und bleibt, gibt es {b} €.</p></div>
<div><div class="f empf-ok" id="empfOk" hidden tabindex="-1"><h3>Danke für deine Empfehlung!</h3><p>Sie ist bei uns angekommen. Schick dem Fahrer jetzt den Link, damit er sich bewerben kann.</p><a class="btn y" href="{E(wa)}" target="_blank" rel="noopener">Link per WhatsApp teilen</a><a class="btn o" href="empfehlen.html#empfehlen">Noch einen Fahrer empfehlen</a></div>
<form class="f" id="empf" action="https://formsubmit.co/{MAIL}" method="POST" novalidate>
<input type="hidden" name="_subject" value="Fahrer-Empfehlung (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<input type="hidden" name="Quelle" value="fahrerjobs-direkt.de Empfehlung"><input type="hidden" name="Sprache" value="{l.upper()}"><input type="hidden" name="Bedingungen" value="{EMPF["version"]}: {b} € nach {t} Tagen">
<label>Vor- und Nachname des Fahrers *<input name="Empfohlener_Fahrer" autocomplete="off" required></label>
<label>Was fährt er? (optional)<select name="Berufsgruppe"><option value="">Bitte wählen</option>{"".join(f'<option value="{E(kt)}">{E(kt)}</option>' for k,kt,_ in KATS)}</select></label>
<label>Dein Vor- und Nachname *<input name="Name" autocomplete="name" required></label>
<div class="r2"><label>Deine Telefonnummer *<input name="Telefon" type="tel" autocomplete="tel" required></label><label>Deine E-Mail *<input name="email" type="email" autocomplete="email" required></label></div>
<label class="cons"><input type="checkbox" name="Fahrer_einverstanden" value="JA" required><span>Der Fahrer weiß, dass ich euch seinen Namen nenne, und ist damit einverstanden. *</span></label>
<label class="cons"><input type="checkbox" name="Bedingungen_akzeptiert" value="JA" required><span>Ich akzeptiere die <a href="#bedingungen">Bedingungen</a> und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen. *</span></label>
<button class="btn y" type="submit">Empfehlung abschicken</button></form></div>
</div></section>
<section id="bedingungen"><div class="w zwei"><div><h2>Wann du die Prämie bekommst</h2><p class="note">Veranstalter ist PS Personalvermittlung, Inhaber Kemalj Sait. Bedingungen vom 28.12.2026.</p></div>
<ul class="li">{"".join(f"<li>{E(x)}</li>" for x in regeln)}</ul></div></section></main>''' + foot("", l, "empfehlen.html")

def pricing():
    p = CFG["preise"]; out = '<div class="pr">'
    for key in ("start","plus","premium"):
        k = p[key]
        feats = "".join(f'<li class="{"no" if f.startswith("-") else ""}">{E(f.lstrip("-"))}</li>' for f in k["features"])
        out += f'''<div class="pk{' hot' if key=='plus' else ''}">{'<span class="ribbon">Unser Tipp</span>' if key=='plus' else ''}<span class="nm" translate="no">{k["name"]}</span><p class="d">{k["kurz"]}</p>
<div class="pz"><b>{k["preis"]} €</b><s>{k["regulaer"]} €</s><span>einmalig</span></div><ul>{feats}</ul>
<a class="btn {'y' if key=='plus' else 'o'}" href="arbeitgeber.html?paket={key}#anzeige">Paket wählen</a></div>'''
    a = p["abo"]
    out += f'''</div><div class="abo"><div class="abo-l"><h3>Selbst im Fahrer-Pool suchen</h3><p class="lead">{a["kurz"]}</p>
<p class="ohneabo">Für die Direktvermittlung brauchen Sie dieses Abo nicht.</p>
<div class="bp-stack" aria-label="Beispiel eines Blindprofils">
<div class="bp b3" aria-hidden="true"></div><div class="bp b2" aria-hidden="true"></div>
<div class="bp b1"><div class="bp-h"><span class="bp-id">Fahrer B-0417</span><span class="bp-ex">Beispiel</span></div>
<div class="bp-g"><div><small>Führerschein</small><b>CE, Code 95</b></div><div><small>Erfahrung</small><b>8 Jahre</b></div><div><small>Deutsch</small><b>A2</b></div><div><small>Region</small><b>Polen</b></div></div>
<div class="bp-f"><div class="ring" style="--p:92"><span>92 %</span></div><p>Passt zu Ihrer Stelle:<br><b>Nahverkehr, Planensattel</b></p></div></div></div></div>
<div class="abo-r"><span class="nm">{a["name"]}</span><div class="pz"><b>{a["preis"]} €</b><s>{a["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in a["features"])}</ul><a class="btn y" href="arbeitgeber.html?paket=abo#anzeige">Fahrer-Pool buchen</a></div></div>
{spot_card()}<p class="vat">{E(CFG["preishinweis"])}</p>'''
    return out

# ---------------- Arbeitgeberseite ----------------
def schild_teaser():
    return '<div class="schild-t"><span class="sign"><b>Ihr Ort</b><small>Ihre Firma</small></span><div><h3>Ihre Stelle als Ortsschild, kostenlos</h3><p>Kurz ausfüllen und ein fertiges Bild für WhatsApp, Facebook, LinkedIn oder den Aushang herunterladen. Ohne Anmeldung.</p></div><a class="btn y" href="schild.html">Ortsschild erstellen</a></div>'
def schildpage(l="de"):
    w = wz("", l)
    kl = "".join(f'<label><input type="checkbox" name="lic" value="{k}"{" checked" if k=="CE" else ""}>{k}</label>' for k in LICS)
    return head("Fahrer gesucht? Stellenanzeige als Ortsschild kostenlos erstellen | Fahrerjobs direkt", "Kostenloser Generator für Spediteure und Busunternehmen: Ihre Fahrerstelle als Ortsschild-Bild für WhatsApp, Facebook, LinkedIn oder als A4-Aushang. Ohne Anmeldung.", "schild.html") + nav("", l, "schild.html") + "\n<main>" + ph("Stellen Sie ein Schild auf", '<p class="lead">Aus wenigen Angaben wird ein fertiges Bild für WhatsApp, Facebook, LinkedIn oder den Aushang im Autohof. Kostenlos und ohne Anmeldung.</p>', '<a href="index.html">Start</a> / <a href="arbeitgeber.html">Arbeitgeber</a> / Ortsschild', "Fahrer gesucht?") + f'''
<section class="himmel"><div class="w ap sg">
<form class="f" id="sf" novalidate>
<div class="r2"><label>Einsatzort<input name="ort" maxlength="40" placeholder="z. B. Heilbronn" autocomplete="off"></label><label>Firma<input name="firma" maxlength="60" placeholder="Ihre Firma" autocomplete="organization"></label></div>
<label>Stelle<input name="titel" maxlength="60" value="{E(UE.text("LKW-Fahrer CE Nahverkehr", l, "schild.html"))}" autocomplete="off"></label>
<div><span class="fl">Führerschein</span><div class="ck">{kl}</div></div>
<div class="r3"><label>Lohn von (€ brutto)<input name="von" type="number" inputmode="decimal" min="1" step="any" placeholder="z. B. 3200"></label><label>bis<input name="bis" type="number" inputmode="decimal" min="1" step="any" placeholder="z. B. 3800"></label><label>pro<select name="einh"><option value="Monat">Monat</option><option value="Stunde">Stunde</option></select></label></div>
<div class="r2"><label>Heimkehr<select name="heim"><option>Täglich</option><option>Am Wochenende</option><option>Alle 2 Wochen</option><option>Nach Dienstplan</option></select></label><label>Fahrzeug<input name="fz" maxlength="40" placeholder="z. B. Sattelzug" autocomplete="off"></label></div>
<label>Bewerbung an (Telefon, WhatsApp oder E-Mail)<input name="kontakt" maxlength="60" placeholder="z. B. 07131 000000" autocomplete="off"></label>
<p class="note" style="margin:0">Ihre Angaben bleiben in Ihrem Browser, bis Sie sie selbst verschicken.</p>
</form>
<div class="sgp"><div class="seg" role="group" aria-label="Format"><button type="button" data-f="post" aria-pressed="true">Social Media</button><button type="button" data-f="a4" aria-pressed="false">Aushang A4</button></div>
<canvas id="sc" width="1080" height="1350" role="img" aria-label="{E(UE.text("Vorschau Ihres Ortsschilds", l))}"></canvas>
<div class="ctas"><button type="button" class="btn y" id="sdl">Bild herunterladen</button><button type="button" class="btn o" id="ssh" hidden>Bild teilen</button></div>
<div class="sgn"><h3>Und jetzt online damit.</h3><p>{"Die ersten 10 Unternehmen stellen alle Fahrerstellen 30 Tage gratis bei uns ein. Ihre Angaben gehen fertig ausgefüllt per WhatsApp an uns, wir prüfen und schalten frei." if GRATIS_AKTIV else "Ihre Angaben gehen fertig ausgefüllt per WhatsApp an uns. Wir melden uns mit dem passenden Paket."}</p><a class="btn y" id="swa" target="_blank" rel="noopener" href="{WA_GRATIS}">{"Gratis online stellen" if GRATIS_AKTIV else "Online stellen"}</a><p class="note">Mit dem Zusenden erlauben Sie uns, die Angaben für Ihre Anzeige zu verwenden. Es gelten unsere <a href="agb.html">AGB</a>.</p></div></div>
</div></section></main>
''' + UE.fertig(f'''<script>window.FJ_WA="{WA}";window.FJ_GR={"true" if GRATIS_AKTIV else "false"};window.FJ_B="{w}";</script><script src="{w}schild.js?v={hashlib.md5(open(f"{SRC}/schild.js","rb").read()).hexdigest()[:8]}" defer></script>''') + foot("", l, "schild.html")
def vermittlung_block(l="de"):
    """Hauptangebot: Direktvermittlung mit kurzer Anfrage (E-Mail mit Betreff „Fahrer-Anfrage (Direktvermittlung)“)"""
    return f'''<section id="fahrer-anfragen" class="himmel"><div class="w ap">
<div><h2>Wir suchen Ihren LKW-Fahrer</h2>
<p class="lead">Den Arbeitsvertrag schließen Sie direkt mit dem Fahrer. Keine Zeitarbeit, keine Laufzeit.</p>
<div class="vpreis"><div><small>Heute</small><b>0 €</b></div><div><small>Wenn der LKW-Fahrer bei Ihnen anfängt</small><b>{V["preis"]} €</b><small>zzgl. MwSt., je Fahrer</small></div></div>
<p class="ohneabo"><b>Kein Abo nötig.</b> Den Fahrer-Pool für {CFG["preise"]["abo"]["preis"]} € im Monat buchen Sie nur, wenn Sie selbst in den Profilen suchen möchten.</p>
<ol class="vablauf">
<li><b>Sie nennen Ihren Bedarf.</b> Ort, Tour, Lohn und Start. Dauert 2 Minuten.</li>
<li><b>Sie sehen passende Fahrer.</b> Haben wir einen, bekommen Sie sein anonymes Profil. Haben wir keinen, sagen wir es Ihnen und suchen weiter.</li>
<li><b>Der Fahrer fängt an.</b> Erst dann zahlen Sie. Stellen Sie niemanden ein, zahlen Sie nichts.</li></ol>
<p class="note">{E(V["hinweis"])}</p>
<p class="note">Lieber sprechen? <a href="tel:{TEL.replace(' ','')}">{TEL}</a> oder <a href="{wa_text("Guten Tag, wir suchen LKW-Fahrer.\nFirma: \nEinsatzort: \nAnzahl: \nTour und Heimkehr: \nLohn brutto: ")}" target="_blank" rel="noopener">WhatsApp</a></p></div>
<form class="f" id="bedarf" action="https://formsubmit.co/{MAIL}" method="POST" novalidate>
<input type="hidden" name="_subject" value="Fahrer-Anfrage (Direktvermittlung)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"><input type="hidden" name="Quelle" value="fahrerjobs-direkt.de Direktvermittlung">
<div class="r2"><label>Firma *<input name="Firma" autocomplete="organization" required></label><label>Ansprechpartner *<input name="Ansprechpartner" autocomplete="name" required></label></div>
<div class="r2"><label>Telefon *<input name="Telefon" type="tel" autocomplete="tel" required></label><label>E-Mail *<input name="email" type="email" autocomplete="email" required></label></div>
<div class="r2"><label>Einsatzort *<input name="Einsatzort" placeholder="Ort oder PLZ" required></label><label>Wie viele Fahrer? *<select name="Anzahl_Fahrer" required><option>1</option><option>2</option><option>3 bis 5</option><option>6 bis 10</option><option>mehr als 10</option></select></label></div>
<div class="r2"><label>Führerschein *<select name="Fuehrerschein" required><option>CE + Code 95</option><option>CE + Code 95 + ADR</option><option>C + Code 95</option><option>D/DE Bus (Preis auf Anfrage)</option><option>Anderer (Preis auf Anfrage)</option></select></label><label>Heimkehr *<select name="Heimkehr" required><option value="">Bitte wählen</option><option>Täglich</option><option>Wochenende</option><option>Alle 2 Wochen</option><option>Nach Dienstplan</option></select></label></div>
<div class="r2"><label>Lohn brutto im Monat, ab (€) *<input name="Lohn_brutto_ab" type="number" inputmode="numeric" min="1" step="any" placeholder="z. B. 3200" required></label><label>Start *<select name="Start" required><option>So schnell wie möglich</option><option>In 1 bis 2 Monaten</option><option>Später</option></select></label></div>
<label>Was sollen wir noch wissen? (optional)<textarea name="Nachricht" placeholder="Tour, Fahrzeug, Arbeitszeit, Unterkunft, Deutschkenntnisse"></textarea></label>
<label class="cons"><input type="checkbox" name="Unternehmer" value="JA" required><span>Ich frage als Unternehmen an (§ 14 BGB) und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen.</span></label>
<label class="cons"><input type="checkbox" name="Profile_per_E-Mail" value="{E(PROFILMAIL if l == "de" else PROFILMAIL.split(": ", 1)[0] + " in " + l.upper() + ": " + UE.text(PROFILMAIL.split(": ", 1)[1], l, "arbeitgeber.html"))}"><span>{E(PROFILMAIL.split(": ", 1)[1])}</span></label>
<button class="btn y" type="submit">Fahrer anfragen</button>
<p class="note">Kostenlos und unverbindlich. Vor der ersten Vorstellung bekommen Sie die Bedingungen schriftlich.</p></form>
</div></section>'''
PROFILMAIL = "Einwilligung Profil-Mail v1 (26.12.2026): Freiwillig: Senden Sie mir auch künftig passende Fahrerprofile per E-Mail. Abmelden kann ich mich jederzeit."
def arbeitgeber(l="de"):
    p = CFG["preise"]
    pk_opts = (f'<option value="gratis">{E(G["name"])} – 0 €{" (" + GRATIS_REST + ")" if GRATIS_REST else ""}</option>' if GRATIS_AKTIV else "") + "".join(f'<option value="{k}">{p[k]["name"]} – {p[k]["preis"]} €{" / Monat" if k=="abo" else ""}</option>' for k in ("start","plus","premium","abo"))
    if WERBUNG_AKTIV: pk_opts += f'<option value="werbung">{CFG["werbung"]["name"]} – {CFG["werbung"]["preis"]} € / Monat</option>'
    return head("LKW-Fahrer finden: Direktvermittlung und Stellenanzeigen | Fahrerjobs direkt", f"LKW-Fahrer direkt vermittelt: 0 € heute, {V['preis']} € zzgl. MwSt. erst bei Arbeitsantritt. Oder selbst inserieren auf dem Portal nur für Fahrer, ab {p['start']['preis']} €.", "arbeitgeber.html", cls="ag") + nav("", l, "arbeitgeber.html") + "\n<main>" + ph("Fahrer finden", f'<p class="lead"><b>0&nbsp;€ heute.</b> Sie zahlen {V["preis"]}&nbsp;€ zzgl. MwSt., wenn Ihr LKW-Fahrer bei Ihnen anfängt. Direktvermittlung, keine Zeitarbeit.</p><p class="ctas"><a class="btn y" href="#fahrer-anfragen">Fahrer anfragen</a><a class="btn o" href="#preise">Selbst inserieren ab {p["start"]["preis"]} €</a></p>', '<a href="index.html">Start</a> / Arbeitgeber', "Direkt, ohne Umwege") + f'''
{vermittlung_block(l)}
<section><div class="w"><h2>Oder Sie inserieren selbst</h2><p class="lead" style="margin-bottom:34px">Ihre Anzeige steht auf einem Portal nur für Fahrer, nicht zwischen Bürojobs.</p>{gratis_box()}<div class="steps" style="margin-top:44px">
<div><h3>Anzeige ausfüllen</h3><p>Stellentitel, Ort, Führerschein, Tour – in 3 Minuten. Logo hochladen, fertig.</p></div>
<div><h3>Bezahlen</h3><p>Sofort per Kreditkarte, Apple Pay oder Klarna – oder per Überweisung nach Rechnung.</p></div>
<div><h3>Online & gestreut</h3><p>Wir prüfen kurz und schalten frei, inklusive Google for Jobs. Haben wir passende Fahrer im Pool, schlagen wir sie Ihnen vor.</p></div>
</div></div></section>
<section style="padding-top:0"><div class="w zwei"><h2>Klare Regeln, kein Kleingedrucktes</h2><div>
<div class="faq">
<details><summary>Was kostet die Direktvermittlung?</summary><p>{V["preis"]} € zzgl. MwSt. je LKW-Fahrer, fällig erst, wenn er bei Ihnen anfängt. Anfrage, Suche und Vorstellung kosten nichts. Für Bus- und andere Fahrer nennen wir Ihnen den Preis auf Anfrage.</p></details>
<details><summary>Wann ist meine Anzeige online?</summary><p>In der Regel innerhalb eines Werktags nach Zahlungseingang. Die Laufzeit beginnt erst mit der Freischaltung.</p></details>
<details><summary>Kann ich stornieren?</summary><p>Ja – vor der Freischaltung jederzeit, Sie erhalten den vollen Betrag zurück. Lehnen wir eine Anzeige ab, erstatten wir ebenfalls vollständig.</p></details>
<details><summary>Stelle schon besetzt – was nun?</summary><p>Eine kurze E-Mail genügt, wir nehmen die Anzeige kostenlos offline. Nach der Freischaltung wird die Restlaufzeit nicht erstattet.</p></details>
<details><summary>Verlängert sich meine Anzeige automatisch?</summary><p>Nein. Einzelanzeigen enden automatisch. Nur Abos (Fahrer-Pool, Spotlight) laufen monatlich weiter und sind jederzeit zum Monatsende kündbar.</p></details>
<details><summary>Wie kann ich zahlen?</summary><p>Direkt online per Kreditkarte (Visa, Mastercard), Apple Pay oder Klarna – oder per Überweisung nach Rechnung. Die Rechnung kommt per E-Mail.</p></details>
<details><summary>Für wen ist das Angebot?</summary><p>Ausschließlich für Unternehmen. Für Fahrer ist Fahrerjobs direkt immer kostenlos.</p></details>
</div>
<p class="ctas"><a class="btn o" href="zahlung.html">Zahlung und Erstattung im Detail</a></p></div></div></section>

<section class="himmel"><div class="w"><h2>Darum bewerben sich die Richtigen</h2>
<div class="usp">
<div><h3>Fakten-Pflicht</h3><p>In Ihrer Anzeige sind Lohn, Heimkehr und Fahrzeug Pflichtangaben. So sieht der Fahrer vorher, ob der Job passt.</p></div>
<div><h3>Antwort-Garantie</h3><p>Arbeitgeber, die jeder Bewerbung innerhalb von 48 Stunden antworten, tragen das Abzeichen „Antwort in 48 h“. Wer sich nicht daran hält, verliert es.</p></div>
<div><h3>Siegel erst nach Kontrolle</h3><p>„Geprüft“ steht an einem Fahrerprofil erst, wenn wir Führerschein und Fahrerkarte im Original gesehen haben. Ohne Siegel sind es die Angaben des Fahrers.</p></div>
</div></div></section>
<section id="preise" class="s-ag"><div class="w"><h2>Preise</h2>{ps_aktion()}
<h3 class="pzw">Selbst inserieren</h3>
<p class="lead">{E(CFG["angebotstext"])}</p>{pricing()}{schild_teaser()}</div></section>
<section id="anzeige" class="himmel"><div class="w ap">
<div><h2>In 3 Minuten ausgefüllt</h2>
<p class="lead">Nach dem Absenden kommen Sie direkt zur Zahlung. Danach prüfen wir die Anzeige und schalten sie frei – in der Regel am selben Werktag.</p>
<p class="note">Fragen? <a href="tel:{TEL.replace(' ','')}">{TEL}</a> oder <a href="mailto:{MAIL}">{MAIL}</a></p>
<div class="pv" id="pv" hidden><p class="pvh">Live-Vorschau: So sehen Fahrer Ihre Anzeige</p>
<div class="jc"><span class="sign"><b data-v="ort"></b><small data-v="firma"></small></span><div class="bd"><h3 data-v="titel"></h3><p class="py"><b data-v="lohn"></b> <span data-v="einh"></span></p>
<ul class="fx"><li>{I_HOME}<span><small>Heimkehr</small><b data-v="heim"></b></span></li><li>{I_TOUR}<span><small>Tour</small><b data-v="tour"></b></span></li><li>{I_LIC}<span><small>Führerschein</small><b data-v="lic"></b></span></li><li>{I_VEH}<span><small>Fahrzeug</small><b data-v="veh"></b></span></li></ul></div></div>
<div class="pvc"><b id="pvn"></b><ul id="pvl"></ul></div></div></div>
<form class="f" id="post" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data" novalidate>
<input type="hidden" name="_subject" value="Neue Stellenanzeige (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<label>Paket *<select name="Paket" id="paket" required>{pk_opts}</select></label>
<div class="r2"><label>Firma *<input name="Firma" autocomplete="organization" required></label><label>Ansprechpartner *<input name="Ansprechpartner" autocomplete="name" required></label></div>
<div class="r2"><label>E-Mail (für Rechnung) *<input name="email" type="email" autocomplete="email" required></label><label>Telefon *<input name="Telefon" type="tel" autocomplete="tel" required></label></div>
<label>Rechnungsadresse *<input name="Rechnungsadresse" autocomplete="street-address" placeholder="Straße, PLZ Ort" required></label>
<div id="stelle"><label style="margin-bottom:14px">Berufsgruppe *<select name="Berufsgruppe" required><option value="">Bitte wählen</option>{"".join(f'<option value="{k}">{E(t)}</option>' for k,t,s in KATS)}</select></label><div class="r2"><label>Stellentitel *<input name="Stellentitel" placeholder="z. B. LKW-Fahrer CE Nahverkehr" required></label><label>Einsatzort *<input name="Einsatzort" placeholder="Ort / Region" required></label></div>
<div style="margin-top:14px"><span class="fl">Benötigter Führerschein</span><div class="ck">{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">{k}</label>' for k in LICS)}</div></div>
<div class="r2" style="margin-top:14px"><label>Tour<select name="Tour"><option>Nahverkehr</option><option>Regionalverkehr</option><option>Fernverkehr</option><option>Linienverkehr</option><option>Reiseverkehr</option><option>Zustellung</option><option>Lager / Betriebsgelände</option><option>Baustelle</option><option>Personenbeförderung</option></select></label>
<label>Heimkehr *<select name="Heimkehr" required><option value="">Bitte wählen</option><option>Täglich</option><option>Wochenende</option><option>Alle 2 Wochen</option><option>Nach festem Rhythmus (in Beschreibung)</option></select></label></div>
<label style="margin-top:14px">Fahrzeug *<input name="Fahrzeug" placeholder="z. B. Sattelzug, Wechselbrücke, Linienbus" required></label>
<div class="r3" style="margin-top:14px"><label>Lohn von (€ brutto) *<input name="Lohn_von" type="number" inputmode="numeric" min="1" step="any" placeholder="z. B. 3200" required></label><label>bis (€ brutto)<input name="Lohn_bis" type="number" inputmode="numeric" min="1" step="any" placeholder="z. B. 3800"></label><label>pro<select name="Lohn_Einheit"><option>Monat</option><option>Stunde</option></select></label></div>
<p class="note" style="margin:8px 0 0">Fakten-Pflicht: Ohne Lohn, Heimkehr und Fahrzeug geht keine Anzeige online. So weiß der Fahrer vorher, worauf er sich bewirbt.</p>
<label class="cons" style="margin-top:14px"><input type="checkbox" name="Antwortgarantie" value="JA"><span><b>Antwort-Garantie:</b> Wir antworten jeder Bewerbung innerhalb von 48 Stunden. Die Anzeige bekommt dafür das Abzeichen „Antwort in 48 h“.</span></label>
<label style="margin-top:14px">Beschreibung *<textarea name="Beschreibung" placeholder="Aufgaben, Arbeitszeiten, Unterkunft, Extras …" required></textarea></label>
<label class="file" style="margin-top:14px">Firmenlogo (PNG/JPG/SVG)<input type="file" name="Logo" accept=".png,.jpg,.jpeg,.svg,.webp"></label></div>
<label class="cons"><input type="checkbox" name="AGB" value="akzeptiert" required><span>Ich akzeptiere die <a href="agb.html" target="_blank">AGB</a> sowie die <a href="zahlung.html" target="_blank">Zahlungs- und Erstattungsbedingungen</a> und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen. Ich handle als Unternehmen (§ 14 BGB).</span></label>
<button class="btn y" type="submit">Weiter zur Zahlung</button>
<p class="note">Sichere Zahlung per Visa, Mastercard, Apple Pay oder Klarna.</p></form>
</div></section></main>
<script>window.PAY={json.dumps(CFG["zahlungslinks"])};window.PREISE={json.dumps(preise_js(),ensure_ascii=False)};</script>''' + foot("", l, "arbeitgeber.html")

def offline(l="de"):
    basis = f'<base href="/{"" if l == "de" else l + "/"}">'
    return head("Offline | Fahrerjobs direkt", "Keine Verbindung.", "offline.html", '<meta name="robots" content="noindex">').replace('<meta name="viewport"', UE.fertig(basis) + '<meta name="viewport"', 1) + nav("", l, "offline.html") + '<main>' + ph("Funkloch", '<p class="lead">Sobald dein Handy wieder Netz hat, lädt Fahrerjobs direkt die aktuellen Stellen. Bewerben geht nur mit Verbindung – so geht keine Bewerbung verloren.</p><p class="ctas"><a class="btn y" href="index.html">Erneut versuchen</a></p>', klein="Keine Verbindung") + '</main>' + foot("", l, "offline.html")

def danke(kind, l="de"):
    if kind == "fahrer":
        weiter = "" if l != "de" else """<script>(function(){var l=(new URLSearchParams(location.search).get("l")||"").toLowerCase();if(/^(en|pl|ro|sq|bs)$/.test(l)&&!/[?&]alarm=1/.test(location.search))location.replace(l+"/danke-fahrer.html"+location.search)})();</script>"""
        body = """<div id="dw" style="display:contents"><div class="sign"><h1>Danke!<br>Wir melden uns.</h1><small class="eye">Bewerbung angekommen</small></div><div class="zz"><p class="lead">Wir schauen uns deine Angaben an und melden uns per WhatsApp oder Telefon – meist innerhalb eines Werktags. Du musst das Formular nicht noch einmal senden.</p><p class="ctas"><a class="btn y" href="index.html#jobs">Weitere Jobs ansehen</a></p></div></div>
<div id="da" style="display:contents" hidden><div class="sign"><h2>Danke!<br>Dein Jobalarm ist aktiv.</h2><small class="eye">Jobalarm angemeldet</small></div><div class="zz"><p class="lead">Wir haben deine Anmeldung bekommen. Geht eine neue Stelle online, die zu deinen Angaben passt, bekommst du eine WhatsApp-Nachricht. Abmelden jederzeit mit STOP.</p><p class="ctas"><a class="btn y" href="index.html#jobs">Weitere Jobs ansehen</a></p></div></div>
<script>(function(){var w=document.getElementById("dw"),a=document.getElementById("da");/[?&]alarm=1/.test(location.search)?w.remove():a.remove();a.isConnected&&(a.hidden=false)})()</script>""" + weiter
    else:
        body = '''<div class="sign"><h1>Jetzt bezahlen</h1><small class="eye">Fast geschafft</small></div><div class="zz"><p class="lead" id="pmsg">Ihre Anzeige ist bei uns angekommen. Mit der Zahlung wird sie zur Freischaltung vorgemerkt.</p>
<p class="ctas" id="pbox"></p><p class="note">Sie erhalten die Rechnung per E-Mail. Fragen: '''+TEL+''', '''+MAIL+'''</p></div>'''
    return head("Danke | Fahrerjobs direkt", "Vielen Dank.", f"danke-{kind}.html", '<meta name="robots" content="noindex">', "ag" if kind == "arbeitgeber" else "") + nav("", l, f"danke-{kind}.html") + f'<main><section class="ph"><div class="w"><div class="mast tafel">{body}</div></div></section>{"<section><div class=w>"+ps_aktion()+"</div></section>" if kind == "arbeitgeber" and PA_AKTIV else empfehlen_band() if kind == "fahrer" else ""}</main>' + UE.fertig(f'<script>window.JOBBASE="{wz("", l)}";window.PAY={json.dumps(CFG["zahlungslinks"])};window.PREISE={json.dumps(preise_js(l),ensure_ascii=False)};</script>') + foot("", l, f"danke-{kind}.html")

# ---------------- Stellen-Einzelseiten (Google for Jobs) ----------------
def job_locations(j):
    """Arbeitsort(e) für Google; Straße/PLZ nur, wenn in jobs.json hinterlegt (nie erfunden)."""
    orte = j.get("google", {}).get("orte") or [{"ort": j["ort"]}]
    out = []
    for o in orte:
        a = {"@type":"PostalAddress","addressLocality":o["ort"],"addressCountry":j["land"]}
        for src, dst in (("region","addressRegion"),("plz","postalCode"),("strasse","streetAddress")):
            if o.get(src): a[dst] = o[src]
        out.append({"@type":"Place","address":a})
    return out[0] if len(out) == 1 else out
def aehnliche(j, l="de"):
    """Bis zu 3 weitere Stellen: gleiche Berufsgruppe, gleiche Heimkehr und Region zuerst."""
    reg = lambda x: {o.get("region") for o in x.get("google", {}).get("orte", [])} - {None}
    js = sorted((x for x in JOBS if x["id"] != j["id"] and x["kategorie"] == j["kategorie"]), key=lambda x: (bool(reg(x) & reg(j)), kl_noetig(x) == kl_noetig(j), heim_stufe(x) == heim_stufe(j)), reverse=True)[:3]
    t = i18n.JP[l]; p = "../" if l == "de" else "../../"
    return f'<section class="s-jobs"><div class="w"><div class="sh"><h2>{E(t["auch"])}</h2><a class="btn o" href="../index.html#jobs">{E(t["alle"])}</a></div><div class="jobs">{"".join(job_card(x, p, l, "../") for x in js)}</div></div></section>' if js else ""
def job_ld(j):
    """JobPosting für Google for Jobs, nur auf der deutschen Seite (sonst stünde jede Stelle sechsmal im Index)"""
    ld = {"@context":"https://schema.org/","@type":"JobPosting","title":j["titel"],
          "description":"<p>"+E(j["titel"])+" – "+E(j["tour"])+", "+E(j["ort"])+".</p><ul>"+"".join(f"<li>{E(x)}</li>" for x in j["punkte"])+"</ul><p>Führerschein: "+E(", ".join(j["fuehrerschein"]))+". Fahrzeug: "+E(j["fahrzeug"])+". Heimkehr: "+E(j["heimkehr"])+".</p>",
          "datePosted":j["online_seit"],"validThrough":j["online_bis"]+"T23:59","employmentType":"FULL_TIME",
          "hiringOrganization":{"@type":"Organization","name":"PS Personalvermittlung" if j["paket"]=="ps" else j["arbeitgeber"],"sameAs":"https://www.ps-personalvermittlung.de/" if j["paket"]=="ps" else None},
          "jobLocation":job_locations(j),
          "directApply":True,"industry":"Transport und Logistik"}
    g = j.get("google", {})
    if g.get("lohn_min"):  # nur belegte Bruttolöhne / Stundenlöhne, nie geschätzt
        val = {"@type":"QuantitativeValue","unitText":g["lohn_einheit"]}
        if g.get("lohn_max"): val.update(minValue=g["lohn_min"], maxValue=g["lohn_max"])
        else: val["value"] = g["lohn_min"]
        ld["baseSalary"] = {"@type":"MonetaryAmount","currency":"EUR","value":val}
    if ld["hiringOrganization"]["sameAs"] is None: del ld["hiringOrganization"]["sameAs"]
    if j.get("logo"): ld["hiringOrganization"]["logo"] = j["logo"] if j["logo"].startswith("http") else SITE + j["logo"]
    return f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>'
def hreflang_stelle(j):
    """Verweise zwischen den Sprachfassungen einer Stelle, nur wo es eine Übersetzung gibt"""
    u = lambda l: f'{SITE}{"" if l == "de" else l + "/"}stellen/{j["id"]}.html'
    ls = [l for l in LANGS if i18n.stelle(j, l)]
    return "".join(f'<link rel="alternate" hreflang="{l}" href="{u(l)}">' for l in ls) + f'<link rel="alternate" hreflang="x-default" href="{u("de")}">' if len(ls) > 1 else ""
def jobpage(j, l="de"):
    t = i18n.JP[l]; L = lbl(l); de = l == "de"; p = "../" if de else "../../"; pfad = f'stellen/{j["id"]}.html'
    u = i18n.stelle(j, l); dt = "" if u else ' lang="de"'; u = u or {"t":j["titel"], "p":j["punkte"]}
    w = lambda k: i18n.wert(j[k], l)[0]
    z, r, _ = lohn_l(j, l); lohn = lohn_satz(j) if de else (z + " " + r).strip()
    facts = "".join(f'<div><small>{E(k)}</small><b>{E(v)}</b></div>' for k,v in [(L["lic"],scheine(j, l)),(L["tour"],w("tour")),(L["home"],w("heimkehr")),(L["veh"],w("fahrzeug")),(t["anst"],w("anstellung")),(t["ag"],w("arbeitgeber"))])
    # In der WhatsApp-Nachricht steht der deutsche Titel, damit wir die Stelle sofort erkennen
    wa = wa_text((f'Hallo, ich interessiere mich für: ' if de else t["wt"]) + f'{j["titel"]} – {j["ort"]}')
    bew = f'../index.html?job={E(j["id"])}#bewerben'
    desc = f'{j["titel"]} in {j["ort"]}: {j["tour"]}, Führerschein {" + ".join(j["fuehrerschein"])}. Jetzt in 60 Sekunden bewerben.' if de else f'{u["t"]}, {ort_l(j, l)}: {lohn}. {L["home"]}: {w("heimkehr")}. {t["bw"]}.'
    extra = f'<meta property="og:image:alt" content="{E(u["t"])}">' + hreflang_stelle(j) + (job_ld(j) if de else "" if i18n.stelle(j, l) else '<meta name="robots" content="noindex">')
    h = head(f'{u["t"]} – {ort_l(j, l)} | Fahrerjobs direkt', desc, ("" if de else l + "/") + pfad, extra).replace(SITE+"bild/teilen.jpg", SITE+"social/"+j["id"]+".jpg").replace('<html lang="de">', f'<html lang="{l}">')
    for a in ('style.css','fonts/','manifest.webmanifest','icons/'): h = h.replace(f'href="{a}', f'href="{p}{a}')
    weg = t["weg"]
    ueb = "" if de else f'<p class="note ueb">{E(t["ub"])} <a href="{p}{pfad}" hreflang="de">{E(t["orig"])}</a></p>'
    d = lambda x: UE.um(x, l, pfad); ne = "../"
    if not de: h = h.replace("</head>", f'<script src="../txt.js?v={TXT_VER}"></script></head>', 1)
    return h + d(nav(ne, l, pfad)) + f'''
<main><section class="ph"><div class="w"><nav class="crumb" aria-label="{"Pfad" if de else "Breadcrumb"}"><a href="../index.html">{E(t["start"])}</a> / <a href="../index.html#jobs">{E("Stellen" if de else t["jobs"])}</a></nav>
<div class="mast tafel">{sign_html(j,"div",l).replace('class="sign','class="sign ort',1)}<div class="zz"><h1{dt}>{E(u["t"])}</h1><p class="jpay">{E(lohn)}</p><p class="ctas"><a class="btn y" href="{bew}">{E(t["jb"])}</a><a class="btn o" href="{E(wa)}" target="_blank" rel="noopener">{E(t["wa"])}</a></p></div></div></div></section>
<div class="w jd"><div>{badges(j, None if de else L)}<div class="facts">{facts}</div>
<h2>{E(t["hl"])}</h2><ul{dt}>{"".join(f"<li>{E(x)}</li>" for x in u["p"])}</ul>{ueb}</div>
<aside class="side"><h2>{E(t["bw"])}</h2><p>{E(t["bt"])}</p>
<a class="btn y" href="{bew}">{E(t["jb"])}</a><a class="btn o" href="{E(wa)}" target="_blank" rel="noopener">{E(t["wa"])}</a>
{tools(j, L, p, l)}
<p class="note" style="margin:0">{E(t["bis"])} {datetime.date.fromisoformat(j["online_bis"]).strftime("%d.%m.%Y")}</p>
<a class="note rep" href="mailto:{MAIL}?subject={E(("Anzeige melden: "+j["id"]).replace(" ","%20"))}&amp;body=Bitte%20beschreiben%20Sie%20kurz%2C%20was%20an%20dieser%20Anzeige%20unzul%C3%A4ssig%20ist%3A%20">{E(t["meld"])}</a>{d(wp_one("stelle",ne,JOBS.index(j) if j in JOBS else 0))}</aside></div>
{aehnliche(j, l)}<div class="mbar"><div><small>{E(t["lohn"])}</small><b>{E(j["lohn"] if de else lohn)}</b></div><a class="btn y" href="{bew}">{E(t["jb"])}</a></div></main>
<script>(function(){{if(new Date("{j["online_bis"]}T23:59:59")>=new Date())return;var m=document.createElement("meta");m.name="robots";m.content="noindex";document.head.appendChild(m);var l=document.querySelector('script[type="application/ld+json"]');l&&l.remove();var x=document.querySelector("main");x&&(x.innerHTML='<section class="ph"><div class="w"><div class="mast tafel"><div class="sign"><h1>{E(weg[0])}</h1></div><div class="zz"><p class="lead">{E(weg[1])}</p><p class="ctas"><a class="btn y" href="../index.html#jobs">{E(weg[2])}</a></p></div></div></div></section>')}})();</script><script>window.JOBS={json.dumps(jobs_js(l),ensure_ascii=False)};window.LBL={json.dumps(L,ensure_ascii=False)};window.JOBBASE="{p}";window.STB="../";{HINWEIS_JS if de else ""}</script>''' + d(foot(ne, l, pfad))


# ---------------- Themenseiten (SEO) ----------------
CATPAGES = {
 "lkw-fahrer-jobs":("lkw","LKW-Fahrer Jobs in Deutschland – CE, Code 95 | Fahrerjobs direkt","LKW-Fahrer-Jobs: aktuelle Stellen für Fahrer mit Klasse C/CE und Code 95 in Deutschland. Tour, Fahrzeug und meist auch den Lohn siehst du vorher. In 60 Sekunden bewerben.","LKW-Fahrer Jobs","Aktuelle Stellen für Berufskraftfahrer mit Führerschein C oder CE und Code 95. Lohn, Tour, Heimkehr und Fahrzeug siehst du vor der Bewerbung. Fehlt eine Angabe, steht es dran."),
 "busfahrer-jobs":("bus","Busfahrer Jobs in Deutschland – Führerschein D/DE | Fahrerjobs direkt","Busfahrer-Jobs: aktuelle Stellen für Fahrer mit Klasse D/DE in Linien- und Reiseverkehr in Deutschland. In 60 Sekunden bewerben.","Busfahrer Jobs","Aktuelle Stellen für Busfahrer mit Führerschein D oder DE im Linien- und Reiseverkehr. Einsatzort und Voraussetzungen stehen in der Anzeige. Fehlt der Lohn, steht es dran."),
 "zustellfahrer-jobs":("zustellung","Zustellfahrer & Transporter Jobs in Deutschland | Fahrerjobs direkt","Zustellfahrer-Jobs: aktuelle Stellen für Paket-, Kurier- und Transporterfahrer in Deutschland. In 60 Sekunden bewerben.","Zustellfahrer Jobs","Aktuelle Stellen für Paketzusteller, Kurier- und Transporterfahrer. Einsatzort und Voraussetzungen stehen in der Anzeige. Fehlt der Lohn, steht es dran."),
}
def catpage(slug, l="de"):
    kat,title,desc,h1,lead = CATPAGES[slug]
    js = [j for j in JOBS if j["kategorie"]==kat]
    w = wz("", l); items = f'<div class="jobs">{UE.fertig(job_list(js, w, l, ""))}</div>' if js else '<p class="lead">Aktuell ist keine Stelle in dieser Gruppe online. Melde dich für den Jobalarm an, wir schreiben dir, sobald eine passende Stelle online geht.</p><p class="ctas"><a class="btn wa" href="index.html#alarm">Jobalarm per WhatsApp</a></p>'
    ld = {"@context":"https://schema.org","@type":"ItemList","name":h1,"itemListElement":[{"@type":"ListItem","position":i+1,"url":SITE+("" if l == "de" else l + "/")+"stellen/"+j["id"]+".html"} for i,j in enumerate(js)]}
    zahl = (f"{len(js)} Stellen online" if len(js) > 1 else "1 Stelle online") if js and l == "de" else UE.fertig(E(f"{len(js)} {stellen_wort(l, len(js))}")) if js else "Gerade keine Stelle online"
    return head(title, desc, slug+".html", f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') + nav("", l, slug + ".html") + "\n<main>" + ph(E(h1), f'<p class="lead">{E(lead)}</p>', f'<a href="index.html">Start</a> / {E(h1)}', zahl) + f'''
<section class="s-jobs" style="padding-bottom:40px"><div class="w"><div class="sh"><h2>Aktuelle Stellen</h2></div>{items}</div></section>
<div class="w legal">
<p class="acts"><a class="btn y" href="index.html#bewerben">Jetzt in 60 Sekunden bewerben</a><a class="btn o" href="index.html#alarm">Jobalarm per WhatsApp</a></p>
<h2>So funktioniert die Bewerbung</h2><p>Kein Konto und kein langer Lebenslauf nötig. Du gibst Führerschein, Region und Handynummer an. Wir leiten deine Bewerbung nur mit deiner Zustimmung an den Arbeitgeber weiter. Die Bewerbung ist für Fahrer kostenlos.</p>
<h2>Direktvermittlung statt Zeitarbeit</h2><p>Fahrerjobs direkt ist ein Angebot von PS Personalvermittlung. Wir vermitteln direkt an Arbeitgeber, der Arbeitsvertrag wird unmittelbar mit dem Arbeitgeber geschlossen. Wir sind kein Zeitarbeitsunternehmen.</p></div></main>
''' + UE.fertig(f'''<script>window.JOBS={json.dumps(jobs_js(l),ensure_ascii=False)};window.LBL={json.dumps(lbl(l),ensure_ascii=False)};window.JOBBASE="{w}";window.STB="";</script>''') + foot("", l, slug + ".html")

# ---------------- Kontakt ----------------
def kontakt(l="de"):
    ld = {"@context":"https://schema.org","@type":"ContactPage","name":"Kontakt – Fahrerjobs direkt","mainEntity":{"@type":"Person","name":"Kemalj Sait","jobTitle":"Inhaber","image":SITE+"logos/kemalj-fahrerjobs-direkt.jpg","telephone":TEL,"email":MAIL,"worksFor":{"@type":"Organization","name":"PS Personalvermittlung","url":"https://www.ps-personalvermittlung.de/"}}}
    card = f'''<div class="ks">
<div><h2>Kemalj Sait</h2><p>Inhaber von PS Personalvermittlung und Fahrerjobs direkt</p>
<p>Telefon: <a href="tel:{TEL.replace(' ','')}">{TEL}</a></p><p>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
<p>PS Personalvermittlung, Bahnhofstraße 2, 75056 Sulzfeld</p>
<p class="acts" style="margin-top:16px"><a class="btn wa" href="{WA}" target="_blank" rel="noopener">Per WhatsApp schreiben</a> <a class="btn o" href="tel:{TEL.replace(' ','')}">Anrufen</a></p></div></div>'''
    body = f'''<h2>Für Fahrer</h2><p>Bewerben geht am schnellsten direkt über eine Stelle oder das Formular auf der Startseite – in 60 Sekunden, ohne Konto, kostenlos. <a href="index.html#bewerben">Jetzt bewerben</a></p>
<h2>Für Unternehmen</h2><p>Sie suchen Fahrer oder möchten eine Stellenanzeige schalten? Ich berate Sie persönlich. <a href="arbeitgeber.html#fahrer-anfragen">Fahrer anfragen</a> oder <a href="arbeitgeber.html#preise">zu den Anzeigen-Paketen</a></p>
<p>Wir sind Direktvermittler – keine Zeitarbeit. Der Arbeitsvertrag wird direkt zwischen Ihnen und dem Mitarbeiter geschlossen.</p>'''
    return head("Kontakt – Kemalj Sait | Fahrerjobs direkt","Kontakt zu Fahrerjobs direkt: Inhaber Kemalj Sait, PS Personalvermittlung. Telefon, WhatsApp und E-Mail für Fahrer und Unternehmen.","kontakt.html",f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') + nav("", l, "kontakt.html") + "<main>" + ph("Ihr direkter Ansprechpartner", pfad='<a href="index.html">Start</a> / Kontakt', klein="Kontakt", cls="kurz") + f'<div class="w legal"><img class="breit" src="logos/kemalj-fahrerjobs-direkt.jpg" srcset="logos/kemalj-fahrerjobs-direkt-836.jpg 836w, logos/kemalj-fahrerjobs-direkt.jpg 1672w" sizes="(max-width: 1100px) 100vw, 1100px" width="1672" height="941" alt="Kemalj Sait, Inhaber von PS Personalvermittlung und Fahrerjobs direkt – Ihr nächster Job beginnt hier." style="margin-bottom:40px">{card}{body}</div></main>' + foot("", l, "kontakt.html")

# ---------------- Rechtliches ----------------
LEGAL = json.load(open(f"{SRC}/legal.json", encoding="utf8"))
def legal(key, l="de"):
    t = LEGAL[key]
    hin = "" if l == "de" else f'<p class="note ueb">Übersetzung zu Ihrer Information. Verbindlich ist die deutsche Fassung. {UE.fertig(f'<a href="../{key}.html" hreflang="de">{E(i18n.JP[l]["orig"])}</a>')}</p>'
    return head(t["title"]+" | Fahrerjobs direkt", t["title"]+" von Fahrerjobs direkt (PS Personalvermittlung).", f"{key}.html") + nav("", l, f"{key}.html") + '<main>' + ph(E(t["title"]), pfad=f'<a href="index.html">Start</a> / {E(t["title"])}', cls="kurz") + f'<div class="w legal">{hin}{t["html"].replace("{{HONORAR}}", V["preis"])}</div></main>' + foot("", l, f"{key}.html")


# ---------------- Sprachseiten für Fahrer ----------------
LP = {
 "en":{"title":"Driver jobs in Germany – C+E, bus, delivery | Fahrerjobs direkt","desc":"Jobs for professional drivers in Germany: C+E truck, D bus, delivery. Apply in 60 seconds – free, no account.",
  "eye":"Drivers only · Truck · Bus · Delivery","h1":["Work in Germany.","Direct."],"lead":"Direct employment with a German employer – no temp agency. Every job shows licence, route and vehicle right away, most also show pay and home time.",
  "cta":["Show jobs","Apply now"],"why":[["Contract with the employer","You don't work through a temp agency – you sign directly with the German company."],["Free for drivers","You pay nothing – not for applying, not for placement."],["Help with visa & papers","We help with documents, visa, licence recognition and Code 95."]],
  "jobs":"Current jobs","note":"Job descriptions are in German. Questions? Message us on WhatsApp.","apply":["Apply in 60 seconds","No account, no password. We'll get back to you via WhatsApp or phone."],
  "lbl":{"fakt":"Full facts","ans":"Reply within 48 h","lic":"Licence","tour":"Route","home":"Home time","veh":"Vehicle","go":"Details & apply","top":"Top job"},"geo":"For drivers who live in or are citizens of the EU, the UK or the Western Balkans.","wa":"Message us on WhatsApp"},
 "pl":{"title":"Praca dla kierowców w Niemczech – C+E, autobus, dostawy | Fahrerjobs direkt","desc":"Oferty pracy dla zawodowych kierowców w Niemczech: ciężarówka C+E, autobus D, dostawy. Zgłoszenie w 60 sekund – bezpłatnie, bez konta.",
  "eye":"Tylko dla kierowców · Ciężarówka · Autobus · Dostawy","h1":["Praca w Niemczech.","Bezpośrednio."],"lead":"Zatrudnienie bezpośrednio u niemieckiego pracodawcy – bez agencji pracy tymczasowej. Każda oferta od razu pokazuje prawo jazdy, trasę i pojazd, większość także płacę i powroty do domu.",
  "cta":["Pokaż oferty","Wyślij zgłoszenie"],"why":[["Umowa z pracodawcą","Nie pracujesz przez agencję pracy tymczasowej – umowę podpisujesz bezpośrednio z niemiecką firmą."],["Bezpłatnie dla kierowców","Nie płacisz nic – ani za zgłoszenie, ani za pośrednictwo."],["Pomoc na starcie","Pomagamy w dokumentach i w pierwszych krokach w Niemczech."]],
  "jobs":"Aktualne oferty","note":"Opisy ofert są po niemiecku. Pytania? Napisz do nas na WhatsApp.","apply":["Zgłoszenie w 60 sekund","Bez konta i bez hasła. Odezwiemy się przez WhatsApp lub telefonicznie."],
  "lbl":{"fakt":"Pełne informacje","ans":"Odpowiedź w 48 h","lic":"Prawo jazdy","tour":"Trasa","home":"Powrót do domu","veh":"Pojazd","go":"Szczegóły i zgłoszenie","top":"Top"},"geo":"Dla kierowców mieszkających w UE, w Wielkiej Brytanii lub na Bałkanach Zachodnich albo mających ich obywatelstwo.","wa":"Napisz na WhatsApp"},
 "ro":{"title":"Locuri de muncă pentru șoferi în Germania – C+E, autobuz, livrări | Fahrerjobs direkt","desc":"Oferte pentru șoferi profesioniști în Germania: camion C+E, autobuz D, livrări. Candidezi în 60 de secunde – gratuit, fără cont.",
  "eye":"Doar pentru șoferi · Camion · Autobuz · Livrări","h1":["Muncă în Germania.","Direct."],"lead":"Angajare directă la un angajator german – fără agenție de muncă temporară. Fiecare ofertă îți arată imediat permisul, traseul și vehiculul, majoritatea și salariul și întoarcerea acasă.",
  "cta":["Arată ofertele","Trimite candidatura"],"why":[["Contract cu angajatorul","Nu lucrezi prin agenție de muncă temporară – semnezi contractul direct cu firma germană."],["Gratuit pentru șoferi","Nu plătești nimic – nici pentru candidatură, nici pentru intermediere."],["Sprijin la început","Te ajutăm cu documentele și cu primii pași în Germania."]],
  "jobs":"Oferte actuale","note":"Descrierile ofertelor sunt în germană. Întrebări? Scrie-ne pe WhatsApp.","apply":["Candidatură în 60 de secunde","Fără cont, fără parolă. Te contactăm pe WhatsApp sau telefonic."],
  "lbl":{"fakt":"Informații complete","ans":"Răspuns în 48 h","lic":"Permis","tour":"Traseu","home":"Acasă","veh":"Vehicul","go":"Detalii și candidatură","top":"Top"},"geo":"Pentru șoferi care locuiesc în UE, în Regatul Unit sau în Balcanii de Vest ori au cetățenia acestor țări.","wa":"Scrie-ne pe WhatsApp"},
 "sq":{"title":"Punë për shoferë në Gjermani – C+E, autobus, shpërndarje | Fahrerjobs direkt","desc":"Oferta pune për shoferë profesionistë në Gjermani: kamion C+E, autobus D, shpërndarje. Apliko në 60 sekonda – falas, pa llogari.",
  "eye":"Vetëm për shoferë · Kamion · Autobus · Shpërndarje","h1":["Punë në Gjermani.","Direkt."],"lead":"Punësim direkt te një punëdhënës gjerman – pa agjenci pune të përkohshme. Çdo ofertë tregon menjëherë patentën, linjën dhe mjetin, shumica edhe pagën dhe kthimin në shtëpi.",
  "cta":["Shiko ofertat","Apliko tani"],"why":[["Kontratë me punëdhënësin","Nuk punon përmes agjencisë – kontratën e nënshkruan direkt me firmën gjermane."],["Falas për shoferët","Nuk paguan asgjë – as për aplikimin, as për ndërmjetësimin."],["Ndihmë për vizën","Të ndihmojmë me dokumentet, vizën, njohjen e patentës dhe Kodin 95."]],
  "jobs":"Ofertat aktuale","note":"Përshkrimet e ofertave janë në gjermanisht. Pyetje? Na shkruaj në WhatsApp.","apply":["Apliko në 60 sekonda","Pa llogari, pa fjalëkalim. Të kontaktojmë në WhatsApp ose me telefon."],
  "lbl":{"fakt":"Informacion i plotë","ans":"Përgjigje brenda 48 orësh","lic":"Patenta","tour":"Linja","home":"Kthimi në shtëpi","veh":"Mjeti","go":"Detajet dhe aplikimi","top":"Top"},"geo":"Për shoferë që jetojnë në BE, në Mbretërinë e Bashkuar ose në Ballkanin Perëndimor ose kanë shtetësinë e këtyre vendeve.","wa":"Na shkruaj në WhatsApp"},
 "bs":{"title":"Posao za vozače u Njemačkoj – C+E, autobus, dostava | Fahrerjobs direkt","desc":"Ponude za profesionalne vozače u Njemačkoj: kamion C+E, autobus D, dostava. Prijava za 60 sekundi – besplatno, bez naloga.",
  "eye":"Samo za vozače · Kamion · Autobus · Dostava","h1":["Posao u Njemačkoj.","Direktno."],"lead":"Direktno zaposlenje kod njemačkog poslodavca – bez agencije za privremeno zapošljavanje. Svaka ponuda odmah pokazuje vozačku, turu i vozilo, većina i platu i povratak kući.",
  "cta":["Prikaži ponude","Prijavi se"],"why":[["Ugovor s poslodavcem","Ne radiš preko agencije – ugovor potpisuješ direktno s njemačkom firmom."],["Besplatno za vozače","Ne plaćaš ništa – ni prijavu, ni posredovanje."],["Pomoć oko vize","Pomažemo s dokumentima, vizom, priznavanjem vozačke i Kodom 95."]],
  "jobs":"Aktuelne ponude","note":"Opisi ponuda su na njemačkom. Pitanja? Piši nam na WhatsApp.","apply":["Prijava za 60 sekundi","Bez naloga, bez lozinke. Javljamo se preko WhatsAppa ili telefonom."],
  "lbl":{"fakt":"Sve informacije","ans":"Odgovor za 48 h","lic":"Vozačka","tour":"Tura","home":"Povratak kući","veh":"Vozilo","go":"Detalji i prijava","top":"Top"},"geo":"Za vozače koji žive u EU, u Ujedinjenom Kraljevstvu ili na Zapadnom Balkanu ili imaju državljanstvo tih zemalja.","wa":"Piši nam na WhatsApp"}}

def newspage(l="de"):
    return head("News für Berufskraftfahrer – Maut, Führerschein, Visum | Fahrerjobs direkt", "Aktuelle Meldungen für LKW- und Busfahrer und ihre Arbeitgeber: Maut, Führerschein, Code 95, Visum, Arbeitsmarkt – kurz erklärt mit Quelle.", "news.html") + nav("", l, "news.html") + "\n<main>" + ph("News für Fahrer", '<p class="lead">Was sich bei Maut, Führerschein, Visum und Arbeitsmarkt ändert: in zwei Sätzen erklärt, immer mit Link zur Quelle.</p>', '<a href="index.html">Start</a> / News', f"Stand {fmt_d(TODAY.isoformat())}") + f'''
<section><div class="w"><div class="news" style="margin-top:0">{news_cards(NEWS).replace("<h3>","<h2>").replace("</h3>","</h2>")}</div><div style="margin-top:50px;max-width:620px">{wp_one("news")}</div>
<p class="note" style="margin-top:30px">Zusammenfassungen von Fahrerjobs direkt. Maßgeblich ist immer die verlinkte Originalquelle.</p></div></section></main>''' + foot("", l, "news.html")

def preise_js(l="de"):
    d = {k:{"name":v["name"],"preis":v["preis"]} for k,v in CFG["preise"].items()}
    if WERBUNG_AKTIV: d["werbung"] = {"name":CFG["werbung"]["name"],"preis":CFG["werbung"]["preis"]}
    if GRATIS_AKTIV: d["gratis"] = {"name":G["name"],"preis":"0"}
    for k in WP.get("pakete", []): d["wp_"+k["key"]] = {"name":"Werbepartner „"+k["name"]+"“","preis":k["preis"]}
    return d if l == "de" else {k:{**v,"name":v["name"] if k in ("start","plus","premium") else UE.text(v["name"], l, "danke-arbeitgeber.html")} for k,v in d.items()}


ALARM_VERSION = "Jobalarm-Einwilligung v1 (05.12.2026)"
ALARM_TEXT = "Ja, ich möchte den WhatsApp-Jobalarm von PS Personalvermittlung (Fahrerjobs direkt). Ich bekomme nur dann eine Nachricht, wenn eine neue Stelle online geht, die zu meinen Angaben passt – keine Werbung. Abmelden jederzeit mit der Nachricht STOP."
def jobalarm_block(l="de"):
    """WhatsApp-Jobalarm: freiwillige Anmeldung mit eigener, getrennter Einwilligung (Nachweis per E-Mail mit Zeitstempel und Textversion)."""
    return f"""<section class="s-alarm" id="alarm"><div class="w al2">
<div><h2>Neue Stellen kommen zu dir</h2>
<p class="lead">Du sagst uns, was du suchst. Geht eine passende Stelle online, bekommst du eine WhatsApp-Nachricht.</p>
<ul class="al-pts"><li>Nur passende neue Stellen, keine Werbung</li><li>Abmelden jederzeit mit <b>STOP</b></li><li>Kostenlos, deine Nummer geht an keinen Arbeitgeber</li></ul></div>
<form class="f al-f" id="alarmf" action="https://formsubmit.co/{MAIL}" method="POST" novalidate>
<input type="hidden" name="_subject" value="Job-Alarm Anmeldung (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<input type="hidden" name="Quelle" value="fahrerjobs-direkt.de Job-Alarm"><input type="hidden" name="Sprache" value="{l.upper()}"><input type="hidden" name="Einwilligungstext" value="{E(ALARM_VERSION)}{"" if l == "de" else " in " + l.upper()}: {E(UE.text(ALARM_TEXT, l, "index.html"))}"><input type="hidden" name="Kampagne" value="">
<label>Mobilnummer mit Ländervorwahl *<input name="WhatsApp" type="tel" inputmode="tel" autocomplete="tel" placeholder="+49 170 1234567" pattern="\\+[0-9 ]{{8,20}}" required><small class="hlp">Mit + und Ländervorwahl, z. B. +49, +48, +40, +355</small></label>
<label>Berufsgruppe *<select name="Berufsgruppe" required><option value="">Bitte wählen</option>{"".join(f'<option value="{E(kt)}">{E(kt)}</option>' for k,kt,_ in KATS)}</select></label>
<div><span class="fl">Führerschein / Schein</span><div class="ck">{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">{k}</label>' for k in LICS)}</div></div>
<div class="r2"><label>Wunschregion<input name="Region" placeholder="z. B. Raum Stuttgart oder PLZ 70"></label><label>Umkreis<select name="Umkreis"><option>bis 25 km</option><option selected>bis 50 km</option><option>bis 100 km</option><option>ganz Deutschland</option><option>auch Ausland</option></select></label></div>
<label>Arbeitszeit<select name="Arbeitszeit"><option value="">egal</option><option>Vollzeit</option><option>Teilzeit</option><option>Minijob</option></select></label>
<label class="cons"><input type="checkbox" name="Einwilligung_Jobalarm" value="JA" required><span>{E(ALARM_TEXT)} Details: <a href="datenschutz.html#jobalarm">Datenschutz</a>.</span></label>
<p class="ferr" role="alert" hidden></p>
<button class="btn wa" type="submit">WhatsApp-Jobalarm aktivieren</button>
</form></div></section>"""

VIS = json.load(open(f"{SRC}/visum.json", encoding="utf8"))
def visum_teaser():
    chips = "".join(f'<a class="chip" href="visum/{c["slug"]}.html">{E(c["de"])}</a>' for c in VIS["laender"])
    return f'<section class="himmel" id="visum" style="padding-top:0"><div class="w vt"><h2>Visum-Lotse</h2><p class="lead">Vom Westbalkan zum Fahrerjob in Deutschland – Schritt für Schritt, für jedes Land.</p><div class="chips">{chips}</div></div></section>'

def fs_text(c, T):
    s = T["frei"] if c["fs"]=="frei" else (T["neu"] or T["frei"])
    s = s.replace("{land}", c["de"]).replace("{aus}", c["aus"])
    if c["extra"]: s += T.get(c["extra"],"")
    return s

def visum_country(c, l="de"):
    """Visum-Lotse für ein Land. Texte je Sprache in src/visum.json (t), Namen und Fälle dort unter formen."""
    pfad = f"visum/{c['slug']}.html"; T = VIS["t"][l]; land, aus, stadt = VIS["formen"][l][c["slug"]]; f_ = {**c, "de":land, "aus":aus}
    fs = lambda t: t.replace("{stadt}", stadt).replace("{fs}", fs_text(f_, T)).replace("{sq}", T["sqlang"] if c["slug"] in ("albanien","kosovo","nordmazedonien") else "")
    steps = "".join(f'<li><span class="vn">{i+1}</span><div><h3>{E(h)}</h3><p>{E(fs(txt))}</p></div></li>' for i,(h,txt) in enumerate(T["s"]))
    title = T["title"].replace("{land}", land).replace("{aus}", aus)
    src = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a></li>' for n,u in VIS["quellen"])
    kopf = up(head(title+" | Fahrerjobs direkt", T["intro"].replace("{land}", land).replace("{aus}", aus), pfad))
    if l != "de": kopf = re.sub(r"<title>.*?</title>|<meta (?:name=\"description\"|property=\"og:(?:title|description)\")[^>]*>", lambda m: UE.fertig(m.group(0)), kopf)
    return kopf + nav("../", l, pfad) + "\n<main>" + UE.fertig(f'''{ph(E(title), f'<p class="lead">{E(T["intro"].replace("{land}", land).replace("{aus}", aus))}</p><p class="ctas"><a class="btn y" href="../index.html#bewerben">{E(T["cta"])}</a></p>', f'<a href="../index.html">{E(UE.text("Start", l))}</a> / <a href="index.html">{E(UE.text("Visum-Lotse", l))}</a> / {E(land)}').replace('aria-label="Pfad"', 'aria-label="' + E(UE.text('Pfad', l)) + '"')}
<section><div class="w vg"><ol class="vsteps">{steps}</ol>
<aside><div class="vbox"><h3>{E(T["a45t"])}</h3><p>{E(T["a45"])}</p></div><div class="vbox"><h3>{E(T["wbt"])}</h3><p>{E(T["wb"])}</p></div>
<div class="vbox hl"><p>{E(T["help"])}</p><a class="btn y" href="../index.html#bewerben">{E(T["cta"])}</a></div></aside></div>
<div class="w"><p class="note" style="margin-top:34px">{E(T["disc"].replace("{stand}", VIS["stand"]))}</p><div class="note"><b>{E(T["src"])}:</b><ul class="vsrc">{src}</ul></div></div></section>''') + "</main>" + foot("../", l, pfad)

def visum_index(l="de"):
    T = VIS["t"][l]; F = VIS["formen"][l]; ohne = T["ohne"]
    rows = "".join(f'<tr><td><a href="{c["slug"]}.html">{E(F[c["slug"]][0])}</a></td><td>{E(T["tab"][0] if c["fs"]=="frei" else T["tab"][1])}</td><td>{E(T["bot"].replace("{stadt}", F[c["slug"]][2]))}</td><td><a href="{c["slug"]}.html">{E(T["auf"])}</a></td></tr>' for c in VIS["laender"])
    steps = "".join(f'<li><span class="vn">{i+1}</span><div><h3>{E(h)}</h3><p>{E(txt.replace("{stadt}", ohne[0]).replace("{fs}", ohne[1]).replace("{sq}",""))}</p></div></li>' for i,(h,txt) in enumerate(T["s"]))
    src = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a></li>' for n,u in VIS["quellen"])
    return up(head("Visum-Lotse: Berufskraftfahrer vom Westbalkan nach Deutschland | Fahrerjobs direkt","Schritt für Schritt: Visum, § 24a BeschV, Führerschein-Umschreibung und Code 95 für LKW- und Busfahrer aus Albanien, Kosovo, Bosnien, Serbien, Montenegro und Nordmazedonien.","visum/")) + nav("../", l, "visum/index.html") + '''
<main>''' + ph("Vom Westbalkan ans Steuer", '<p class="lead">Für Fahrer und Arbeitgeber: Was Berufskraftfahrer aus den sechs Westbalkan-Staaten für einen Job in Deutschland brauchen – kurz, geprüft, mit Quellen.</p>', '<a href="../index.html">Start</a> / Visum-Lotse', "Visum-Lotse") + f'''
<section><div class="w"><div class="tbl"><table><thead><tr><th>Land</th><th>Führerschein C/CE/D/DE</th><th>Visum bei</th><th>Lotse</th></tr></thead><tbody>{UE.fertig(rows)}</tbody></table></div>
<div class="vg">{UE.fertig(f'<ol class="vsteps">{steps}</ol>')}<aside>{UE.fertig(f'<div class="vbox"><h3>{E(T["a45t"])}</h3><p>{E(T["a45"])}</p></div><div class="vbox"><h3>{E(T["wbt"])}</h3><p>{E(T["wb"])}</p></div>')}<div class="vbox hl"><p>Arbeitgeber? Wir übernehmen Suche, Unterlagen und Begleitung bis zum Arbeitsbeginn.</p><a class="btn y" href="https://www.ps-personalvermittlung.de/">PS Personalvermittlung</a></div></aside></div>
{UE.fertig(f'<p class="note" style="margin-top:34px">{E(T["disc"].replace("{stand}", VIS["stand"]))}</p><div class="note"><b>{E(T["src"])}:</b><ul class="vsrc">{src}</ul></div>')}</div></section></main>''' + foot("../", l, "visum/index.html")

def _feed_desc(j):
    html_ = f"<p>{E(j['titel'])} – {E(j['tour'])}, {E(j['ort'])}.</p><ul>" + "".join(f"<li>{E(x)}</li>" for x in j["punkte"]) + "</ul>"
    html_ += f"<p>Führerschein: {E(', '.join(j['fuehrerschein']))}. Fahrzeug: {E(j['fahrzeug'])}. Heimkehr: {E(j['heimkehr'])}. Anstellung: {E(j.get('anstellung',''))}. Lohn: {E(j.get('lohn') or 'auf Anfrage')}.</p>"
    html_ += "<p>Bewerben in 60 Sekunden – ohne Konto, in 6 Sprachen.</p>"
    return html_

def write_feeds():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    feed = '<?xml version="1.0" encoding="utf-8"?><source><publisher>Fahrerjobs direkt</publisher><publisherurl>'+SITE+'</publisherurl><lastbuilddate>'+now+'</lastbuilddate>'
    jb = '<?xml version="1.0" encoding="utf-8"?><jobs>'
    for j in JOBS:
        firma = "PS Personalvermittlung" if j["paket"]=="ps" else j["arbeitgeber"]
        url = f"{SITE}stellen/{j['id']}.html"
        d = _feed_desc(j)
        logo = (j["logo"] if j.get("logo","").startswith("http") else SITE+j["logo"]) if j.get("logo") else SITE+"icons/icon-192.png"
        feed += (f'<job><referencenumber><![CDATA[{j["id"]}]]></referencenumber><title><![CDATA[{j["titel"]}]]></title><company><![CDATA[{firma}]]></company>'
                 f'<city><![CDATA[{j["ort"]}]]></city><state><![CDATA[{j["ort"]}]]></state><country><![CDATA[{j["land"]}]]></country>'
                 f'<date>{j["online_seit"]}</date><dateposted><![CDATA[{j["online_seit"]}T00:00:00Z]]></dateposted><expirationdate><![CDATA[{j["online_bis"]}T23:59:00Z]]></expirationdate>'
                 f'<url><![CDATA[{url}]]></url><description><![CDATA[{d}]]></description><jobtype><![CDATA[Full time]]></jobtype><category><![CDATA[Berufskraftfahrer]]></category>'
                 f'<salary><![CDATA[{j.get("lohn") or ""}]]></salary><logo><![CDATA[{logo}]]></logo><isremote><![CDATA[no]]></isremote></job>')
        dm = lambda x: datetime.date.fromisoformat(x).strftime("%d.%m.%Y")
        jb += (f'<job id="{E(j["id"])}"><link><![CDATA[{url}]]></link><name><![CDATA[{j["titel"]}]]></name><region><![CDATA[{j["ort"]}]]></region>'
               f'<salary><![CDATA[{j.get("lohn") or ""}]]></salary><description><![CDATA[{d}]]></description><company><![CDATA[{firma}]]></company>'
               f'<pubdate>{dm(j["online_seit"])}</pubdate><updated>{dm(j["online_seit"])}</updated><expire>{dm(j["online_bis"])}</expire><jobtype>full-time</jobtype></job>')
    open(f"{OUT}/jobs.xml","w",encoding="utf8").write(feed+"</source>")
    open(f"{OUT}/jooble.xml","w",encoding="utf8").write(jb+"</jobs>")

# Seiten, die es in allen sechs Sprachen gibt: Pfad -> Funktion(Sprache). Neue Seiten hier eintragen, dann entstehen sie überall.
def _s(f, *a): return lambda l: f(*a, l)
SPRACHSEITEN = {"index.html": index, "arbeitgeber.html": arbeitgeber, "danke-fahrer.html": _s(danke, "fahrer"), "danke-arbeitgeber.html": _s(danke, "arbeitgeber"),
    **{f"{k}.html": _s(legal, k) for k in ("impressum","datenschutz","agb","zahlung")}, "news.html": newspage, "offline.html": offline, "schild.html": schildpage, "kontakt.html": kontakt,
    **{f"{k}.html": _s(catpage, k) for k in CATPAGES}, "visum/index.html": visum_index, **{f"visum/{c['slug']}.html": _s(visum_country, c) for c in VIS["laender"]}}
if WP.get("aktiv"): SPRACHSEITEN["werben.html"] = werben
if EMPF["aktiv"]: SPRACHSEITEN["empfehlen.html"] = empfehlen
def build():
    if os.path.exists(OUT):
        for n in os.listdir(OUT):
            if n not in KEEP and not n.startswith(".") and not (n.startswith("google") and n.endswith(".html")): (shutil.rmtree if os.path.isdir(f"{OUT}/{n}") else os.remove)(f"{OUT}/{n}")
    os.makedirs(f"{OUT}/stellen", exist_ok=True)
    open(f"{OUT}/style.css","w",encoding="utf8").write(css()); open(f"{OUT}/app.js","w",encoding="utf8").write(js()); shutil.copy(f"{SRC}/orte.txt", f"{OUT}/orte.txt")
    shutil.copytree(f"{SRC}/icons", f"{OUT}/icons"); shutil.copy(f"{SRC}/icons/favicon.ico", f"{OUT}/favicon.ico"); open(f"{OUT}/favicon.svg","w").write(LOGO.replace(' aria-hidden="true"',' xmlns="http://www.w3.org/2000/svg"'))
    if os.path.isdir(f"{SRC}/logos"): shutil.copytree(f"{SRC}/logos", f"{OUT}/logos")
    for d in ("bild","film"): shutil.copytree(f"{SRC}/{d}", f"{OUT}/{d}", dirs_exist_ok=True, ignore=shutil.ignore_patterns("zug.json"))
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import social
    for j in JOBS: social.make(j, f"{OUT}/social", SITE.replace("https://www.","").rstrip("/"))
    man = {"name":"Fahrerjobs direkt – Jobs nur für Fahrer","short_name":"Fahrerjobs","description":"Fahrerjobs: LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger, Kran. Bewerben in 60 Sekunden.","lang":"de","start_url":"./index.html?app=1","scope":"./","id":"./","display":"standalone","orientation":"portrait","background_color":"#FFFFFF","theme_color":"#FFFFFF","categories":["business","productivity"],
      "icons":[{"src":"icons/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icons/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icons/maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}],
      "shortcuts":[{"name":"Jobs ansehen","url":"./index.html#jobs"},{"name":"Bewerben","url":"./index.html#bewerben"},{"name":"Anzeige aufgeben","url":"./arbeitgeber.html#anzeige"}]}
    json.dump(man, open(f"{OUT}/manifest.webmanifest","w",encoding="utf8"), ensure_ascii=False, indent=1)
    open(f"{OUT}/sw.js","w",encoding="utf8").write(open(f"{SRC}/sw.js",encoding="utf8").read().replace("__VER__",VER))
    json.dump(JOBS, open(f"{OUT}/jobs.json","w",encoding="utf8"), ensure_ascii=False, indent=1)
    open(f"{OUT}/upload-ok.html","w").write('<!doctype html><html lang="de"><meta charset="utf-8"><meta name="robots" content="noindex"><title>OK</title>OK</html>')
    UE.SEITEN.update(SPRACHSEITEN); UE.SEITEN.update(f"stellen/{j['id']}.html" for j in JOBS)
    shutil.copy(f"{SRC}/schild.js", f"{OUT}/schild.js")
    def schreib(n, h): os.makedirs(os.path.dirname(f"{OUT}/{n}"), exist_ok=True); open(f"{OUT}/{n}","w",encoding="utf8").write(h)
    for n,f in SPRACHSEITEN.items():
        for l in LANGS: schreib(n if l == "de" else f"{l}/{n}", seite(f(l), n, l))
    for l in LANGS[1:]: schreib(f"{l}/txt.js", txt_js(l))
    for j in JOBS: open(f"{OUT}/stellen/{j['id']}.html","w",encoding="utf8").write(jobpage(j))
    for l in LANGS[1:]:
        os.makedirs(f"{OUT}/{l}/stellen", exist_ok=True)
        for j in JOBS: open(f"{OUT}/{l}/stellen/{j['id']}.html","w",encoding="utf8").write(jobpage(j, l))
    # Sitemap + Job-Feed (für Jobbörsen)
    oeff = ["", *[f"{k}.html" for k in CATPAGES], "kontakt.html", "arbeitgeber.html", "schild.html", *(["werben.html"] if WP.get("aktiv") else []), *(["empfehlen.html"] if EMPF["aktiv"] else []), "news.html", "zahlung.html", "visum/", *[f"visum/{c['slug']}.html" for c in VIS["laender"]]]
    urls = oeff + [f"{l}/{u}" for l in LANGS[1:] for u in oeff] + [f"stellen/{j['id']}.html" for j in JOBS] + [f"{l}/stellen/{j['id']}.html" for l in LANGS[1:] for j in JOBS if i18n.stelle(j, l)]
    open(f"{OUT}/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>" for u in urls)+"</urlset>")
    INDEXNOW_KEY = "6be701a24e5d4d36b41cd4551d2a09fe"  # IndexNow-Schluessel (Bing & Co.), muss im Root bleiben
    open(f"{OUT}/{INDEXNOW_KEY}.txt","w").write(INDEXNOW_KEY)
    open(f"{OUT}/CNAME","w").write((os.environ.get("FJ_CNAME") or "www.fahrerjobs-direkt.de").strip()+"\n")
    open(f"{OUT}/robots.txt","w").write(f"User-agent: *\nAllow: /\nDisallow: /danke-fahrer.html\nDisallow: /danke-arbeitgeber.html\nDisallow: /upload-ok.html\nDisallow: /_quelle/\nSitemap: {SITE}sitemap.xml\n")
    write_feeds()
    for l,x in UE.FEHLT.items(): print(f"uebersetzen.py: {len(x)} Texte ohne Übersetzung in {l}, z. B. {list(x.items())[:2]}")
    for l,k,u in UE.pruefen(): print("uebersetzen.py: Marken passen nicht:", l, k[:80], "->", u[:80])
    if os.environ.get("FJ_FEHLT"): json.dump(UE.FEHLT, open(os.environ["FJ_FEHLT"],"w",encoding="utf8"), ensure_ascii=False, indent=1)
    print("ok", (len(SPRACHSEITEN)+len(JOBS))*len(LANGS), "Seiten")

if __name__ == "__main__": build()

