#!/usr/bin/env python3
"""Baut fahrerjobs-direkt (statische Seite) aus src/ ins Repo-Root (eine Ebene über _quelle/)."""
import json, os, re, shutil, html, datetime, hashlib, urllib.parse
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

PA = CFG.get("ps_aktion", {})
PA_AKTIV = bool(PA.get("aktiv")) and TODAY <= datetime.date.fromisoformat(PA.get("bis", "2000-01-01"))
def _pa_link(p=""):
    l = PA["link"]; return l if l.startswith("http") else p + l
def ps_aktion(p=""):
    if not PA_AKTIV: return ""
    pz = "".join(f'<div{" class=\'st\'" if (x[2] if len(x)>2 else "") else ""}><small>{E(x[0])}</small><b>{E(x[1])}</b></div>' for x in PA["preise"])
    return f'''<div class="psa rv"><div class="psa-l"><div class="eye" style="margin:0 0 10px">{E(PA["eye"])}</div><h3>{E(PA["titel"])}</h3><p>{E(PA["text"])}</p></div>
<div class="psa-r"><div class="psa-p">{pz}</div><a class="btn y" href="{_pa_link(p)}">{E(PA["cta"])} →</a><p class="note">{E(PA["hinweis"])}</p></div></div>'''
def ps_aktion_kachel(p=""):
    if not PA_AKTIV: return ""
    return f'<a class="adx pool" href="{_pa_link(p)}"><span class="ad">Für Arbeitgeber</span><div class="hd"><b>Fahrer für 2.999 € statt 4.999 €</b></div><p>{E(PA["kachel"])}</p><span class="go">{E(PA["cta"])} <span aria-hidden="true">→</span></span></a>'

WA_GRATIS = WA + "?text=" + __import__("urllib.parse").parse.quote("Guten Tag, wir möchten unsere Fahrerstellen gratis bei Fahrerjobs direkt einstellen.\nFirma: \nLink zu unserer Anzeige: ")
def gratis_box():
    if not GRATIS_AKTIV: return ""
    return f'<div class="rv" style="margin:26px 0 0;padding:22px 26px;border:2px solid var(--sig);border-radius:20px;background:linear-gradient(135deg,#221C0A,var(--panel));display:flex;flex-wrap:wrap;gap:16px 24px;align-items:center;justify-content:space-between"><div style="max-width:720px"><div class="eye" style="margin:0 0 6px">Gründer-Aktion · noch {G["noch_frei"]} von {G["plaetze"]} Plätzen frei</div><p style="margin:0;font-size:17px">{E(G["text"])}</p></div><div class="ctas"><a class="btn y" href="{WA_GRATIS}" target="_blank" rel="noopener">Link per WhatsApp schicken</a><a class="btn o" href="arbeitgeber.html?paket=gratis#anzeige">Formular ausfüllen</a></div><p class="note" style="margin:0;flex-basis:100%">Mit dem Zusenden erlauben Sie uns, Text und Logo für Ihre Anzeige zu verwenden. Es gelten unsere <a href="agb.html">AGB</a>.</p></div>'
LANGS = ["de","en","pl","ro","sq","bs"]
LNAME = {"de":"Deutsch","en":"English","pl":"Polski","ro":"Română","sq":"Shqip","bs":"BHS"}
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
LBL_DE = {"fakt":"Fakten komplett","ans":"Antwort in 48 h","lic":"Führerschein","tour":"Tour","home":"Heimkehr","veh":"Fahrzeug","go":"Details & bewerben","top":"TOP-JOB","job":"Stelle","pay":"Lohn","save":"Merken","saved":"Gemerkt","share":"Teilen","cmp":"Vergleichen","all":"Alle {n} Stellen zeigen","mine":"Gemerkte Stellen","rm":"Entfernen","close":"Schließen","max":"Es werden die ersten 3 gemerkten Stellen verglichen."}
LBL_X = {
 "en":{"job":"Job","pay":"Pay","save":"Save","saved":"Saved","share":"Share","cmp":"Compare","all":"Show all {n} jobs","mine":"Saved jobs","rm":"Remove","close":"Close","max":"The first 3 saved jobs are compared."},
 "pl":{"job":"Oferta","pay":"Płaca","save":"Zapisz","saved":"Zapisano","share":"Udostępnij","cmp":"Porównaj","all":"Pokaż wszystkie oferty ({n})","mine":"Zapisane oferty","rm":"Usuń","close":"Zamknij","max":"Porównujemy 3 pierwsze zapisane oferty."},
 "ro":{"job":"Ofertă","pay":"Salariu","save":"Salvează","saved":"Salvat","share":"Distribuie","cmp":"Compară","all":"Arată toate ofertele ({n})","mine":"Oferte salvate","rm":"Șterge","close":"Închide","max":"Se compară primele 3 oferte salvate."},
 "sq":{"job":"Vendi i punës","pay":"Paga","save":"Ruaj","saved":"U ruajt","share":"Shpërndaj","cmp":"Krahaso","all":"Shfaq të gjitha ofertat ({n})","mine":"Ofertat e ruajtura","rm":"Hiq","close":"Mbyll","max":"Krahasohen 3 ofertat e para të ruajtura."},
 "bs":{"job":"Posao","pay":"Plata","save":"Sačuvaj","saved":"Sačuvano","share":"Podijeli","cmp":"Uporedi","all":"Prikaži sve oglase ({n})","mine":"Sačuvani oglasi","rm":"Ukloni","close":"Zatvori","max":"Porede se prva 3 sačuvana oglasa."}}
def lbl(l="de"): return LBL_DE if l == "de" else {**LBL_DE, **LP[l]["lbl"], **LBL_X[l]}
def _svg(d): return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
I_HOME = _svg('<path d="M4 11.5 12 4l8 7.5M6 10v10h12V10M10 20v-6h4v6"/>')
I_LIC = _svg('<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 15c.5-1.6 3.5-1.6 4 0M9 11.6a1.4 1.4 0 1 0 0-2.8 1.4 1.4 0 0 0 0 2.8M14 10h4M14 14h3"/>')
I_VEH = _svg('<path d="M2 6h12v10H2zM14 10h4l4 3.5V16h-8z"/><circle cx="7" cy="18" r="2"/><circle cx="18" cy="18" r="2"/>')
I_TOUR = _svg('<path d="M8 21 10 3M16 21 14 3M12 5v2M12 11v2M12 17v2"/>')
I_SAVE = _svg('<path d="M6 4h12v16l-6-4.5L6 20z"/>')
I_SHARE = _svg('<circle cx="6" cy="12" r="2.5"/><circle cx="17" cy="6" r="2.5"/><circle cx="17" cy="18" r="2.5"/><path d="m8.2 10.8 6.6-3.6M8.2 13.2l6.6 3.6"/>')
def schild(j):
    """Ort -> (große Zeile, kleine Zeile) wie auf einem Ortsschild. Nur vorhandene Angaben."""
    import re
    o = j["ort"].strip(); orte = j.get("google", {}).get("orte") or []
    if len(orte) > 1: return f"{len(orte)} Standorte", ", ".join(x["ort"] for x in orte)
    m = re.match(r"^(.*?)\s*\((.*)\)$", o) or re.match(r"^(.*?) (bei .*)$", o) or re.match(r"^(.*?), (.*)$", o)
    a, b = (m.group(1), m.group(2)) if m else (o, "")
    reg = orte[0].get("region", "") if orte else ""
    return a, " · ".join(x for x in (b, reg if reg != a else "") if x)
def lohn_teile(t):
    """Lohntext -> (Zahl groß, Rest klein). Es wird nichts umgerechnet oder ergänzt."""
    import re
    m = re.match(r"^((?:ab |bis |ca\. )?[\d.,]+(?:\s?–\s?[\d.,]+)? €)\s*(.*)$", t.strip())
    if not m: return t.strip(), ""
    r = re.sub(r"/\s?(Std\.|Stunde)", " pro Stunde", m.group(2)); r = re.sub(r"/\s?Monat", " im Monat", r)
    return m.group(1), r.strip()
def titel_kurz(j): return j["titel"].replace(" (m/w/d)", "")
def heim_stufe(j):
    h = j.get("heimkehr", "").lower()
    return "t" if "täglich" in h else "w" if "wochenende" in h else ""
def kl_noetig(j):
    """Führerscheinklassen für den Abgleich; „C/CE“ im Titel heißt: C genügt."""
    k = [x for x in j["fuehrerschein"] if x not in ("Code 95","ADR","Fahrerkarte")]
    return ["C"] if "C/CE" in j["titel"] else k
def sign_html(j, tag="span"):
    a, b = schild(j)
    return f'<{tag} class="sign{" lang" if len(a) > 13 else ""}"><b>{E(a)}</b>{f"<small>{E(b)}</small>" if b else ""}</{tag}>'
def tools(j, L, p=""):
    return f'<span class="tls"><button type="button" class="tl sv" data-save="{E(j["id"])}" aria-pressed="false" aria-label="{E(L["save"])}: {E(titel_kurz(j))}, {E(schild(j)[0])}">{I_SAVE}<span>{E(L["save"])}</span></button><button type="button" class="tl" data-share="{E(j["id"])}" aria-label="{E(L["share"])}: {E(titel_kurz(j))}, {E(schild(j)[0])}">{I_SHARE}<span>{E(L["share"])}</span></button></span>'
def job_card(j, p="", l="de"):
    L = lbl(l); z, r = lohn_teile(j["lohn"]); num = any(c.isdigit() for c in z)
    if not num and l == "de" and "lohn" not in z.lower(): z = "Lohn " + z[0].lower() + z[1:]
    top = f'<span class="tp">{E(L["top"])}</span>' if j.get("top") and j.get("paket") != "ps" else ""  # nur gebuchte Top-Plätze
    f = lambda ic, k, v: f'<li>{ic}<span><small>{E(k)}</small><b>{E(v)}</b></span></li>'
    logo = f'<img class="lgo" src="{E(j["logo"] if j["logo"].startswith("http") else p + j["logo"])}" alt="" loading="lazy">' if j.get("logo") else ""
    return f'''<article class="jc" data-id="{E(j["id"])}" data-bis="{E(j.get("online_bis",""))}" data-seit="{E(j.get("online_seit",""))}" data-cat="{E(j["kategorie"])}" data-heim="{heim_stufe(j)}" data-lohn="{1 if num else 0}" data-kl="{E(",".join(kl_noetig(j)))}" data-zu="{E(",".join(x for x in j["fuehrerschein"] if x in ("Code 95","ADR")))}">
{sign_html(j)}{top}<div class="bd"><h3><a href="{p}stellen/{E(j["id"])}.html">{E(j["titel"])}</a></h3>
<p class="py{"" if num else " no"}"><b>{E(z)}</b> <span>{E(r)}</span></p>
<ul class="fx">{f(I_HOME, L["home"], j["heimkehr"])}{f(I_TOUR, L["tour"], j["tour"])}{f(I_LIC, L["lic"], " + ".join(j["fuehrerschein"]))}{f(I_VEH, L["veh"], j["fahrzeug"])}</ul>
<p class="mt" hidden></p>
<p class="ag">{logo}{E(j["arbeitgeber"])}{" · " + E(L["ans"]) if j.get("antwort48") else ""}</p>
<div class="ft"><span class="go">{E(L["go"])} <span aria-hidden="true">→</span></span>{tools(j, L, p)}</div></div></article>'''
def job_list(js, p="", l="de"): return "\n".join(job_card(j, p, l) for j in sorted(js, key=lambda j: (bool(j.get("top")) and j.get("paket") != "ps", bool(j.get("top"))), reverse=True))
def fmt_d(d): y,m,t = d.split("-"); return f"{t}.{m}.{y}"
def news_cards(items, p=""):
    return "".join(f'''<article class="nw rv"><div class="nw-m"><time datetime="{n["datum"]}">{fmt_d(n["datum"])}</time><span>{E(n["tag"])}</span></div><h3>{E(n["titel"])}</h3><p>{E(n["text"])}</p><a href="{E(n["url"])}" target="_blank" rel="noopener nofollow">Quelle: {E(n["quelle"])} ↗</a></article>''' for n in items)
E = html.escape
VER = hashlib.md5((open(f"{SRC}/style.css","rb").read()+open(f"{SRC}/app.js","rb").read())).hexdigest()[:8]

MARK = '<path d="M440 110 500 126 378 578 318 562Z M525 126 583 110 706 562 648 578Z M488 180h49v82h-49Z M488 323h49v82h-49Z M488 468h49v82h-49Z"/>'
LOGO = '<svg viewBox="0 0 1024 1024" aria-hidden="true"><rect width="1024" height="1024" rx="200" fill="#FFC21A"/><g fill="#111" transform="translate(512 512) scale(1.32) translate(-512 -344)">'+MARK+'</g></svg>'
KATS = [("lkw","LKW","C · CE · Code 95"),("bus","Bus","D · DE · Linie & Reise"),("zustellung","Zustellung & Transporter","B · Kurier & Paket"),
        ("stapler","Stapler","Staplerschein · Lager"),("taxi","Taxi","B + P-Schein"),("krankentransport","Krankentransport","B + P-Schein · Sanität"),
        ("bagger","Bagger","Baumaschinen · Erdbau"),("kran","Kran","Kranschein · Mobil- & Turmkran")]
LICS = ["B","C1","C","CE","D","DE","Code 95","ADR","P-Schein","Staplerschein","Kranschein","Baumaschinen"]
def hero_d(eye, h1a, h1b, sub, ctas, p="", h2="#suche"):
    """Signal-Hero: echtes LKW-Video in der Schrift FAHRERJOBS, Scroll-Flug durch das O ins Kinobild (Canvas in app.js)."""
    return f"""<section class="hx" id="hx"><div class="stk">
<video id="hv" muted playsinline loop preload="auto" poster="{p}media/lkw.jpg" data-src="{p}media/lkw-1280.mp4" data-src-m="{p}media/lkw-m.mp4" aria-label="LKW auf der Autobahn"></video>
<canvas id="hcv" aria-hidden="true"></canvas><div class="hshade" id="hshade"></div><div class="hbar t" id="hbt"></div><div class="hbar b" id="hbb"></div>
<div class="hl1" id="hl1"><div><p>{E(eye)}</p><div class="acts"><a class="btn k2" href="#jobs">{E(ctas[0])}</a><a class="btn o2" href="#alarm">{E(ctas[2])}</a></div></div><div class="hint" aria-hidden="true"><i></i>Scrollen</div></div>
<div class="hcnt" id="hcnt"><b>{len(JOBS)}</b><span>offene Stellen</span></div>
<div class="hl2" id="hl2"><p class="pre">Fahrerjobs direkt</p><h1><span class="ln"><span id="h1a">{E(h1a)}</span></span><span class="ln"><span id="h1b">{E(h1b)}</span></span></h1>
<p class="sub">{E(sub)}</p><div class="acts"><a class="btn y" href="#jobs">{E(ctas[0])}</a><a class="btn g" href="{h2}">{E(ctas[1])}</a><a class="btn wa" href="#alarm">{E(ctas[2])}</a></div></div>
<button class="vbtn" type="button" id="hvb" hidden>Video anhalten</button>
</div></section>"""
def job_band():
    t = "".join(f'<span>{E(j["titel"].split(" (")[0])} · {E(j["ort"].split(" (")[0])}<b>{E(j["lohn"])}</b></span>' for j in JOBS[:10])
    return f'<div class="jband" aria-hidden="true"><div>{t}{t}</div></div>'

def head(title, desc, path="", extra=""):
    return f'''<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{MEDIA}lkw.jpg"><meta name="theme-color" content="#090B0E">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/icons/icon-192.png" type="image/png" sizes="192x192"><link rel="icon" href="/icons/favicon-32.png" type="image/png" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/anton.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="style.css?v={VER}"><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icons/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Fahrerjobs"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">{extra}</head><body>'''

def nav(prefix=""):
    p = prefix
    return f'''<header class="nav" id="nav"><div class="w">
<a class="logo" href="{p}index.html" aria-label="Fahrerjobs direkt – Startseite">{LOGO}<span class="wm"><b>FAHRERJOBS</b><b>DIREKT</b></span></a>
<button class="burger" id="burger" aria-label="Menü öffnen" aria-expanded="false" aria-controls="menu"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 7h18M3 12h18M3 17h18"/></svg></button>
<nav id="menu"><a href="{p}index.html#jobs">Jobs</a><a href="{p}index.html#bewerben">Für Fahrer</a><a href="{p}arbeitgeber.html">Für Arbeitgeber</a><a href="{p}arbeitgeber.html#preise">Preise</a><a href="{p}werben.html">Werbung</a><a href="{p}news.html">News</a><button class="inst" type="button" data-inst hidden>App laden</button><a class="btn y" href="{p}arbeitgeber.html#anzeige">Stellenanzeige aufgeben</a></nav>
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
def wa_fab():
    return f'<a class="wa-fab" href="{WA}?text=' + urllib.parse.quote("Hallo, ich habe eine Frage zu Fahrerjobs direkt.") + f'" target="_blank" rel="noopener" aria-label="WhatsApp: {TEL}"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="{_brand("whatsapp")}"/></svg></a>'

def foot(p=""):
    y = datetime.date.today().year
    return f'''<footer><div class="w"><div><a class="logo" href="{p}index.html">{LOGO}<span class="wm"><b>FAHRERJOBS</b><b>DIREKT</b></span></a>
<p style="max-width:420px">Das Stellenportal nur für Fahrer – LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran. Ein Angebot von PS Personalvermittlung, Sulzfeld.</p>
<p>© {y} PS Personalvermittlung · Inhaber Kemalj Sait</p></div>
<div><nav><a href="{p}index.html#jobs">Jobs</a><a href="{p}lkw-fahrer-jobs.html">LKW-Fahrer Jobs</a><a href="{p}busfahrer-jobs.html">Busfahrer Jobs</a><a href="{p}zustellfahrer-jobs.html">Zustellfahrer Jobs</a><a href="{p}arbeitgeber.html">Arbeitgeber</a><a href="{p}schild.html">Ortsschild-Generator</a><a href="{p}impressum.html">Impressum</a><a href="{p}datenschutz.html">Datenschutz</a><a href="{p}werben.html">Werbung schalten</a><a href="{p}agb.html">AGB</a><a href="{p}zahlung.html">Zahlung &amp; Erstattung</a><a href="{p}visum/index.html">Visum-Lotse</a><a href="https://www.ps-personalvermittlung.de/">PS Personalvermittlung</a><a href="{p}kontakt.html">Kontakt</a><button type="button" class="lnk" data-cookie>Cookie-Einstellungen</button></nav>
<p><a href="tel:{TEL.replace(' ','')}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a> · <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></p><div class="soc">{social_links()}</div><p class="lng">{" · ".join(f'<a href="{p}{"" if l=="de" else l+"/"}index.html" hreflang="{l}">{LNAME[l]}</a>' for l in LANGS)}</p></div></div>
<div class="w pays"><span class="pl">Sicher bezahlen</span>{pay_badges()}<span class="pl">Für Fahrer immer kostenlos.</span></div></footer>{wa_fab()}
<div class="ios" id="iosHint" hidden role="dialog" aria-label="App installieren"><div><b>App auf den Home-Bildschirm</b><p>Tippe unten auf <span class="sh" aria-label="Teilen">⬆︎</span> <b>Teilen</b> und dann auf <b>„Zum Home-Bildschirm“</b>.</p><button type="button" class="btn y" id="iosOk">Verstanden</button></div></div>
<script>window.SWP="{p}";window.FJ_TIKTOK={json.dumps(CFG.get("tracking",{}).get("tiktok_pixel",""))};window.FJ_GADS={json.dumps(CFG.get("tracking",{}).get("google_ads",""))};window.FJ_GADS_CONV={json.dumps(CFG.get("tracking",{}).get("google_ads_conversion",""))};</script><script src="{p}app.js?v={VER}"></script></body></html>'''

# ---------------- Bewerbungsformular (mehrsprachig) ----------------
EU = ["Belgien","Bulgarien","Dänemark","Deutschland","Estland","Finnland","Frankreich","Griechenland","Irland","Italien","Kroatien","Lettland","Litauen","Luxemburg","Malta","Niederlande","Österreich","Polen","Portugal","Rumänien","Schweden","Slowakei","Slowenien","Spanien","Tschechien","Ungarn","Zypern"]
WB = ["Albanien","Bosnien und Herzegowina","Kosovo","Montenegro","Nordmazedonien","Serbien"]
def opts(lst): return "".join(f'<option>{c}</option>' for c in lst)
COUNTRY_SELECT = f'<option value="">–</option><optgroup label="EU">{opts(EU)}</optgroup><optgroup label="Westbalkan">{opts(WB)}</optgroup><optgroup label="Weitere"><option>Vereinigtes Königreich</option></optgroup><option value="anderes">Anderes Land</option>'

APPLY = f'''<form class="f rv" id="apply" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data" novalidate>
<div class="langs" role="group" aria-label="Sprache">
<button type="button" data-l="de" aria-pressed="true">Deutsch</button><button type="button" data-l="en" aria-pressed="false">English</button><button type="button" data-l="pl" aria-pressed="false">Polski</button><button type="button" data-l="ro" aria-pressed="false">Română</button><button type="button" data-l="sq" aria-pressed="false">Shqip</button><button type="button" data-l="bs" aria-pressed="false">BHS / Srpski</button></div>
<input type="hidden" name="_subject" value="Neue Bewerbung (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<input type="hidden" name="Quelle" value="fahrerjobs-direkt.de"><input type="hidden" name="Sprache" value="DE"><input type="hidden" name="Job" value="Initiativ">
<label><span data-t="name">Vor- und Nachname *</span><input name="Name" autocomplete="name" required></label>
<div class="r2"><label><span data-t="tel">Telefon / WhatsApp *</span><input name="Telefon" type="tel" inputmode="tel" autocomplete="tel" placeholder="+49 …" required></label>
<label><span data-t="mail">E-Mail (optional)</span><input name="email" type="email" autocomplete="email"></label></div>
<div><span class="note" data-t="lic" style="font-weight:700;color:#D5DBE4">Führerschein &amp; Nachweise</span><div class="ck" style="margin-top:8px">
{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">{k}</label>' for k in ["B","C1","C","CE","D","DE","Code 95","ADR","Fahrerkarte","P-Schein","Staplerschein","Kranschein","Baumaschinen"])}</div></div>
<div class="r2"><label><span data-t="exp">Berufserfahrung als Fahrer</span><select name="Erfahrung"><option value="">–</option><option>unter 1 Jahr</option><option>1–3 Jahre</option><option>3–10 Jahre</option><option>über 10 Jahre</option></select></label>
<label><span data-t="de">Deutschkenntnisse</span><select name="Deutsch"><option value="">–</option><option>keine</option><option>A1</option><option>A2</option><option>B1</option><option>B2 oder besser</option></select></label></div>
<div class="r2"><label><span data-t="live">Ich wohne in *</span><select name="Wohnland" required>{COUNTRY_SELECT}</select></label>
<label><span data-t="nat">Staatsangehörigkeit *</span><select name="Staatsangehoerigkeit" required>{COUNTRY_SELECT}</select></label></div>
<p class="note" id="geo" hidden style="color:#FFB4A0;font-weight:700" data-t="geo">Wir vermitteln aktuell nur Fahrer mit Wohnsitz oder Staatsangehörigkeit in der EU, im Westbalkan oder im Vereinigten Königreich.</p>
<label><span data-t="tour">Wunsch</span><select name="Wunsch"><option value="">–</option><option>Nahverkehr – jeden Abend zu Hause</option><option>Fernverkehr</option><option>Linienbus / Reisebus</option><option>Zustellung / Kurier</option><option>Staplerfahrer</option><option>Taxifahrer</option><option>Krankentransport</option><option>Baggerfahrer</option><option>Kranfahrer</option><option>Egal – Hauptsache guter Job</option></select></label>
<div class="r2"><label class="file"><span data-t="cv">Lebenslauf (optional)</span><input type="file" name="Lebenslauf" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png,.heic"></label>
<label class="file"><span data-t="lf">Führerschein-Foto (optional)</span><input type="file" name="Fuehrerschein_Foto" accept=".pdf,.jpg,.jpeg,.png,.heic"></label></div>
<label class="cons"><input type="checkbox" name="JobAlarm" value="JA"><span data-t="alarm">Ja, schickt mir neue passende Jobs per WhatsApp (Job-Alarm, jederzeit abbestellbar).</span></label>
<label class="cons"><input type="checkbox" name="Einwilligung" value="JA" required><span data-t="cons">Ich bin einverstanden, dass PS Personalvermittlung meine Angaben speichert, mir passende Fahrerjobs vorschlägt und ein anonymisiertes Profil (ohne Name, Kontaktdaten und Foto) an Arbeitgeber zeigt. Meine Kontaktdaten gibt es erst nach meinem OK. Kostenlos für mich. Widerruf jederzeit per Nachricht. Details: Datenschutz.</span></label>
<button class="btn y" type="submit" data-t="send">Bewerbung abschicken →</button>
<p class="note" data-t="free">100 % kostenlos für Fahrer. Kein Konto, kein Passwort.</p></form>'''

I18N = {
 "en":{"alarm":"Yes, send me new matching jobs via WhatsApp (job alert, cancel any time).","name":"First and last name *","tel":"Phone / WhatsApp *","mail":"Email (optional)","lic":"Licence & documents","exp":"Experience as a driver","de":"German level","live":"I live in *","nat":"Nationality *","geo":"We currently only place drivers who live in or are citizens of the EU, the UK or the Western Balkans.","tour":"Preference","cv":"CV (optional)","lf":"Photo of driving licence (optional)","cons":"I agree that PS Personalvermittlung stores my data, suggests suitable driver jobs and shows an anonymous profile (no name, contact details or photo) to employers. My contact details are only shared after my OK. Free for me. I can withdraw at any time.","send":"Send application →","free":"100 % free for drivers. No account, no password."},
 "pl":{"alarm":"Tak, wysyłajcie mi nowe pasujące oferty przez WhatsApp (można zrezygnować w każdej chwili).","name":"Imię i nazwisko *","tel":"Telefon / WhatsApp *","mail":"E-mail (opcjonalnie)","lic":"Prawo jazdy i dokumenty","exp":"Doświadczenie jako kierowca","de":"Znajomość niemieckiego","live":"Mieszkam w *","nat":"Obywatelstwo *","geo":"Obecnie pośredniczymy tylko kierowcom z UE, Wielkiej Brytanii lub Bałkanów Zachodnich.","tour":"Preferencje","cv":"CV (opcjonalnie)","lf":"Zdjęcie prawa jazdy (opcjonalnie)","cons":"Zgadzam się, aby PS Personalvermittlung przechowywała moje dane, proponowała mi oferty i pokazywała pracodawcom anonimowy profil (bez imienia, kontaktu i zdjęcia). Dane kontaktowe tylko za moją zgodą. Bezpłatnie. Mogę w każdej chwili odwołać zgodę.","send":"Wyślij zgłoszenie →","free":"100 % za darmo dla kierowców. Bez konta i hasła."},
 "ro":{"alarm":"Da, trimiteți-mi joburi noi potrivite pe WhatsApp (mă pot dezabona oricând).","name":"Nume și prenume *","tel":"Telefon / WhatsApp *","mail":"E-mail (opțional)","lic":"Permis și documente","exp":"Experiență ca șofer","de":"Nivel de germană","live":"Locuiesc în *","nat":"Cetățenie *","geo":"Momentan plasăm doar șoferi din UE, din Regatul Unit sau din Balcanii de Vest.","tour":"Preferință","cv":"CV (opțional)","lf":"Fotografie permis (opțional)","cons":"Sunt de acord ca PS Personalvermittlung să-mi păstreze datele, să-mi propună locuri de muncă și să arate angajatorilor un profil anonim (fără nume, contact și fotografie). Datele de contact doar cu acordul meu. Gratuit. Pot retrage acordul oricând.","send":"Trimite candidatura →","free":"100 % gratuit pentru șoferi. Fără cont, fără parolă."},
 "sq":{"alarm":"Po, më dërgoni punë të reja të përshtatshme në WhatsApp (mund të çregjistrohem kur të dua).","name":"Emri dhe mbiemri *","tel":"Telefon / WhatsApp *","mail":"E-mail (opsionale)","lic":"Patenta dhe dokumentet","exp":"Përvoja si shofer","de":"Niveli i gjermanishtes","live":"Jetoj në *","nat":"Shtetësia *","geo":"Aktualisht ndërmjetësojmë vetëm shoferë nga BE, Mbretëria e Bashkuar ose Ballkani Perëndimor.","tour":"Dëshira","cv":"CV (opsionale)","lf":"Foto e patentës (opsionale)","cons":"Pajtohem që PS Personalvermittlung të ruajë të dhënat e mia, të më propozojë punë dhe t'u tregojë punëdhënësve një profil anonim (pa emër, kontakt dhe foto). Kontakti vetëm me miratimin tim. Falas. Mund ta tërheq pëlqimin në çdo kohë.","send":"Dërgo aplikimin →","free":"100 % falas për shoferët. Pa llogari, pa fjalëkalim."},
 "bs":{"alarm":"Da, šaljite mi nove odgovarajuće poslove preko WhatsAppa (odjava bilo kada).","name":"Ime i prezime *","tel":"Telefon / WhatsApp *","mail":"E-mail (opciono)","lic":"Vozačka dozvola i dokumenti","exp":"Iskustvo kao vozač","de":"Znanje njemačkog","live":"Živim u *","nat":"Državljanstvo *","geo":"Trenutno posredujemo samo vozačima iz EU, Ujedinjenog Kraljevstva ili Zapadnog Balkana.","tour":"Želja","cv":"Biografija (opciono)","lf":"Fotografija vozačke (opciono)","cons":"Slažem se da PS Personalvermittlung čuva moje podatke, predlaže mi poslove i poslodavcima prikazuje anonimni profil (bez imena, kontakta i slike). Kontakt samo uz moju saglasnost. Besplatno. Saglasnost mogu povući bilo kada.","send":"Pošalji prijavu →","free":"100 % besplatno za vozače. Bez naloga i lozinke."}}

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

def index():
    p = CFG["preise"]
    kc = {k: sum(1 for j in JOBS if j["kategorie"]==k) for k,_,_ in KATS}
    return head("Fahrerjobs direkt – LKW-, Bus-, Taxi-, Stapler- und Kranfahrer-Jobs | Nur Fahrer", "Das Jobportal nur für Fahrer: LKW CE, Bus D, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran. Bewerben in 60 Sekunden per Handy – kostenlos, ohne Konto. Für Arbeitgeber: Stellenanzeige ab "+p["start"]["preis"]+" €.", "", hreflang() + org_ld()) + nav() + f'''
<main>
{hero_d("Das Jobportal nur für Fahrer: LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran. Lohn, Tour und Heimkehr auf einen Blick.", "Dein nächster Job", "wartet schon.", "Finde passende Fahrerjobs. Direkt. Einfach. Ohne unnötige Umwege.", ["Jobs entdecken","Passenden Job finden","WhatsApp-Jobalarm aktivieren"])}
{job_band()}

<section id="suche" class="s-suche"><div class="w">
<h2 class="rv">Wann willst du <em>zu Hause sein?</em></h2>
<div class="heim rv" id="heim" role="group" aria-label="Wann willst du zu Hause sein?"><button type="button" data-h="t" aria-pressed="false">{I_HOME}<b>Jeden Abend</b><span><i></i> Stellen</span></button><button type="button" data-h="w" aria-pressed="false">{I_TOUR}<b>Spätestens am Wochenende</b><span><i></i> Stellen</span></button><button type="button" data-h="" aria-pressed="true">{I_VEH}<b>Egal, Hauptsache fahren</b><span><i></i> Stellen</span></button></div>
<div class="con rv" role="search">
<div class="cf"><span class="fl" id="lk">Berufsgruppe</span><div class="seg" id="cat" role="group" aria-labelledby="lk"><button type="button" aria-pressed="true" data-c="">Alle <i>{len(JOBS)}</i></button>{"".join(f'<button type="button" aria-pressed="false" data-c="{k}">{E(t)} <i>{kc[k]}</i></button>' for k,t,_ in KATS if kc[k])}</div></div>
<div class="cf"><span class="fl" id="ll">Dein Führerschein / Schein</span><div class="chips" id="licChips" role="group" aria-labelledby="ll">{"".join(f'<button class="chip" type="button" aria-pressed="false" data-lic="{k}">{k}</button>' for k in ["B","C1","C","CE","D","DE","ADR","Code 95"])}</div></div>
<div class="cf r-in"><label class="fl" for="q">Einsatzort oder Stichwort</label><input class="search" id="q" type="search" placeholder="z. B. Hannover, Berlin, Polen, Container"></div>
<div class="cf r-tg"><label class="tog"><input type="checkbox" id="lohn"> Nur mit Lohnangabe</label></div>
<a class="btn y hits" href="#jobs"><b id="hits">{len(JOBS)}</b> passende Stellen ansehen</a>
</div></div></section>

<section id="jobs" class="s-jobs"><div class="w">
<div class="sh rv"><h2>Aktuelle <em>Stellenangebote.</em></h2><p class="note">Ort, Lohn und Heimkehr zuerst. Abgelaufene Anzeigen verschwinden automatisch.</p></div>
<div class="sbar" id="sbar" hidden><p id="smsg" role="status"></p><button type="button" class="btn o" id="ssave">Suche merken</button></div>
<div class="jobs" id="joblist">{job_list(JOBS)}</div>
</div></section>

{partner_block()}

<section class="s-why"><div class="w">
<h2 class="rv">Warum <em>Fahrerjobs direkt?</em></h2>
<div class="why">
<div class="rv"><h3>Nur Fahrer</h3><p>Keine Bürojobs. Nur Stellen, bei denen du fährst oder eine Maschine bedienst – LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran.</p></div>
<div class="rv"><h3>Fakten zuerst</h3><p>Lohn, Führerschein, Tour, Heimkehr und Fahrzeug stehen auf jeder Stelle – bevor du dich bewirbst.</p></div>
<div class="rv"><h3>In 60 Sekunden beworben</h3><p>Name, Nummer, Führerschein – fertig. Kein Konto, kein Lebenslauf nötig. In 6 Sprachen.</p></div>
<div class="rv"><h3>Gemacht fürs Handy</h3><p>Stellen ansehen, filtern und bewerben direkt auf dem Smartphone – auch als App auf dem Startbildschirm.</p></div>
</div></div></section>

<section class="s-prof"><div class="w prof">
<div class="rv"><h2>Dein Profil. <em>Deine Kontrolle.</em></h2>
<p class="lead">Nach deiner Bewerbung sehen Arbeitgeber nur ein anonymes Fahrerprofil: Führerschein, Erfahrung, Sprachen, Verfügbarkeit und Wunschregion. Name, Telefonnummer, Foto und Lebenslauf bleiben bei uns – bis du einem Arbeitgeber zustimmst.</p>
<p><a class="btn y" href="#bewerben">Profil in 60 Sekunden anlegen</a></p></div>
<figure class="pcard rv" aria-label="Beispiel eines anonymen Fahrerprofils"><figcaption>Beispiel – so sieht ein anonymes Profil aus (keine echte Person)</figcaption>
<div class="pc-h"><span class="pc-av" aria-hidden="true"></span><div><b>LKW-Fahrer CE</b><span class="red" aria-label="Name verborgen"></span></div><span class="pc-ok">Code 95</span></div>
<dl><div><dt>Führerschein</dt><dd>CE · Code 95 · Fahrerkarte</dd></div><div><dt>Erfahrung</dt><dd>3–10 Jahre</dd></div><div><dt>Sprachen</dt><dd>Deutsch A2 · Englisch</dd></div><div><dt>Verfügbar</dt><dd>ab sofort</dd></div><div><dt>Wunschregion</dt><dd>Nahverkehr, Raum Stuttgart</dd></div><div><dt>Kontakt</dt><dd><span class="red"></span> erst nach deinem OK</dd></div></dl>
</figure></div></section>

{jobalarm_block()}

<section class="s-app" id="app"><div class="w app2">
<div class="rv"><h2>Deine Jobs. Dein Smartphone. <em>Deine nächste Chance.</em></h2>
<p class="lead">Fahrerjobs direkt läuft wie eine App: aufs Handy legen, mit einem Tipp öffnen, Stellen ansehen und bewerben. Keine Anmeldung, kein App-Store.</p>
<div class="instx"><button class="btn y" type="button" data-inst hidden>App installieren</button>
<div class="how"><div><b>iPhone (Safari)</b><span>Unten auf „Teilen“ tippen, dann „Zum Home-Bildschirm“.</span></div><div><b>Android (Chrome)</b><span>Menü ⋮ öffnen, dann „App installieren“ oder „Zum Startbildschirm“.</span></div></div></div></div>
<div class="phone rv" aria-hidden="true"><div class="ph-s"><div class="ph-t">{LOGO}<span class="wm"><b>FAHRERJOBS</b><b>DIREKT</b></span></div>{"".join(f'<div class="ph-j"><b>{E(j["titel"].split(" (")[0])}</b><span>{E(j["ort"].split(" (")[0])}</span><i>{E(j["lohn"])}</i></div>' for j in JOBS[:4])}</div></div>
</div></section>

<section class="news-s" style="padding-top:0"><div class="w">
<div class="eye rv">Aktuell</div><h2 class="rv">Was Fahrer <em>wissen müssen.</em></h2>
<p class="lead rv" style="margin-top:18px">Maut, Führerschein, Visum, Arbeitsmarkt – täglich geprüft, kurz erklärt, mit Quelle.</p>
<div class="news">{news_cards(NEWS[:3])}</div>
<p class="rv" style="margin-top:26px"><a class="btn o" href="news.html">Alle Meldungen →</a></p></div></section>

{visum_teaser("de")}
<section id="bewerben" style="background:var(--asph)"><div class="w ap">
<div><div class="eye rv">Für Fahrer</div><div class="clock rv">60<span>s</span></div>
<h2 class="rv" style="font-size:clamp(36px,4.6vw,64px);margin:18px 0">Kein Konto. <em>Kein Stress.</em></h2>
<p class="lead rv">Füll das Formular aus – wir melden uns per WhatsApp oder Telefon und zeigen dir passende Stellen. Dein Name und deine Nummer gehen nur mit deinem OK an einen Arbeitgeber.</p>
<p class="note rv" style="margin-top:18px">Aktuell für Fahrer mit Wohnsitz oder Staatsangehörigkeit in der EU, im Vereinigten Königreich oder im Westbalkan (Albanien, Bosnien und Herzegowina, Kosovo, Montenegro, Nordmazedonien, Serbien).</p>
<p class="rv" style="margin-top:22px"><a class="btn o" href="{WA}?text=Hallo%2C%20ich%20bin%20Fahrer%20und%20suche%20einen%20Job." target="_blank" rel="noopener">Lieber direkt per WhatsApp</a></p></div>
{APPLY}
</div></section>

<section><div class="w">
<div class="eye rv">Für Arbeitgeber</div><h2 class="rv">Fahrer finden. <em>Ohne Streuverlust.</em></h2>
<p class="lead rv" style="margin-top:20px">Ihre Anzeige erreicht nur Fahrer – keine Bürobewerber. In 3 Minuten aufgegeben, nach Zahlung automatisch online.</p>
{pricing()}
<p class="rv" style="margin-top:30px"><a class="btn y" href="arbeitgeber.html#anzeige">Jetzt Stellenanzeige aufgeben →</a></p>
{schild_teaser()}
<div class="wteaser rv"><div><h3>Werbung schalten</h3><p>Krankenkasse, Versicherung, Fahrschule oder Werkstatt? Erreichen Sie Berufskraftfahrer genau dort, wo sie nach Jobs suchen – mit einer Werbefläche auf Fahrerjobs direkt.</p></div><a class="btn o" href="werben.html">Werbeplatz buchen</a></div>
{ps_aktion()}
</div></section>

<section style="padding-top:0"><div class="w"><h2 class="rv">Häufige <em>Fragen.</em></h2>
<div class="faq rv">
<details><summary>Kostet mich als Fahrer etwas?</summary><p>Nein. Für Fahrer ist alles kostenlos – Bewerbung, Beratung und Vermittlung.</p></details>
<details><summary>Wer sieht meine Daten?</summary><p>Arbeitgeber sehen nur ein anonymes Profil: Führerschein, Erfahrung, Sprachen, Region. Name und Telefonnummer gibt es erst, wenn du zustimmst.</p></details>
<details><summary>Wie funktioniert der WhatsApp-Jobalarm?</summary><p>Du trägst deine Nummer und deine Wünsche ein. Geht eine neue passende Stelle online, bekommst du eine WhatsApp-Nachricht. Mit „STOP“ meldest du dich jederzeit ab.</p></details>
<details><summary>Gibt es eine App?</summary><p>Ja. Du kannst Fahrerjobs direkt über den Browser auf deinen Startbildschirm legen und wie eine App nutzen – ohne App-Store.</p></details>
<details><summary>Welche Fahrerjobs gibt es?</summary><p>LKW (C, CE), Bus (D, DE), Zustellung und Transporter (B), Taxi und Krankentransport (P-Schein), Stapler, Bagger und Kran. Neue Berufsgruppen zeigen wir, sobald dort Stellen online sind.</p></details>
<details><summary>Ich komme aus dem Westbalkan oder aus Großbritannien – geht das?</summary><p>Ja. Wir vermitteln Fahrer aus der EU, dem Westbalkan und Großbritannien und helfen bei Visum, Anerkennung des Führerscheins und Code 95.</p></details>
<details><summary>Wie schnell ist eine Anzeige online?</summary><p>Nach der Zahlung prüfen wir die Anzeige kurz und schalten sie in der Regel am selben Werktag frei.</p></details>
</div></div></section>

<section id="kontakt" style="padding-top:0"><div class="w"><div class="eye rv">Kontakt</div><h2 class="rv">Ihr direkter <em>Ansprechpartner.</em></h2>
<img src="logos/kemalj-fahrerjobs-direkt.jpg" srcset="logos/kemalj-fahrerjobs-direkt-836.jpg 836w, logos/kemalj-fahrerjobs-direkt.jpg 1672w" sizes="(max-width: 1100px) 100vw, 1100px" width="1672" height="941" loading="lazy" alt="Kemalj Sait, Inhaber von PS Personalvermittlung und Fahrerjobs direkt – Ihr nächster Job beginnt hier." style="display:block;width:100%;height:auto;border-radius:14px">
<p style="margin-top:22px"><b>Kemalj Sait</b> · Inhaber PS Personalvermittlung · Fahrerjobs direkt<br><a href="tel:{TEL.replace(' ','')}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a></p>
<p style="margin-top:14px"><a class="btn y" href="{WA}" target="_blank" rel="noopener">Per WhatsApp schreiben</a> <a class="btn o" href="kontakt.html">Alle Kontaktwege</a></p></div></section>
<section style="padding-top:0"><div class="w"><div class="cta rv"><h2>Fahrer gesucht?<br>Hier sind sie.</h2><a class="btn" href="arbeitgeber.html#anzeige">Anzeige aufgeben →</a></div></div></section>
</main>
<script>window.JOBS={json.dumps(JOBS,ensure_ascii=False)};window.I18N={json.dumps(I18N,ensure_ascii=False)};window.LBL={json.dumps(LBL_DE,ensure_ascii=False)};window.ADS={json.dumps(wp_ads("liste"),ensure_ascii=False)};</script>''' + foot()

def spot_card():
    if not WERBUNG_AKTIV: return ""
    w = CFG["werbung"]
    return f'''<div class="abo spot rv"><div class="abo-l"><span class="tag">Werbung für Arbeitgeber</span><h3>Als Top-Arbeitgeber <em>sichtbar.</em></h3><p class="lead">{E(w["kurz"])}</p></div>
<div class="abo-r"><span class="nm">{w["name"]}</span><div class="pz"><b>{w["preis"]} €</b><s>{w["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in w["features"])}</ul><a class="btn y" href="arbeitgeber.html?paket=werbung#anzeige">Spotlight buchen</a></div></div>'''

def partner_block(p=""):
    if not (WERBUNG_AKTIV and PARTNER): return ""
    cards = "".join(f'''<a class="pt rv" href="{E(x["link"])}" target="_blank" rel="noopener sponsored"><span class="ad">Anzeige</span><div class="pt-i" style="background-image:url('{E(x["bild"])}')"></div><div class="pt-b"><img src="{E(x["logo"])}" alt="{E(x["name"])}"><b>{E(x["name"])}</b><p>{E(x["text"])}</p><span class="go">Zu den Stellen →</span></div></a>''' for x in PARTNER[:3])
    return f'<section class="pt-s" style="padding-top:0"><div class="w"><div class="eye rv">Top-Arbeitgeber</div><div class="pts">{cards}</div></div></section>'

# ---------------- Werbepartner (Krankenkassen, Versicherungen, Fahrschulen …) ----------------
def _wp_card(x, p=""):
    logo = x.get("logo","")
    if logo and not logo.startswith("http"): logo = p + logo
    img = f'<img src="{E(logo)}" alt="" loading="lazy">' if logo else ""
    return f'<a class="adx" href="{E(x["link"])}" target="_blank" rel="noopener sponsored"><span class="ad">Anzeige</span><div class="hd">{img}<b>{E(x["name"])}</b></div><p>{E(x["text"])}</p><span class="go">{E(x.get("cta","Mehr erfahren"))} <span aria-hidden="true">→</span></span></a>'
def _wp_house(p=""):
    ab = min(int(k["preis"]) for k in WP["pakete"])
    return f'<a class="adx house" href="{p}werben.html"><span class="ad">Werbefläche frei</span><div class="hd"><b>Ihre Werbung hier</b></div><p>Krankenkasse, Versicherung, Fahrschule oder Werkstatt? Erreichen Sie Berufskraftfahrer genau dort, wo sie nach Jobs suchen – in 6 Sprachen, ab {ab} € im Monat.</p><span class="go">Werbepartner werden <span aria-hidden="true">→</span></span></a>'
def _ps_card(p=""):
    """Eigenwerbung PS Personalvermittlung (originales Logo)."""
    return f'<a class="adx ps" href="https://www.ps-personalvermittlung.de/" target="_blank" rel="noopener"><span class="ad">Anzeige</span><img class="pslogo" src="{p}logos/ps-personalvermittlung.png" alt="PS Personalvermittlung – Wir bringen zusammen, was zusammenpasst" loading="lazy" width="1020" height="240"><div class="hd"><b>Personal gesucht?</b></div><p>Wir vermitteln Fahrer und Fachkräfte direkt an Arbeitgeber – deutschlandweit, auch aus der EU und dem Westbalkan. Keine Zeitarbeit.</p><span class="go">Mehr erfahren <span aria-hidden="true">→</span></span></a>'
def wp_ads(slot, p="", lang="de"):
    """Liste der Anzeigen-HTML für eine Fläche. slot: liste | stelle | news"""
    if not WP.get("aktiv"): return []
    ads = [x for x in WPL if slot == "liste" and (lang == "de" or x.get("paket") == "premium") or slot != "liste" and x.get("paket") == "premium"]
    # Bezahlte Werbepartner, sonst „Ihre Werbung hier“; Eigenwerbung PS immer dabei. Fahrer-Pool-Aktion nur im Arbeitgeberbereich.
    if ads: return [_wp_card(x, p) for x in ads] + [_ps_card(p)]
    return [_wp_house(p), _ps_card(p)] if lang == "de" else [_ps_card(p)]
def wp_one(slot, p="", n=0):
    a = wp_ads(slot, p); return a[n % len(a)] if a else ""

def werben():
    pk = WP["pakete"]
    cards = "".join(f'''<div class="pk rv{' hot' if k["key"]=="premium" else ''}">{'<span class="ribbon">MEHR REICHWEITE</span>' if k["key"]=="premium" else ''}<span class="nm">{E(k["name"])}</span><p class="d">{E(k["kurz"])}</p>
<div class="pz"><b>{k["preis"]} €</b><s>{k["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in k["features"])}</ul>
<a class="btn {'y' if k["key"]=="premium" else 'o'}" href="?paket=wp_{k["key"]}#anfrage">{E(k["name"])} buchen</a></div>''' for k in pk)
    opts_pk = "".join(f'<option value="wp_{k["key"]}">{E(k["name"])} – {k["preis"]} € / Monat</option>' for k in pk) + '<option value="beratung">Weiß ich noch nicht – bitte beraten</option>'
    return head("Werbung schalten bei Fahrerjobs direkt – Berufskraftfahrer erreichen", "Werbepartner werden: Krankenkassen, Versicherungen, Fahrschulen und Werkstätten erreichen Berufskraftfahrer aus der EU, dem Westbalkan und Großbritannien – in 6 Sprachen, ab "+str(min(int(k["preis"]) for k in pk))+" € im Monat.", "werben.html") + nav() + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="index.html">Start</a> / Werbung schalten</div><div class="eye">Für Werbepartner</div>
<h1>Berufs&shy;kraftfahrer <em>erreichen.</em></h1><p class="lead" style="margin-top:22px">Fahrerjobs direkt ist das Jobportal nur für Fahrer – LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger und Kran – in Deutsch, Englisch, Polnisch, Rumänisch, Albanisch und Bosnisch. Ihre Werbung erscheint dort, wo Fahrer nach ihrem nächsten Job suchen. Ohne Streuverlust.</p></div></section>
<section style="padding-top:20px"><div class="w"><div class="eye rv">Für wen</div><h2 class="rv">Passt zu Fahrern. <em>Passt zu Ihnen.</em></h2>
<div class="chips rv" style="margin-top:26px">{"".join(f'<span class="chip" style="cursor:default">{E(b)}</span>' for b in WP["branchen"])}</div>
<div class="usp" style="grid-template-columns:repeat(3,1fr);margin-top:40px">
<div class="rv"><span class="n">01</span><h3>Klare Zielgruppe</h3><p>Nur Berufskraftfahrer mit Führerschein C/CE, D/DE oder B – viele davon neu in Deutschland und auf der Suche nach Krankenkasse, Versicherung und Anerkennung.</p></div>
<div class="rv"><span class="n">02</span><h3>6 Sprachen</h3><p>Premium-Partner erscheinen auch auf den Seiten für Polen, Rumänien, Albanien, Bosnien und für englischsprachige Fahrer.</p></div>
<div class="rv"><span class="n">03</span><h3>Seriös statt laut</h3><p>Höchstens 3 Partner pro Fläche, keine Pop-ups, keine Bannerflut. So wird Ihre Anzeige gesehen – und nicht weggeklickt.</p></div></div></div></section>
<section id="preise" style="padding-top:0"><div class="w"><div class="eye rv">Preise</div><h2 class="rv">Gründungs-<em>preise.</em></h2>
<p class="lead rv" style="margin-top:18px">Das Portal ist neu – deshalb gelten für Werbepartner Gründungspreise bei Buchung bis 31.03.2027. Monatlich kündbar, ohne Mindestlaufzeit.</p>
<div class="pr" style="grid-template-columns:repeat(2,1fr)">{cards}</div><p class="vat rv">{E(CFG["preishinweis"])}</p></div></section>
<section style="padding-top:0"><div class="w"><div class="eye rv">Unsere Regeln</div><h2 class="rv">Werbung, die Fahrer <em>nicht nervt.</em></h2>
<ul class="rv" style="margin-top:22px;font-size:18px;line-height:1.7">{"".join(f"<li>{E(r)}</li>" for r in WP["regeln"])}</ul></div></section>
<section id="anfrage" style="background:var(--asph)"><div class="w ap">
<div><div class="eye rv">Anfrage</div><h2 class="rv" style="font-size:clamp(36px,4.6vw,64px)">Werbepartner <em>werden.</em></h2>
<p class="lead rv" style="margin-top:18px">Paket wählen, Anzeige eintragen, Logo hochladen, bezahlen – fertig. Wir prüfen Ihre Anzeige und schalten sie frei. Lieber erst beraten lassen? Dann wählen Sie „Weiß ich noch nicht“, wir melden uns innerhalb eines Werktags.</p>
<p class="note rv" style="margin-top:18px">Lieber direkt sprechen? <a href="tel:{TEL.replace(' ','')}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a></p>
<div class="rv" style="margin-top:26px;max-width:460px"><button type="button" class="adx demo" id="wpDemo" aria-expanded="false" aria-controls="wpInfo"><span class="ad">Anzeige · Beispiel</span><div class="hd"><b>Ihr Unternehmen</b></div><p>So sieht Ihre Anzeige aus: Logo, Name, ein bis zwei Sätze und ein Link zu Ihrer Seite.</p><span class="go">Mehr erfahren <span aria-hidden="true">→</span></span><span class="tip">Klicken Sie hier – so funktioniert es</span></button>
<div class="wpinfo" id="wpInfo" hidden><h3>Das passiert beim Klick</h3>
<ol><li>Der Fahrer sieht Ihre Anzeige in der Jobliste, neben einer Stelle oder bei den News.</li><li>Ein Klick öffnet <b>Ihre Website</b> in einem neuen Tab – zum Beispiel Ihre Seite zur Mitgliedschaft, Ihr Kursangebot oder Ihr Kontaktformular.</li><li>Das Portal bleibt offen. Der Fahrer sucht danach einfach weiter nach Jobs.</li></ol>
<h3>Das tragen Sie im Formular ein</h3>
<ul><li>Logo (PNG oder SVG)</li><li>Name und Anzeigentext, höchstens 160 Zeichen</li><li>Link zu Ihrer Zielseite</li><li>Text für den Button, z. B. „Jetzt Mitglied werden“ oder „Kurs ansehen“</li></ul>
<p>Nach der Zahlung prüfen wir Ihre Anzeige und schalten sie in der Regel am selben Werktag frei. Änderungen am Text sind jederzeit kostenlos möglich.</p>
<a class="btn y" href="#wpForm">Jetzt Anzeige buchen →</a></div></div></div>
<form class="f rv" id="wpForm" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data">
<input type="hidden" name="_subject" value="Werbeanfrage (Fahrerjobs direkt)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" id="wpNext" value="{SITE}werben.html?gesendet=1#anfrage">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<p class="ok" id="wpOk" hidden style="background:rgba(61,220,151,.12);border:1px solid var(--ok);border-radius:14px;padding:14px 16px;margin:0">Danke! Ihre Anfrage ist angekommen. Wir melden uns innerhalb eines Werktags.</p>
<label>Paket *<select name="Paket" id="wpPaket" required>{opts_pk}</select></label>
<div class="r2"><label>Firma *<input name="Firma" autocomplete="organization" required></label><label>Branche *<input name="Branche" list="wpBr" required placeholder="z. B. Krankenkasse"><datalist id="wpBr">{"".join(f"<option>{E(b)}</option>" for b in WP["branchen"])}</datalist></label></div>
<div class="r2"><label>Ansprechpartner *<input name="Ansprechpartner" autocomplete="name" required></label><label>Telefon *<input name="Telefon" type="tel" autocomplete="tel" required></label></div>
<div class="r2"><label>E-Mail (für Rechnung) *<input name="email" type="email" autocomplete="email" required></label><label>Rechnungsadresse *<input name="Rechnungsadresse" autocomplete="street-address" placeholder="Straße, PLZ Ort" required></label></div>
<div id="wpAd"><p class="note" style="margin:6px 0 0;font-weight:700;color:#D5DBE4">Ihre Anzeige – so erscheint sie im Portal</p>
<label>Name in der Anzeige *<input name="Anzeige_Name" id="wpN" maxlength="40" required placeholder="z. B. AOK Baden-Württemberg"></label>
<label>Anzeigentext * <span class="note" id="wpCnt">0/160</span><textarea name="Anzeige_Text" id="wpT" maxlength="160" required placeholder="z. B. Neu in Deutschland? Wir versichern Berufskraftfahrer ab dem ersten Arbeitstag – auch auf Polnisch und Rumänisch."></textarea></label>
<div class="r2"><label>Link zu Ihrer Seite *<input name="Ziel_Link" type="url" required placeholder="https://"></label><label>Text auf dem Button<input name="Button_Text" id="wpB" maxlength="28" placeholder="z. B. Jetzt Mitglied werden"></label></div>
<label class="file">Logo (PNG, JPG oder SVG)<input type="file" name="Logo" accept=".png,.jpg,.jpeg,.svg,.webp"></label>
<label>Wunschstart<input name="Wunschstart" type="month"></label></div>
<label>Nachricht an uns (optional)<textarea name="Nachricht" placeholder="Fragen oder Wünsche zur Anzeige"></textarea></label>
<label class="cons"><input type="checkbox" name="Unternehmer" value="JA" required><span>Ich frage als Unternehmen an (§ 14 BGB) und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen.</span></label>
<button class="btn y" type="submit" id="wpSub">Weiter zur Zahlung →</button>
<p class="note" id="wpHint">Nach dem Absenden geht es direkt zur Zahlung. Monatlich kündbar. Wir prüfen Ihre Anzeige und schalten sie in der Regel am selben Werktag frei.</p></form>
</div></section></main>
<script>(function(){{var q=new URLSearchParams(location.search),s=document.getElementById("wpPaket"),k=q.get("paket");if(k&&s&&s.querySelector('option[value="'+k+'"]'))s.value=k;if(q.get("gesendet")){{var o=document.getElementById("wpOk");o&&(o.hidden=false)}}var f=document.getElementById("wpForm"),ps=document.getElementById("wpPaket"),ad=document.getElementById("wpAd"),T=document.getElementById("wpT"),C=document.getElementById("wpCnt"),nx=document.getElementById("wpNext"),sb=document.getElementById("wpSub"),hn=document.getElementById("wpHint");function up(){{var b=ps.value==="beratung";ad.hidden=b;ad.querySelectorAll("[required]").forEach(function(x){{x.required=!b}});sb.textContent=b?"Beratung anfragen →":"Weiter zur Zahlung →";hn.textContent=b?"Unverbindlich. Wir melden uns innerhalb eines Werktags.":"Nach dem Absenden geht es direkt zur Zahlung. Monatlich kündbar. Wir prüfen Ihre Anzeige und schalten sie in der Regel am selben Werktag frei.";nx.value=b?location.origin+location.pathname+"?gesendet=1#anfrage":new URL("danke-arbeitgeber.html?paket="+ps.value,location.href).href}}ps.addEventListener("change",up);up();T&&T.addEventListener("input",function(){{C.textContent=T.value.length+"/160"}});var d=document.getElementById("wpDemo"),i=document.getElementById("wpInfo");d&&d.addEventListener("click",function(){{var o=i.hidden;i.hidden=!o;d.setAttribute("aria-expanded",o);if(o)i.scrollIntoView({{behavior:"smooth",block:"nearest"}})}});}})();</script>''' + foot()

def pricing():
    p = CFG["preise"]; out = '<div class="pr">'
    for key in ("start","plus","premium"):
        k = p[key]
        feats = "".join(f'<li class="{"no" if f.startswith("-") else ""}">{E(f.lstrip("-"))}</li>' for f in k["features"])
        out += f'''<div class="pk rv{' hot' if key=='plus' else ''}">{'<span class="ribbon">BELIEBT</span>' if key=='plus' else ''}<span class="nm">{k["name"]}</span><p class="d">{k["kurz"]}</p>
<div class="pz"><b>{k["preis"]} €</b><s>{k["regulaer"]} €</s><span>einmalig</span></div><ul>{feats}</ul>
<a class="btn {'y' if key=='plus' else 'o'}" href="arbeitgeber.html?paket={key}#anzeige">{k["name"]} wählen</a></div>'''
    a = p["abo"]
    out += f'''</div><div class="abo rv"><div class="abo-l"><span class="tag">Abo für Arbeitgeber</span><h3>Fahrer finden, <em>bevor andere es tun.</em></h3><p class="lead">{a["kurz"]}</p>
<div class="bp-stack" aria-label="Beispiel eines Blindprofils">
<div class="bp b3" aria-hidden="true"></div><div class="bp b2" aria-hidden="true"></div>
<div class="bp b1"><div class="bp-h"><span class="bp-id">Fahrer B-0417</span><span class="bp-ex">Beispiel</span></div>
<div class="bp-g"><div><small>Führerschein</small><b>CE · Code 95</b></div><div><small>Erfahrung</small><b>8 Jahre</b></div><div><small>Deutsch</small><b>A2</b></div><div><small>Region</small><b>Polen</b></div></div>
<div class="bp-f"><div class="ring" style="--p:92"><span>92 %</span></div><p>Passt zu Ihrer Stelle:<br><b>Nahverkehr · Planensattel</b></p></div></div></div></div>
<div class="abo-r"><span class="nm">{a["name"]}</span><div class="pz"><b>{a["preis"]} €</b><s>{a["regulaer"]} €</s><span>pro Monat</span></div><ul>{"".join(f"<li>{E(f)}</li>" for f in a["features"])}</ul><a class="btn y" href="arbeitgeber.html?paket=abo#anzeige">Fahrer-Pool buchen</a></div></div>
{spot_card()}<p class="vat rv">{E(CFG["preishinweis"])}</p>'''
    return out

# ---------------- Arbeitgeberseite ----------------
def schild_teaser():
    return '<div class="schild-t rv"><span class="sign"><b>Ihr Ort</b><small>Ihre Firma</small></span><div><h3>Ihre Stelle als Ortsschild. Kostenlos.</h3><p>Kurz ausfüllen und ein fertiges Bild für WhatsApp, Facebook, LinkedIn oder den Aushang herunterladen. Ohne Anmeldung.</p></div><a class="btn y" href="schild.html">Ortsschild erstellen</a></div>'
def schildpage():
    kl = "".join(f'<label><input type="checkbox" name="lic" value="{k}"{" checked" if k=="CE" else ""}>{k}</label>' for k in LICS)
    return head("Fahrer gesucht? Stellenanzeige als Ortsschild kostenlos erstellen | Fahrerjobs direkt", "Kostenloser Generator für Spediteure und Busunternehmen: Ihre Fahrerstelle als Ortsschild-Bild für WhatsApp, Facebook, LinkedIn oder als A4-Aushang. Ohne Anmeldung.", "schild.html") + nav() + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="index.html">Start</a> / <a href="arbeitgeber.html">Arbeitgeber</a> / Ortsschild</div>
<h1>Fahrer gesucht?<br><em>Stellen Sie ein Schild auf.</em></h1><p class="lead" style="margin-top:22px">Aus wenigen Angaben wird ein fertiges Bild für WhatsApp, Facebook, LinkedIn oder den Aushang im Autohof. Kostenlos und ohne Anmeldung.</p></div></section>
<section style="padding-top:10px"><div class="w ap sg">
<form class="f" id="sf" novalidate>
<div class="r2"><label>Einsatzort<input name="ort" maxlength="40" placeholder="z. B. Heilbronn" autocomplete="off"></label><label>Firma<input name="firma" maxlength="60" placeholder="Ihre Firma" autocomplete="organization"></label></div>
<label>Stelle<input name="titel" maxlength="60" value="LKW-Fahrer CE Nahverkehr" autocomplete="off"></label>
<div><span class="fl">Führerschein</span><div class="ck" style="margin-top:8px">{kl}</div></div>
<div class="r3"><label>Lohn von (€ brutto)<input name="von" type="number" inputmode="decimal" min="1" step="any" placeholder="z. B. 3200"></label><label>bis<input name="bis" type="number" inputmode="decimal" min="1" step="any" placeholder="z. B. 3800"></label><label>pro<select name="einh"><option value="Monat">Monat</option><option value="Stunde">Stunde</option></select></label></div>
<div class="r2"><label>Heimkehr<select name="heim"><option>Täglich</option><option>Am Wochenende</option><option>Alle 2 Wochen</option><option>Nach Dienstplan</option></select></label><label>Fahrzeug<input name="fz" maxlength="40" placeholder="z. B. Sattelzug" autocomplete="off"></label></div>
<label>Bewerbung an (Telefon, WhatsApp oder E-Mail)<input name="kontakt" maxlength="60" placeholder="z. B. 07131 000000" autocomplete="off"></label>
<p class="note" style="margin:0">Ihre Angaben bleiben in Ihrem Browser, bis Sie sie selbst verschicken.</p>
</form>
<div class="sgp"><div class="seg" role="group" aria-label="Format"><button type="button" data-f="post" aria-pressed="true">Social Media</button><button type="button" data-f="a4" aria-pressed="false">Aushang A4</button></div>
<canvas id="sc" width="1080" height="1350" role="img" aria-label="Vorschau Ihres Ortsschilds"></canvas>
<div class="ctas"><button type="button" class="btn y" id="sdl">Bild herunterladen</button><button type="button" class="btn o" id="ssh" hidden>Bild teilen</button></div>
<div class="sgn"><h3>Und jetzt online damit.</h3><p>{"Die ersten 10 Unternehmen stellen alle Fahrerstellen 30 Tage gratis bei uns ein. Ihre Angaben gehen fertig ausgefüllt per WhatsApp an uns, wir prüfen und schalten frei." if GRATIS_AKTIV else "Ihre Angaben gehen fertig ausgefüllt per WhatsApp an uns. Wir melden uns mit dem passenden Paket."}</p><a class="btn y" id="swa" target="_blank" rel="noopener" href="{WA_GRATIS}">{"Gratis online stellen" if GRATIS_AKTIV else "Online stellen"}</a><p class="note">Mit dem Zusenden erlauben Sie uns, die Angaben für Ihre Anzeige zu verwenden. Es gelten unsere <a href="agb.html">AGB</a>.</p></div></div>
</div></section></main>
<script>window.FJ_WA="{WA}";window.FJ_GR={"true" if GRATIS_AKTIV else "false"};</script><script src="schild.js?v={hashlib.md5(open(f"{SRC}/schild.js","rb").read()).hexdigest()[:8]}" defer></script>''' + foot()
def arbeitgeber():
    p = CFG["preise"]
    pk_opts = (f'<option value="gratis">{E(G["name"])} – 0 € (noch {G["noch_frei"]} frei)</option>' if GRATIS_AKTIV else "") + "".join(f'<option value="{k}">{p[k]["name"]} – {p[k]["preis"]} €{" / Monat" if k=="abo" else ""}</option>' for k in ("start","plus","premium","abo"))
    if WERBUNG_AKTIV: pk_opts += f'<option value="werbung">{CFG["werbung"]["name"]} – {CFG["werbung"]["preis"]} € / Monat</option>'
    return head("Fahrer finden – Stellenanzeige aufgeben | Fahrerjobs direkt", "Stellenanzeige für LKW-, Bus- und Zustellfahrer aufgeben: nur Fahrer als Zielgruppe, mit Logo, Google for Jobs und Fahrer-Pool mit geprüften Blindprofilen.", "arbeitgeber.html") + nav() + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="index.html">Start</a> / Arbeitgeber</div><div class="eye">Für Arbeitgeber</div>
<h1>Fahrer finden.<br><em>Ohne Umwege.</em></h1><p class="lead" style="margin-top:22px">Ihre Anzeige erreicht ausschließlich Berufskraftfahrer aus der EU, dem Westbalkan und Großbritannien. Kein Streuverlust, keine Bürobewerber.</p>{gratis_box()}{schild_teaser()}{ps_aktion()}</div></section>
<section style="padding-top:20px"><div class="w"><div class="steps">
<div class="rv"><h3>Anzeige ausfüllen</h3><p>Stellentitel, Ort, Führerschein, Tour – in 3 Minuten. Logo hochladen, fertig.</p></div>
<div class="rv"><h3>Bezahlen</h3><p>Sofort per Kreditkarte, Apple Pay oder Klarna – oder per Überweisung nach Rechnung.</p></div>
<div class="rv"><h3>Online & gestreut</h3><p>Wir prüfen kurz und schalten frei – inklusive Google for Jobs. Passende Fahrer schlagen wir Ihnen aktiv vor.</p></div>
</div></div></section>
<section style="padding-top:0"><div class="w"><div class="eye rv">Sicher buchen</div><h2 class="rv">Klare Regeln. <em>Kein Kleingedrucktes.</em></h2>
<div class="faq rv">
<details><summary>Wann ist meine Anzeige online?</summary><p>In der Regel innerhalb eines Werktags nach Zahlungseingang. Die Laufzeit beginnt erst mit der Freischaltung.</p></details>
<details><summary>Kann ich stornieren?</summary><p>Ja – vor der Freischaltung jederzeit, Sie erhalten den vollen Betrag zurück. Lehnen wir eine Anzeige ab, erstatten wir ebenfalls vollständig.</p></details>
<details><summary>Stelle schon besetzt – was nun?</summary><p>Eine kurze E-Mail genügt, wir nehmen die Anzeige kostenlos offline. Nach der Freischaltung wird die Restlaufzeit nicht erstattet.</p></details>
<details><summary>Verlängert sich meine Anzeige automatisch?</summary><p>Nein. Einzelanzeigen enden automatisch. Nur Abos (Fahrer-Pool, Spotlight) laufen monatlich weiter und sind jederzeit zum Monatsende kündbar.</p></details>
<details><summary>Wie kann ich zahlen?</summary><p>Direkt online per Kreditkarte (Visa, Mastercard), Apple Pay oder Klarna – oder per Überweisung nach Rechnung. Die Rechnung kommt per E-Mail.</p></details>
<details><summary>Für wen ist das Angebot?</summary><p>Ausschließlich für Unternehmen. Für Fahrer ist Fahrerjobs direkt immer kostenlos.</p></details>
</div>
<p class="rv" style="margin-top:18px"><a class="btn o" href="zahlung.html">Alle Zahlungs- &amp; Erstattungsbedingungen →</a></p></div></section>

<section style="padding-top:0"><div class="w"><div class="eye rv">Unsere Regeln</div><h2 class="rv">Darum bewerben sich <em>die Richtigen.</em></h2>
<div class="usp" style="grid-template-columns:repeat(3,1fr)">
<div class="rv"><span class="n">✓</span><h3>Fakten-Pflicht</h3><p>Jede Anzeige nennt Lohnspanne, Heimkehr-Rhythmus und Fahrzeug. Fahrer sehen sofort, ob der Job passt – Sie bekommen weniger Absagen nach dem ersten Telefonat.</p></div>
<div class="rv"><span class="n">48h</span><h3>Antwort-Garantie</h3><p>Arbeitgeber, die jeder Bewerbung innerhalb von 48 Stunden antworten, tragen das Abzeichen „Antwort in 48 h“. Wer sich nicht daran hält, verliert es.</p></div>
<div class="rv"><span class="n">ID</span><h3>Geprüfte Profile</h3><p>Im Fahrer-Pool tragen Profile das Siegel „Geprüft“, wenn wir Führerschein und Fahrerkarte im Original kontrolliert haben.</p></div>
</div></div></section>
<section id="preise" style="padding-top:0"><div class="w"><div class="eye rv">Preise</div><h2 class="rv">Gründungs-<em>angebot.</em></h2>
<p class="lead rv" style="margin-top:18px">{E(CFG["angebotstext"])}</p>{gratis_box()}{pricing()}</div></section>
<section id="anzeige" style="background:var(--asph)"><div class="w ap">
<div><div class="eye rv">Anzeige aufgeben</div><h2 class="rv" style="font-size:clamp(36px,4.6vw,64px)">In 3 Minuten <em>online.</em></h2>
<p class="lead rv" style="margin-top:18px">Nach dem Absenden kommen Sie direkt zur Zahlung. Danach prüfen wir die Anzeige und schalten sie frei – in der Regel am selben Werktag.</p>
<p class="note rv" style="margin-top:18px">Fragen? <a href="tel:{TEL.replace(' ','')}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a></p>
<div class="pv" id="pv" hidden><p class="pvh">Live-Vorschau: So sehen Fahrer Ihre Anzeige</p>
<div class="jc"><span class="sign"><b data-v="ort"></b><small data-v="firma"></small></span><div class="bd"><h3 data-v="titel"></h3><p class="py"><b data-v="lohn"></b> <span data-v="einh"></span></p>
<ul class="fx"><li>{I_HOME}<span><small>Heimkehr</small><b data-v="heim"></b></span></li><li>{I_TOUR}<span><small>Tour</small><b data-v="tour"></b></span></li><li>{I_LIC}<span><small>Führerschein</small><b data-v="lic"></b></span></li><li>{I_VEH}<span><small>Fahrzeug</small><b data-v="veh"></b></span></li></ul></div></div>
<div class="pvc"><b id="pvn"></b><ul id="pvl"></ul></div></div></div>
<form class="f rv" id="post" action="https://formsubmit.co/{MAIL}" method="POST" enctype="multipart/form-data" novalidate>
<input type="hidden" name="_subject" value="Neue Stellenanzeige (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<label>Paket *<select name="Paket" id="paket" required>{pk_opts}</select></label>
<div class="r2"><label>Firma *<input name="Firma" autocomplete="organization" required></label><label>Ansprechpartner *<input name="Ansprechpartner" autocomplete="name" required></label></div>
<div class="r2"><label>E-Mail (für Rechnung) *<input name="email" type="email" autocomplete="email" required></label><label>Telefon *<input name="Telefon" type="tel" autocomplete="tel" required></label></div>
<label>Rechnungsadresse *<input name="Rechnungsadresse" autocomplete="street-address" placeholder="Straße, PLZ Ort" required></label>
<div id="stelle"><label style="margin-bottom:14px">Berufsgruppe *<select name="Berufsgruppe" required><option value="">Bitte wählen</option>{"".join(f'<option value="{k}">{E(t)}</option>' for k,t,s in KATS)}</select></label><div class="r2"><label>Stellentitel *<input name="Stellentitel" placeholder="z. B. LKW-Fahrer CE Nahverkehr" required></label><label>Einsatzort *<input name="Einsatzort" placeholder="Ort / Region" required></label></div>
<div style="margin-top:14px"><span class="note" style="font-weight:700;color:#D5DBE4">Benötigter Führerschein</span><div class="ck" style="margin-top:8px">{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">{k}</label>' for k in LICS)}</div></div>
<div class="r2" style="margin-top:14px"><label>Tour<select name="Tour"><option>Nahverkehr</option><option>Regionalverkehr</option><option>Fernverkehr</option><option>Linienverkehr</option><option>Reiseverkehr</option><option>Zustellung</option><option>Lager / Betriebsgelände</option><option>Baustelle</option><option>Personenbeförderung</option></select></label>
<label>Heimkehr *<select name="Heimkehr" required><option value="">Bitte wählen</option><option>Täglich</option><option>Wochenende</option><option>Alle 2 Wochen</option><option>Nach festem Rhythmus (in Beschreibung)</option></select></label></div>
<label style="margin-top:14px">Fahrzeug *<input name="Fahrzeug" placeholder="z. B. Sattelzug, Wechselbrücke, Linienbus" required></label>
<div class="r3" style="margin-top:14px"><label>Lohn von (€ brutto) *<input name="Lohn_von" type="number" inputmode="numeric" min="1" step="any" placeholder="z. B. 3200" required></label><label>bis (€ brutto)<input name="Lohn_bis" type="number" inputmode="numeric" min="1" step="any" placeholder="z. B. 3800"></label><label>pro<select name="Lohn_Einheit"><option>Monat</option><option>Stunde</option></select></label></div>
<p class="note" style="margin:8px 0 0">Fakten-Pflicht: Lohnspanne, Heimkehr und Fahrzeug stehen auf jeder Anzeige. Genau das lesen Fahrer zuerst – Anzeigen mit Lohnangabe bekommen deutlich mehr passende Bewerbungen.</p>
<label class="cons" style="margin-top:14px"><input type="checkbox" name="Antwortgarantie" value="JA"><span><b>Antwort-Garantie:</b> Wir antworten jeder Bewerbung innerhalb von 48 Stunden. Die Anzeige bekommt dafür das Abzeichen „Antwort in 48 h“.</span></label>
<label style="margin-top:14px">Beschreibung *<textarea name="Beschreibung" placeholder="Aufgaben, Arbeitszeiten, Unterkunft, Extras …" required></textarea></label>
<label class="file" style="margin-top:14px">Firmenlogo (PNG/JPG/SVG)<input type="file" name="Logo" accept=".png,.jpg,.jpeg,.svg,.webp"></label></div>
<label class="cons"><input type="checkbox" name="AGB" value="akzeptiert" required><span>Ich akzeptiere die <a href="agb.html" target="_blank">AGB</a> sowie die <a href="zahlung.html" target="_blank">Zahlungs- und Erstattungsbedingungen</a> und habe die <a href="datenschutz.html" target="_blank">Datenschutzerklärung</a> gelesen. Ich handle als Unternehmen (§ 14 BGB).</span></label>
<button class="btn y" type="submit">Weiter zur Zahlung →</button>
<p class="note">Sichere Zahlung per Visa, Mastercard, Apple Pay oder Klarna.</p></form>
</div></section></main>
<script>window.PAY={json.dumps(CFG["zahlungslinks"])};window.PREISE={json.dumps(preise_js(),ensure_ascii=False)};</script>''' + foot()

def offline():
    return head("Offline | Fahrerjobs direkt", "Keine Verbindung.", "offline.html", '<meta name="robots" content="noindex">') + nav() + '<main><section class="ph" style="min-height:80vh"><div class="w"><div class="eye">Keine Verbindung</div><h1>Gerade <em>offline.</em></h1><p class="lead" style="margin-top:22px">Sobald dein Handy wieder Netz hat, lädt Fahrerjobs direkt die aktuellen Stellen. Bewerben geht nur mit Verbindung – so geht keine Bewerbung verloren.</p><p style="margin-top:30px"><a class="btn y" href="index.html">Erneut versuchen</a></p></div></section></main>' + foot()

def danke(kind):
    if kind == "fahrer":
        body = '<div class="eye">Bewerbung angekommen</div><h1>Danke!<br><em>Wir melden uns.</em></h1><p class="lead" style="margin-top:22px">Wir schauen uns deine Angaben an und melden uns per WhatsApp oder Telefon – meist innerhalb eines Werktags. Du musst das Formular nicht noch einmal senden.</p><p style="margin-top:30px"><a class="btn y" href="index.html#jobs">Weitere Jobs ansehen</a></p><script>(function(){var T={"en":["Application received","Thank you!<br><em>We will contact you.</em>","We will check your details and contact you via WhatsApp or phone – usually within one working day. You do not need to send the form again.","See more jobs"],"pl":["Zgłoszenie otrzymane","Dziękujemy!<br><em>Odezwiemy się.</em>","Sprawdzimy Twoje dane i skontaktujemy się przez WhatsApp lub telefonicznie – zwykle w ciągu jednego dnia roboczego. Nie musisz ponownie wysyłać formularza.","Zobacz więcej ofert"],"ro":["Candidatură primită","Mulțumim!<br><em>Te contactăm noi.</em>","Verificăm datele tale și te contactăm pe WhatsApp sau telefonic – de obicei într-o zi lucrătoare. Nu trebuie să trimiți formularul din nou.","Vezi mai multe joburi"],"sq":["Aplikimi u mor","Faleminderit!<br><em>Do të të kontaktojmë.</em>","I shqyrtojmë të dhënat e tua dhe të kontaktojmë me WhatsApp ose telefon – zakonisht brenda një dite pune. Nuk ke nevojë ta dërgosh formularin përsëri.","Shiko më shumë punë"],"bs":["Prijava primljena","Hvala!<br><em>Javit ćemo ti se.</em>","Pregledat ćemo tvoje podatke i javiti ti se putem WhatsAppa ili telefonom – obično u roku od jednog radnog dana. Ne moraš ponovo slati formular.","Pogledaj još poslova"]};var l=(new URLSearchParams(location.search).get("l")||"").toLowerCase(),t=T[l],w=document.currentScript.parentNode;if(!t||/[?&]alarm=1/.test(location.search))return;document.documentElement.lang=l;w.querySelector(".eye").textContent=t[0];w.querySelector("h1").innerHTML=t[1];w.querySelector(".lead").textContent=t[2];var b=w.querySelector("a.btn");b.textContent=t[3];b.setAttribute("href",l+"/index.html#jobs");document.title=t[0]+" | Fahrerjobs direkt"})();if(/[?&]alarm=1/.test(location.search)){document.currentScript.parentNode.querySelector(".eye").textContent="Jobalarm angemeldet";document.currentScript.parentNode.querySelector("h1").innerHTML="Danke!<br><em>Dein Jobalarm ist aktiv.</em>";document.currentScript.parentNode.querySelector(".lead").textContent="Wir haben deine Anmeldung bekommen. Geht eine neue Stelle online, die zu deinen Angaben passt, bekommst du eine WhatsApp-Nachricht. Abmelden jederzeit mit STOP."}</script>'
    else:
        body = '''<div class="eye">Fast geschafft</div><h1>Jetzt <em>bezahlen.</em></h1><p class="lead" style="margin-top:22px" id="pmsg">Ihre Anzeige ist bei uns angekommen. Mit der Zahlung wird sie zur Freischaltung vorgemerkt.</p>
<p style="margin-top:30px" id="pbox"></p><p class="note" style="margin-top:18px">Sie erhalten die Rechnung per E-Mail. Fragen: '''+TEL+''' · '''+MAIL+'''</p>'''+ps_aktion()
    return head("Danke | Fahrerjobs direkt", "Vielen Dank.", f"danke-{kind}.html", '<meta name="robots" content="noindex">') + nav() + f'<main><section class="ph" style="min-height:80vh"><div class="w">{body}</div></section></main><script>window.PAY={json.dumps(CFG["zahlungslinks"])};window.PREISE={json.dumps(preise_js(),ensure_ascii=False)};</script>' + foot()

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
def aehnliche(j):
    """Bis zu 3 weitere Stellen: gleiche Berufsgruppe, gleiche Heimkehr und Region zuerst."""
    reg = lambda x: {o.get("region") for o in x.get("google", {}).get("orte", [])} - {None}
    js = sorted((x for x in JOBS if x["id"] != j["id"] and x["kategorie"] == j["kategorie"]), key=lambda x: (bool(reg(x) & reg(j)), kl_noetig(x) == kl_noetig(j), heim_stufe(x) == heim_stufe(j)), reverse=True)[:3]
    return f'<section class="s-jobs"><div class="w"><div class="sh"><h2>Das könnte <em>auch passen.</em></h2><a class="btn o" href="../index.html#jobs">Alle Stellen</a></div><div class="jobs">{"".join(job_card(x, "../") for x in js)}</div></div></section>' if js else ""
def jobpage(j):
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
    facts = "".join(f'<div><small>{k}</small><b>{E(v)}</b></div>' for k,v in [("Führerschein"," + ".join(j["fuehrerschein"])),("Tour",j["tour"]),("Heimkehr",j["heimkehr"]),("Fahrzeug",j["fahrzeug"]),("Anstellung",j["anstellung"]),("Lohn",j["lohn"])])
    return head(f'{j["titel"]} – {j["ort"]} | Fahrerjobs direkt', f'{j["titel"]} in {j["ort"]}: {j["tour"]}, Führerschein {" + ".join(j["fuehrerschein"])}. Jetzt in 60 Sekunden bewerben.', f'stellen/{j["id"]}.html', f'<meta property="og:image:alt" content="{E(j["titel"])}"><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>').replace(MEDIA+"lkw.jpg", SITE+"social/"+j["id"]+".png").replace('href="style.css','href="../style.css').replace('href="fonts/','href="../fonts/').replace('href="manifest.webmanifest','href="../manifest.webmanifest').replace('href="icons/','href="../icons/') + nav("../") + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="../index.html">Start</a> / <a href="../index.html#jobs">Jobs</a> / {E(j["titel"])}</div>
{sign_html(j,"div")}<h1>{E(j["titel"])}</h1><div class="jhead"><span class="jpay">{E(j["lohn"])}</span><span>{E(dict((k,t) for k,t,s in KATS).get(j["kategorie"],""))}</span><span>{E(j["anstellung"])}</span><span>{E(" + ".join(j["fuehrerschein"]))}</span></div></div></section>
<div class="w jd"><div><p class="lead">{E(j["tour"])} · {E(j["anstellung"])} · {E(j["arbeitgeber"])}</p>{badges(j)}<div class="facts">{facts}</div>
<h3 style="font-size:28px;margin-top:20px">Das bringst du mit / das erwartet dich</h3><ul>{"".join(f"<li>{E(x)}</li>" for x in j["punkte"])}</ul></div>
<aside class="side"><span class="eye" style="margin:0">Bewerben in 60 s</span><p style="margin:0">Kein Konto, kein Lebenslauf nötig. Wir melden uns per WhatsApp.</p>
<a class="btn y" href="../index.html?job={E(j["id"])}#bewerben">Jetzt bewerben →</a><a class="btn o" href="{WA}?text={E(("Hallo, ich interessiere mich für: "+j["titel"]+" – "+j["ort"]).replace(" ","%20"))}" target="_blank" rel="noopener">Per WhatsApp fragen</a>
{tools(j, LBL_DE, "../")}
<p class="note" style="margin:0">Online bis {datetime.date.fromisoformat(j["online_bis"]).strftime("%d.%m.%Y")}</p>
<a class="note rep" href="mailto:{MAIL}?subject={E(("Anzeige melden: "+j["id"]).replace(" ","%20"))}&amp;body=Bitte%20beschreiben%20Sie%20kurz%2C%20was%20an%20dieser%20Anzeige%20unzul%C3%A4ssig%20ist%3A%20">⚑ Anzeige melden</a>{wp_one("stelle","../",JOBS.index(j) if j in JOBS else 0)}</aside></div>
{aehnliche(j)}<div class="mbar"><div><small>Lohn</small><b>{E(j["lohn"])}</b></div><a class="btn y" href="../index.html?job={E(j["id"])}#bewerben">Jetzt bewerben</a></div></main>
<script>(function(){{if(new Date("{j["online_bis"]}T23:59:59")>=new Date())return;var m=document.createElement("meta");m.name="robots";m.content="noindex";document.head.appendChild(m);var l=document.querySelector('script[type="application/ld+json"]');l&&l.remove();var x=document.querySelector("main");x&&(x.innerHTML='<section class="ph" style="min-height:70vh"><div class="w"><div class="eye">Anzeige beendet</div><h1>Diese Stelle ist <em>nicht mehr online.</em></h1><p class="lead" style="margin-top:22px">Die Laufzeit dieser Anzeige ist abgelaufen. Aktuelle Fahrerjobs findest du hier:</p><p style="margin-top:30px"><a class="btn y" href="../index.html#jobs">Aktuelle Jobs ansehen</a></p></div></section>')}})();</script><script>window.JOBS={json.dumps(JOBS,ensure_ascii=False)};window.LBL={json.dumps(LBL_DE,ensure_ascii=False)};window.JOBBASE="../";</script>''' + foot("../")

# ---------------- Themenseiten (SEO) ----------------
CATPAGES = {
 "lkw-fahrer-jobs":("lkw","LKW-Fahrer Jobs in Deutschland – CE, Code 95 | Fahrerjobs direkt","LKW-Fahrer-Jobs: aktuelle Stellen für Fahrer mit Klasse C/CE und Code 95 in Deutschland – mit Lohn, Tour und Heimkehr. In 60 Sekunden bewerben.","LKW-Fahrer Jobs","Aktuelle Stellen für Berufskraftfahrer mit Führerschein C oder CE und Code 95. Bei jeder Anzeige siehst du sofort Lohn, Tourart, Heimkehr und Fahrzeug."),
 "busfahrer-jobs":("bus","Busfahrer Jobs in Deutschland – Führerschein D/DE | Fahrerjobs direkt","Busfahrer-Jobs: aktuelle Stellen für Fahrer mit Klasse D/DE in Linien- und Reiseverkehr in Deutschland. In 60 Sekunden bewerben.","Busfahrer Jobs","Aktuelle Stellen für Busfahrer mit Führerschein D oder DE im Linien- und Reiseverkehr. Lohn, Einsatzort und Voraussetzungen stehen direkt in der Anzeige."),
 "zustellfahrer-jobs":("zustellung","Zustellfahrer & Transporter Jobs in Deutschland | Fahrerjobs direkt","Zustellfahrer-Jobs: aktuelle Stellen für Paket-, Kurier- und Transporterfahrer in Deutschland. In 60 Sekunden bewerben.","Zustellfahrer Jobs","Aktuelle Stellen für Paketzusteller, Kurier- und Transporterfahrer. Lohn, Einsatzort und Voraussetzungen stehen direkt in der Anzeige."),
}
def catpage(slug):
    kat,title,desc,h1,lead = CATPAGES[slug]
    js = [j for j in JOBS if j["kategorie"]==kat]
    items = f'<div class="jobs">{job_list(js)}</div>' if js else '<p>Aktuell ist keine Stelle in dieser Gruppe online. Melde dich für den Jobalarm an, wir schreiben dir, sobald eine passende Stelle online geht.</p>'
    ld = {"@context":"https://schema.org","@type":"ItemList","name":h1,"itemListElement":[{"@type":"ListItem","position":i+1,"url":SITE+"stellen/"+j["id"]+".html"} for i,j in enumerate(js)]}
    return head(title, desc, slug+".html", f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') + nav() + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="index.html">Start</a> / {E(h1)}</div><div class="eye">Nur Fahrer · Direkt beim Arbeitgeber</div><h1>{E(h1)}</h1><p class="lead">{E(lead)}</p></div></section>
<div class="w s-jobs"><div class="sh"><h2>Aktuelle Stellen <em>({len(js)})</em></h2></div>{items}</div>
<div class="w legal">
<p><a class="btn y" href="index.html#bewerben">Jetzt in 60 Sekunden bewerben →</a> <a class="btn o" href="index.html#alarm">Jobalarm per WhatsApp</a></p>
<h2>So funktioniert die Bewerbung</h2><p>Kein Konto und kein langer Lebenslauf nötig. Du gibst Führerschein, Region und Handynummer an. Wir leiten deine Bewerbung nur mit deiner Zustimmung an den Arbeitgeber weiter. Die Bewerbung ist für Fahrer kostenlos.</p>
<h2>Direktvermittlung statt Zeitarbeit</h2><p>Fahrerjobs direkt ist ein Angebot von PS Personalvermittlung. Wir vermitteln direkt an Arbeitgeber, der Arbeitsvertrag wird unmittelbar mit dem Arbeitgeber geschlossen. Wir sind kein Zeitarbeitsunternehmen.</p></div></main>
<script>window.JOBS={json.dumps(JOBS,ensure_ascii=False)};window.LBL={json.dumps(LBL_DE,ensure_ascii=False)};</script>''' + foot()

# ---------------- Kontakt ----------------
def kontakt():
    ld = {"@context":"https://schema.org","@type":"ContactPage","name":"Kontakt – Fahrerjobs direkt","mainEntity":{"@type":"Person","name":"Kemalj Sait","jobTitle":"Inhaber","image":SITE+"logos/kemalj-sait.jpg","telephone":TEL,"email":MAIL,"worksFor":{"@type":"Organization","name":"PS Personalvermittlung","url":"https://www.ps-personalvermittlung.de/"}}}
    card = f'''<div style="display:flex;flex-wrap:wrap;gap:28px;align-items:center;margin:10px 0 34px">
<img src="logos/kemalj-sait.jpg" alt="Kemalj Sait, Inhaber von PS Personalvermittlung und Fahrerjobs direkt" width="220" height="220" loading="lazy" style="width:220px;height:220px;border-radius:50%;object-fit:cover;border:4px solid #FFC21A;flex:none">
<div style="min-width:240px;flex:1"><h2 style="margin:0">Kemalj Sait</h2><p style="margin:6px 0 16px"><b>Inhaber</b> · PS Personalvermittlung · Fahrerjobs direkt</p>
<p style="margin:0 0 6px">Telefon: <a href="tel:{TEL.replace(' ','')}">{TEL}</a></p><p style="margin:0 0 6px">E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
<p style="margin:0 0 18px">PS Personalvermittlung · Bahnhofstraße 2 · 75056 Sulzfeld</p>
<p style="margin:0"><a class="btn y" href="{WA}" target="_blank" rel="noopener">Per WhatsApp schreiben</a> <a class="btn o" href="tel:{TEL.replace(' ','')}">Anrufen</a></p></div></div>'''
    body = f'''<h2>Für Fahrer</h2><p>Bewerben geht am schnellsten direkt über eine Stelle oder das Formular auf der Startseite – in 60 Sekunden, ohne Konto, kostenlos. <a href="index.html#bewerben">Jetzt bewerben →</a></p>
<h2>Für Unternehmen</h2><p>Sie suchen Fahrer oder möchten eine Stellenanzeige schalten? Ich berate Sie persönlich. <a href="arbeitgeber.html">Zu den Anzeigen-Paketen →</a></p>
<p>Wir sind Direktvermittler – keine Zeitarbeit. Der Arbeitsvertrag wird direkt zwischen Ihnen und dem Mitarbeiter geschlossen.</p>'''
    return head("Kontakt – Kemalj Sait | Fahrerjobs direkt","Kontakt zu Fahrerjobs direkt: Inhaber Kemalj Sait, PS Personalvermittlung. Telefon, WhatsApp und E-Mail für Fahrer und Unternehmen.","kontakt.html",f'<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>') + nav() + f'<main><section class="ph"><div class="w"><div class="eye">Kontakt</div><h1>Ihr direkter <em>Ansprechpartner.</em></h1></div></section><div class="w legal"><img src="logos/kemalj-fahrerjobs-direkt.jpg" srcset="logos/kemalj-fahrerjobs-direkt-836.jpg 836w, logos/kemalj-fahrerjobs-direkt.jpg 1672w" sizes="(max-width: 1100px) 100vw, 1100px" width="1672" height="941" alt="Kemalj Sait, Inhaber von PS Personalvermittlung und Fahrerjobs direkt – Ihr nächster Job beginnt hier." style="display:block;width:100%;height:auto;border-radius:14px"><div style="height:28px"></div>{card}{body}</div></main>' + foot()

# ---------------- Rechtliches ----------------
LEGAL = json.load(open(f"{SRC}/legal.json", encoding="utf8"))
def legal(key):
    t = LEGAL[key]
    return head(t["title"]+" | Fahrerjobs direkt", t["title"]+" von Fahrerjobs direkt (PS Personalvermittlung).", f"{key}.html") + nav() + f'<main><section class="ph"><div class="w"><div class="eye">Rechtliches</div><h1>{E(t["title"])}</h1></div></section><div class="w legal">{t["html"]}</div></main>' + foot()


# ---------------- Sprachseiten für Fahrer ----------------
LP = {
 "en":{"title":"Driver jobs in Germany – C+E, bus, delivery | Fahrerjobs direkt","desc":"Jobs for professional drivers in Germany: C+E truck, D bus, delivery. Apply in 60 seconds – free, no account.",
  "eye":"Drivers only · Truck · Bus · Delivery","h1":["Work in Germany.","Direct."],"lead":"Direct employment with a German employer – no temp agency. Every job shows what matters right away: licence, route, home time, vehicle.",
  "cta":["Show jobs →","Apply now"],"why":[["Contract with the employer","You don't work through a temp agency – you sign directly with the German company."],["Free for drivers","You pay nothing – not for applying, not for placement."],["Help with visa & papers","We help with documents, visa, licence recognition and Code 95."]],
  "jobs":"Current jobs","note":"Job descriptions are in German. Questions? Message us on WhatsApp.","apply":["Apply in 60 seconds","No account, no password. We'll get back to you via WhatsApp or phone."],
  "lbl":{"fakt":"Full facts","ans":"Reply within 48 h","lic":"Licence","tour":"Route","home":"Home time","veh":"Vehicle","go":"Details & apply","top":"TOP JOB"},"geo":"For drivers who live in or are citizens of the EU, the UK or the Western Balkans.","wa":"Message us on WhatsApp"},
 "pl":{"title":"Praca dla kierowców w Niemczech – C+E, autobus, dostawy | Fahrerjobs direkt","desc":"Oferty pracy dla zawodowych kierowców w Niemczech: ciężarówka C+E, autobus D, dostawy. Zgłoszenie w 60 sekund – bezpłatnie, bez konta.",
  "eye":"Tylko dla kierowców · Ciężarówka · Autobus · Dostawy","h1":["Praca w Niemczech.","Bezpośrednio."],"lead":"Zatrudnienie bezpośrednio u niemieckiego pracodawcy – bez agencji pracy tymczasowej. Każda oferta od razu pokazuje to, co ważne: prawo jazdy, trasę, powroty do domu i pojazd.",
  "cta":["Pokaż oferty →","Wyślij zgłoszenie"],"why":[["Umowa z pracodawcą","Nie pracujesz przez agencję pracy tymczasowej – umowę podpisujesz bezpośrednio z niemiecką firmą."],["Bezpłatnie dla kierowców","Nie płacisz nic – ani za zgłoszenie, ani za pośrednictwo."],["Pomoc na starcie","Pomagamy w dokumentach i w pierwszych krokach w Niemczech."]],
  "jobs":"Aktualne oferty","note":"Opisy ofert są po niemiecku. Pytania? Napisz do nas na WhatsApp.","apply":["Zgłoszenie w 60 sekund","Bez konta i bez hasła. Odezwiemy się przez WhatsApp lub telefonicznie."],
  "lbl":{"fakt":"Pełne informacje","ans":"Odpowiedź w 48 h","lic":"Prawo jazdy","tour":"Trasa","home":"Powrót do domu","veh":"Pojazd","go":"Szczegóły i zgłoszenie","top":"TOP"},"geo":"Dla kierowców mieszkających w UE, w Wielkiej Brytanii lub na Bałkanach Zachodnich albo mających ich obywatelstwo.","wa":"Napisz na WhatsApp"},
 "ro":{"title":"Locuri de muncă pentru șoferi în Germania – C+E, autobuz, livrări | Fahrerjobs direkt","desc":"Oferte pentru șoferi profesioniști în Germania: camion C+E, autobuz D, livrări. Candidezi în 60 de secunde – gratuit, fără cont.",
  "eye":"Doar pentru șoferi · Camion · Autobuz · Livrări","h1":["Muncă în Germania.","Direct."],"lead":"Angajare directă la un angajator german – fără agenție de muncă temporară. Fiecare ofertă îți arată imediat ce contează: permisul, traseul, întoarcerea acasă și vehiculul.",
  "cta":["Arată ofertele →","Trimite candidatura"],"why":[["Contract cu angajatorul","Nu lucrezi prin agenție de muncă temporară – semnezi contractul direct cu firma germană."],["Gratuit pentru șoferi","Nu plătești nimic – nici pentru candidatură, nici pentru intermediere."],["Sprijin la început","Te ajutăm cu documentele și cu primii pași în Germania."]],
  "jobs":"Oferte actuale","note":"Descrierile ofertelor sunt în germană. Întrebări? Scrie-ne pe WhatsApp.","apply":["Candidatură în 60 de secunde","Fără cont, fără parolă. Te contactăm pe WhatsApp sau telefonic."],
  "lbl":{"fakt":"Informații complete","ans":"Răspuns în 48 h","lic":"Permis","tour":"Traseu","home":"Acasă","veh":"Vehicul","go":"Detalii și candidatură","top":"TOP"},"geo":"Pentru șoferi care locuiesc în UE, în Regatul Unit sau în Balcanii de Vest ori au cetățenia acestor țări.","wa":"Scrie-ne pe WhatsApp"},
 "sq":{"title":"Punë për shoferë në Gjermani – C+E, autobus, shpërndarje | Fahrerjobs direkt","desc":"Oferta pune për shoferë profesionistë në Gjermani: kamion C+E, autobus D, shpërndarje. Apliko në 60 sekonda – falas, pa llogari.",
  "eye":"Vetëm për shoferë · Kamion · Autobus · Shpërndarje","h1":["Punë në Gjermani.","Direkt."],"lead":"Punësim direkt te një punëdhënës gjerman – pa agjenci pune të përkohshme. Çdo ofertë tregon menjëherë atë që ka rëndësi: patentën, linjën, kthimin në shtëpi dhe mjetin.",
  "cta":["Shiko ofertat →","Apliko tani"],"why":[["Kontratë me punëdhënësin","Nuk punon përmes agjencisë – kontratën e nënshkruan direkt me firmën gjermane."],["Falas për shoferët","Nuk paguan asgjë – as për aplikimin, as për ndërmjetësimin."],["Ndihmë për vizën","Të ndihmojmë me dokumentet, vizën, njohjen e patentës dhe Kodin 95."]],
  "jobs":"Ofertat aktuale","note":"Përshkrimet e ofertave janë në gjermanisht. Pyetje? Na shkruaj në WhatsApp.","apply":["Apliko në 60 sekonda","Pa llogari, pa fjalëkalim. Të kontaktojmë në WhatsApp ose me telefon."],
  "lbl":{"fakt":"Informacion i plotë","ans":"Përgjigje brenda 48 orësh","lic":"Patenta","tour":"Linja","home":"Kthimi në shtëpi","veh":"Mjeti","go":"Detajet dhe aplikimi","top":"TOP"},"geo":"Për shoferë që jetojnë në BE, në Mbretërinë e Bashkuar ose në Ballkanin Perëndimor ose kanë shtetësinë e këtyre vendeve.","wa":"Na shkruaj në WhatsApp"},
 "bs":{"title":"Posao za vozače u Njemačkoj – C+E, autobus, dostava | Fahrerjobs direkt","desc":"Ponude za profesionalne vozače u Njemačkoj: kamion C+E, autobus D, dostava. Prijava za 60 sekundi – besplatno, bez naloga.",
  "eye":"Samo za vozače · Kamion · Autobus · Dostava","h1":["Posao u Njemačkoj.","Direktno."],"lead":"Direktno zaposlenje kod njemačkog poslodavca – bez agencije za privremeno zapošljavanje. Svaka ponuda odmah pokazuje ono što je važno: vozačku, turu, povratak kući i vozilo.",
  "cta":["Prikaži ponude →","Prijavi se"],"why":[["Ugovor s poslodavcem","Ne radiš preko agencije – ugovor potpisuješ direktno s njemačkom firmom."],["Besplatno za vozače","Ne plaćaš ništa – ni prijavu, ni posredovanje."],["Pomoć oko vize","Pomažemo s dokumentima, vizom, priznavanjem vozačke i Kodom 95."]],
  "jobs":"Aktuelne ponude","note":"Opisi ponuda su na njemačkom. Pitanja? Piši nam na WhatsApp.","apply":["Prijava za 60 sekundi","Bez naloga, bez lozinke. Javljamo se preko WhatsAppa ili telefonom."],
  "lbl":{"fakt":"Sve informacije","ans":"Odgovor za 48 h","lic":"Vozačka","tour":"Tura","home":"Povratak kući","veh":"Vozilo","go":"Detalji i prijava","top":"TOP"},"geo":"Za vozače koji žive u EU, u Ujedinjenom Kraljevstvu ili na Zapadnom Balkanu ili imaju državljanstvo tih zemalja.","wa":"Piši nam na WhatsApp"}}

def langpage(l):
    t = LP[l]
    h = head(t["title"], t["desc"], f"{l}/", hreflang()).replace('<html lang="de">', f'<html lang="{l}">')
    return up(h) + nav("../") + f'''
<main>
{hero_d(t["eye"], t["h1"][0], t["h1"][1], t["lead"], [t["cta"][0], t["cta"][1], ALARM[l][2]], "../", "#bewerben")}
<section style="padding-top:40px"><div class="w"><div class="usp" style="grid-template-columns:repeat(3,1fr)">{"".join(f'<div class="rv"><span class="n">0{i+1}</span><h3>{E(a)}</h3><p>{E(c)}</p></div>' for i,(a,c) in enumerate(t["why"]))}</div></div></section>
<section id="jobs" style="padding-top:0"><div class="w"><div class="eye rv">{E(t["jobs"])}</div><p class="note rv" style="margin-bottom:22px">{E(t["note"])}</p><div class="jobs" id="joblist">{job_list(JOBS,"../",l)}</div></div></section>
{partner_block("../")}
{alarm_block(l)}
{visum_teaser(l, "../")}
<section id="bewerben" style="background:var(--asph)"><div class="w ap">
<div><div class="clock rv">60<span>s</span></div><h2 class="rv" style="font-size:clamp(36px,4.6vw,64px);margin:18px 0">{E(t["apply"][0])}</h2>
<p class="lead rv">{E(t["apply"][1])}</p>
<p class="rv" style="margin-top:22px"><a class="btn o" href="{WA}" target="_blank" rel="noopener">{E(t["wa"])}</a></p></div>
{APPLY}</div></section>
</main>
<script>window.JOBS={json.dumps(JOBS,ensure_ascii=False)};window.I18N={json.dumps(I18N,ensure_ascii=False)};window.LANG="{l}";window.LBL={json.dumps(lbl(l),ensure_ascii=False)};window.JOBBASE="../";window.ADS={json.dumps(wp_ads("liste","../",l),ensure_ascii=False)};</script>''' + foot("../")

def newspage():
    return head("News für Berufskraftfahrer – Maut, Führerschein, Visum | Fahrerjobs direkt", "Aktuelle Meldungen für LKW- und Busfahrer und ihre Arbeitgeber: Maut, Führerschein, Code 95, Visum, Arbeitsmarkt – kurz erklärt mit Quelle.", "news.html") + nav() + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="index.html">Start</a> / News</div><div class="eye">Aktuell</div>
<h1>News für <em>Fahrer.</em></h1><p class="lead" style="margin-top:22px">Täglich geprüft: Was sich bei Maut, Führerschein, Visum und Arbeitsmarkt ändert – in zwei Sätzen erklärt, immer mit Link zur Quelle.</p></div></section>
<section style="padding-top:10px"><div class="w"><div class="news">{news_cards(NEWS)}</div><div style="margin-top:30px;max-width:560px">{wp_one("news")}</div>
<p class="note" style="margin-top:30px">Zusammenfassungen von Fahrerjobs direkt. Maßgeblich ist immer die verlinkte Originalquelle. Stand: {fmt_d(TODAY.isoformat())}.</p></div></section></main>''' + foot()

def preise_js():
    d = {k:{"name":v["name"],"preis":v["preis"]} for k,v in CFG["preise"].items()}
    if WERBUNG_AKTIV: d["werbung"] = {"name":CFG["werbung"]["name"],"preis":CFG["werbung"]["preis"]}
    if GRATIS_AKTIV: d["gratis"] = {"name":G["name"],"preis":"0"}
    for k in WP.get("pakete", []): d["wp_"+k["key"]] = {"name":"Werbepartner „"+k["name"]+"“","preis":k["preis"]}
    return d


ALARM = {
 "de":["Job-Alarm aufs Handy","Neue Jobs, die zu deinem Führerschein passen, kommen per WhatsApp – in deiner Sprache. Kostenlos, jederzeit abbestellbar.","Job-Alarm per WhatsApp","Hallo, ich möchte den Job-Alarm (Deutsch). Führerschein: … Wohnort/Land: …"],
 "en":["Job alerts on your phone","New jobs that match your licence come via WhatsApp – in your language. Free, cancel any time.","Get job alerts on WhatsApp","Hello, I would like job alerts (English). Licence: … Country/city: …"],
 "pl":["Powiadomienia o pracy na telefon","Nowe oferty pasujące do Twojego prawa jazdy dostaniesz przez WhatsApp – w Twoim języku. Bezpłatnie, możesz zrezygnować w każdej chwili.","Powiadomienia przez WhatsApp","Dzień dobry, chcę otrzymywać powiadomienia o pracy (polski). Prawo jazdy: … Kraj/miasto: …"],
 "ro":["Alerte de joburi pe telefon","Joburile noi potrivite permisului tău vin pe WhatsApp – în limba ta. Gratuit, te poți dezabona oricând.","Alerte pe WhatsApp","Bună ziua, vreau alerte de joburi (română). Permis: … Țara/orașul: …"],
 "sq":["Njoftime pune në telefon","Punët e reja që i përshtaten patentës sate vijnë në WhatsApp – në gjuhën tënde. Falas, mund të çregjistrohesh kur të duash.","Njoftime në WhatsApp","Përshëndetje, dua njoftime pune (shqip). Patenta: … Shteti/qyteti: …"],
 "bs":["Obavještenja o poslu na mobitel","Novi poslovi za tvoju vozačku stižu preko WhatsAppa – na tvom jeziku. Besplatno, možeš se odjaviti bilo kada.","Obavještenja na WhatsApp","Zdravo, želim obavještenja o poslovima (BHS). Vozačka: … Država/grad: …"]}
def alarm_block(l):
    t = ALARM[l]; ch = CFG.get("whatsapp_kanal",{}).get(l,"")
    import urllib.parse
    href = ch or (WA + "?text=" + urllib.parse.quote("JOB-ALARM – " + t[3]))
    return f'''<section class="alarm-s" id="alarm" style="padding-top:0"><div class="w"><div class="alarm rv"><div class="al-ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#111" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg></div>
<div><h2>{E(t[0])}</h2><p>{E(t[1])}</p></div><a class="btn wa" href="{E(href)}" target="_blank" rel="noopener">{E(t[2])} →</a></div></div></section>'''

ALARM_VERSION = "Jobalarm-Einwilligung v1 (05.12.2026)"
ALARM_TEXT = "Ja, ich möchte den WhatsApp-Jobalarm von PS Personalvermittlung (Fahrerjobs direkt). Ich bekomme nur dann eine Nachricht, wenn eine neue Stelle online geht, die zu meinen Angaben passt – keine Werbung. Abmelden jederzeit mit der Nachricht STOP."
def jobalarm_block():
    """WhatsApp-Jobalarm: freiwillige Anmeldung mit eigener, getrennter Einwilligung (Nachweis per E-Mail mit Zeitstempel und Textversion)."""
    return f"""<section class="s-alarm" id="alarm"><div class="w al2">
<div class="rv"><h2>Keinen passenden Job <em>mehr verpassen.</em></h2>
<p class="lead">Erhalte passende neue Fahrerjobs direkt über WhatsApp. Du sagst uns, was du suchst – wir melden uns nur, wenn eine neue Stelle dazu passt.</p>
<ul class="al-pts"><li>Nur passende neue Stellen, keine Werbung</li><li>Abmelden jederzeit mit <b>STOP</b></li><li>Kostenlos, deine Nummer geht an keinen Arbeitgeber</li></ul></div>
<form class="f al-f rv" id="alarmf" action="https://formsubmit.co/{MAIL}" method="POST" novalidate>
<input type="hidden" name="_subject" value="Job-Alarm Anmeldung (Fahrerjobs)"><input type="hidden" name="_template" value="table"><input type="hidden" name="_captcha" value="false"><input type="hidden" name="_next" value="">
<input type="text" name="_honey" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
<input type="hidden" name="Quelle" value="fahrerjobs-direkt.de Job-Alarm"><input type="hidden" name="Einwilligungstext" value="{E(ALARM_VERSION)}: {E(ALARM_TEXT)}"><input type="hidden" name="Kampagne" value="">
<label>Mobilnummer mit Ländervorwahl *<input name="WhatsApp" type="tel" inputmode="tel" autocomplete="tel" placeholder="+49 170 1234567" pattern="\\+[0-9 ]{{8,20}}" required><small class="hlp">Mit + und Ländervorwahl, z. B. +49, +48, +40, +355</small></label>
<label>Berufsgruppe *<select name="Berufsgruppe" required><option value="">Bitte wählen</option>{"".join(f'<option value="{E(t)}">{E(t)}</option>' for k,t,s in KATS)}</select></label>
<div><span class="fl">Führerschein / Schein</span><div class="ck">{"".join(f'<label><input type="checkbox" name="Fuehrerschein" value="{k}">{k}</label>' for k in LICS)}</div></div>
<div class="r2"><label>Wunschregion<input name="Region" placeholder="z. B. Raum Stuttgart oder PLZ 70"></label><label>Umkreis<select name="Umkreis"><option>bis 25 km</option><option selected>bis 50 km</option><option>bis 100 km</option><option>ganz Deutschland</option><option>auch Ausland</option></select></label></div>
<label>Arbeitszeit<select name="Arbeitszeit"><option value="">egal</option><option>Vollzeit</option><option>Teilzeit</option><option>Minijob</option></select></label>
<label class="cons"><input type="checkbox" name="Einwilligung_Jobalarm" value="JA" required><span>{E(ALARM_TEXT)} Details: <a href="datenschutz.html#jobalarm">Datenschutz</a>.</span></label>
<p class="ferr" role="alert" hidden></p>
<button class="btn wa" type="submit">WhatsApp-Jobalarm aktivieren</button>
</form></div></section>"""

VIS = json.load(open(f"{SRC}/visum.json", encoding="utf8"))
VTEASE = {"de":["Visum-Lotse","Vom Westbalkan zum Fahrerjob in Deutschland – Schritt für Schritt, für jedes Land."],
 "sq":["Udhëzues për vizën","Nga Ballkani Perëndimor te një punë shoferi në Gjermani – hap pas hapi."],
 "bs":["Vodič za vizu","Sa Zapadnog Balkana do posla vozača u Njemačkoj – korak po korak."],
 "en":["Visa guide","From the Western Balkans to a driving job in Germany – step by step."]}
def visum_teaser(l, p=""):
    if l not in VTEASE: return ""
    t = VTEASE[l]
    chips = "".join(f'<a class="chip" href="{p}visum/{c["slug"]}.html">{E(c["de"] if l=="de" else c["name"])}</a>' for c in VIS["laender"])
    return f'<section style="padding-top:0"><div class="w"><div class="vt rv"><div class="eye">{E(t[0])}</div><p class="lead" style="margin:0 0 18px">{E(t[1])}</p><div class="chips">{chips}</div></div></div></section>'

def fs_text(c, T):
    s = T["frei"] if c["fs"]=="frei" else (T["neu"] or T["frei"])
    s = s.replace("{land}", c["de"]).replace("{aus}", c["aus"])
    if c["extra"]: s += T.get(c["extra"],"")
    return s

def visum_country(c):
    l = c["lang"]; T = VIS["t"][l]
    land = c["de"] if l=="de" else c["name"]
    sq = T["sqlang"]
    steps = ""
    for i,(h,txt) in enumerate(T["s"]):
        txt = txt.replace("{stadt}", c["stadt_loc"]).replace("{fs}", fs_text(c,T)).replace("{sq}", sq)
        steps += f'<li class="rv"><span class="vn">{i+1}</span><div><h3>{E(h)}</h3><p>{E(txt)}</p></div></li>'
    title = T["title"].replace("{land}", land).replace("{aus}", c["aus"])
    lp = l if l in LANGS else "en"
    h = head(title+" | Fahrerjobs direkt", T["intro"], f"visum/{c['slug']}.html").replace('<html lang="de">', f'<html lang="{l}">')
    src = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a></li>' for n,u in VIS["quellen"])
    return up(h) + nav("../") + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="../{lp}/index.html">Fahrerjobs direkt</a> / <a href="index.html">Visum</a> / {E(land)}</div><div class="eye">{E(VTEASE.get(l,VTEASE["en"])[0])} · {E(land)}</div>
<h1 style="font-size:clamp(40px,7vw,96px)">{E(title)}</h1><p class="lead" style="margin-top:22px">{E(T["intro"])}</p>
<p style="margin-top:26px"><a class="btn y" href="../{lp}/index.html#bewerben">{E(T["cta"])} →</a></p></div></section>
<section style="padding-top:10px"><div class="w vg"><ol class="vsteps">{steps}</ol>
<aside><div class="vbox rv"><h3>{E(T["a45t"])}</h3><p>{E(T["a45"])}</p></div><div class="vbox rv"><h3>{E(T["wbt"])}</h3><p>{E(T["wb"])}</p></div>
<div class="vbox rv hl"><p style="margin:0 0 14px;font-weight:700">{E(T["help"])}</p><a class="btn y" href="../{lp}/index.html#bewerben" style="width:100%">{E(T["cta"])} →</a></div></aside></div>
<div class="w"><p class="note" style="margin-top:34px">{E(T["disc"].replace("{stand}", VIS["stand"]))}</p><div class="note"><b>{E(T["src"])}:</b><ul class="vsrc">{src}</ul></div></div></section></main>''' + foot("../")

def visum_index():
    T = VIS["t"]["de"]
    rows = "".join(f'<tr><td><a href="{c["slug"]}.html">{E(c["de"])}</a></td><td>{"ohne Prüfung umschreibbar" if c["fs"]=="frei" else "neu erwerben (in DE, mit Arbeitsvertrag möglich)"}</td><td>Deutsche Botschaft {E(c["stadt"])}</td><td><a href="{c["slug"]}.html">{ {"sq":"Shqip","bs":"BHS","en":"English"}[c["lang"]] } →</a></td></tr>' for c in VIS["laender"])
    steps = "".join(f'<li class="rv"><span class="vn">{i+1}</span><div><h3>{E(h)}</h3><p>{E(txt.replace("{stadt}","deinem Land").replace("{fs}","Je nach Land ohne Prüfung umschreibbar oder in Deutschland neu zu erwerben – siehe Tabelle.").replace("{sq}",""))}</p></div></li>' for i,(h,txt) in enumerate(T["s"]))
    src = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a></li>' for n,u in VIS["quellen"])
    return up(head("Visum-Lotse: Berufskraftfahrer vom Westbalkan nach Deutschland | Fahrerjobs direkt","Schritt für Schritt: Visum, § 24a BeschV, Führerschein-Umschreibung und Code 95 für LKW- und Busfahrer aus Albanien, Kosovo, Bosnien, Serbien, Montenegro und Nordmazedonien.","visum/")) + nav("../") + f'''
<main><section class="ph"><div class="w"><div class="crumb"><a href="../index.html">Start</a> / Visum-Lotse</div><div class="eye">Visum-Lotse</div>
<h1>Vom Westbalkan<br><em>ans Steuer.</em></h1><p class="lead" style="margin-top:22px">Für Fahrer und Arbeitgeber: Was Berufskraftfahrer aus den sechs Westbalkan-Staaten für einen Job in Deutschland brauchen – kurz, geprüft, mit Quellen.</p></div></section>
<section style="padding-top:10px"><div class="w"><div class="tbl rv"><table><thead><tr><th>Land</th><th>Führerschein C/CE/D/DE</th><th>Visum bei</th><th>Lotse</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="vg" style="margin-top:40px"><ol class="vsteps">{steps}</ol><aside><div class="vbox rv"><h3>{E(T["a45t"])}</h3><p>{E(T["a45"])}</p></div><div class="vbox rv"><h3>{E(T["wbt"])}</h3><p>{E(T["wb"])}</p></div><div class="vbox rv hl"><p style="margin:0 0 14px;font-weight:700">Arbeitgeber? Wir übernehmen Suche, Unterlagen und Begleitung bis zum Arbeitsbeginn.</p><a class="btn y" href="https://www.ps-personalvermittlung.de/" style="width:100%">PS Personalvermittlung →</a></div></aside></div>
<p class="note" style="margin-top:34px">{E(T["disc"].replace("{stand}", VIS["stand"]))}</p><div class="note"><b>Quellen:</b><ul class="vsrc">{src}</ul></div></div></section></main>''' + foot("../")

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

def build():
    if os.path.exists(OUT):
        for n in os.listdir(OUT):
            if n not in KEEP and not n.startswith(".") and not (n.startswith("google") and n.endswith(".html")): (shutil.rmtree if os.path.isdir(f"{OUT}/{n}") else os.remove)(f"{OUT}/{n}")
    os.makedirs(f"{OUT}/stellen", exist_ok=True)
    for f in ("style.css","app.js"): shutil.copy(f"{SRC}/{f}", f"{OUT}/{f}")
    shutil.copytree(f"{SRC}/icons", f"{OUT}/icons"); shutil.copy(f"{SRC}/icons/favicon.ico", f"{OUT}/favicon.ico"); open(f"{OUT}/favicon.svg","w").write(LOGO.replace(' aria-hidden="true"',' xmlns="http://www.w3.org/2000/svg"'))
    if os.path.isdir(f"{SRC}/logos"): shutil.copytree(f"{SRC}/logos", f"{OUT}/logos")
    shutil.copytree(f"{SRC}/media", f"{OUT}/media")
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import social
    for j in JOBS: social.make(j, f"{OUT}/social", SITE.replace("https://www.","").rstrip("/"))
    man = {"name":"Fahrerjobs direkt – Jobs nur für Fahrer","short_name":"Fahrerjobs","description":"Fahrerjobs: LKW, Bus, Zustellung, Taxi, Krankentransport, Stapler, Bagger, Kran. Bewerben in 60 Sekunden.","lang":"de","start_url":"./index.html?app=1","scope":"./","id":"./","display":"standalone","orientation":"portrait","background_color":"#050506","theme_color":"#050506","categories":["business","productivity"],
      "icons":[{"src":"icons/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icons/icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icons/maskable-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}],
      "shortcuts":[{"name":"Jobs ansehen","url":"./index.html#jobs"},{"name":"Bewerben","url":"./index.html#bewerben"},{"name":"Anzeige aufgeben","url":"./arbeitgeber.html#anzeige"}]}
    json.dump(man, open(f"{OUT}/manifest.webmanifest","w",encoding="utf8"), ensure_ascii=False, indent=1)
    open(f"{OUT}/sw.js","w",encoding="utf8").write(open(f"{SRC}/sw.js",encoding="utf8").read().replace("__VER__",VER))
    json.dump(JOBS, open(f"{OUT}/jobs.json","w",encoding="utf8"), ensure_ascii=False, indent=1)
    open(f"{OUT}/upload-ok.html","w").write('<!doctype html><html lang="de"><meta charset="utf-8"><meta name="robots" content="noindex"><title>OK</title>OK</html>')
    pages = {"index.html":index(),"arbeitgeber.html":arbeitgeber(),"danke-fahrer.html":danke("fahrer"),"danke-arbeitgeber.html":danke("arbeitgeber"),
             "impressum.html":legal("impressum"),"datenschutz.html":legal("datenschutz"),"agb.html":legal("agb"),"zahlung.html":legal("zahlung")}
    pages["news.html"] = newspage()
    pages["offline.html"] = offline(); pages["schild.html"] = schildpage(); shutil.copy(f"{SRC}/schild.js", f"{OUT}/schild.js")
    if WP.get("aktiv"): pages["werben.html"] = werben()
    for n,c in pages.items(): open(f"{OUT}/{n}","w",encoding="utf8").write(c)
    os.makedirs(f"{OUT}/visum", exist_ok=True)
    open(f"{OUT}/visum/index.html","w",encoding="utf8").write(visum_index())
    for c in VIS["laender"]: open(f"{OUT}/visum/{c['slug']}.html","w",encoding="utf8").write(visum_country(c))
    for l in LANGS[1:]:
        os.makedirs(f"{OUT}/{l}", exist_ok=True); open(f"{OUT}/{l}/index.html","w",encoding="utf8").write(langpage(l))
    for j in JOBS: open(f"{OUT}/stellen/{j['id']}.html","w",encoding="utf8").write(jobpage(j))
    open(f"{OUT}/kontakt.html","w",encoding="utf8").write(kontakt())
    for sl in CATPAGES: open(f"{OUT}/{sl}.html","w",encoding="utf8").write(catpage(sl))
    # Sitemap + Job-Feed (für Jobbörsen)
    urls = ["", *[f"{k}.html" for k in CATPAGES], "kontakt.html", "arbeitgeber.html", "schild.html", "werben.html", "news.html", "zahlung.html", "visum/"] + [f"visum/{c['slug']}.html" for c in VIS["laender"]] + [f"{l}/" for l in LANGS[1:]] + [f"stellen/{j['id']}.html" for j in JOBS]
    open(f"{OUT}/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>" for u in urls)+"</urlset>")
    INDEXNOW_KEY = "6be701a24e5d4d36b41cd4551d2a09fe"  # IndexNow-Schluessel (Bing & Co.), muss im Root bleiben
    open(f"{OUT}/{INDEXNOW_KEY}.txt","w").write(INDEXNOW_KEY)
    open(f"{OUT}/CNAME","w").write((os.environ.get("FJ_CNAME") or "www.fahrerjobs-direkt.de").strip()+"\n")
    open(f"{OUT}/robots.txt","w").write(f"User-agent: *\nAllow: /\nDisallow: /danke-fahrer.html\nDisallow: /danke-arbeitgeber.html\nDisallow: /upload-ok.html\nDisallow: /_quelle/\nSitemap: {SITE}sitemap.xml\n")
    write_feeds()
    print("ok", len(pages)+len(JOBS), "Seiten")

if __name__ == "__main__": build()
