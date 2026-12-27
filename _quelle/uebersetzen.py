"""Eine Vorlage, sechs Sprachen.
Jede Seite wird in build.py nur einmal geschrieben: auf Deutsch. Diese Datei macht daraus die Fassung in en, pl, ro, sq und bs:
Sie ersetzt jeden sichtbaren Text durch die Übersetzung aus src/texte.json, passt die Links an und meldet, was noch fehlt.
Fehlt eine Übersetzung, bleibt der deutsche Text stehen (als Deutsch ausgezeichnet). Ein Block kann so nie verschwinden.

src/texte.json: {"gleich": [...], "texte": {"<deutscher Text>": {"en": "...", "pl": "...", ...}}}
Der Schlüssel ist der deutsche Text; <1>…</1> und <2/> stehen für Auszeichnungen und Umbrüche im Satz (Link, fett, <br>).
Ändert sich im deutschen Text nur eine Zahl (Preis, Datum), wird sie in der Übersetzung mitgeändert."""
import os, re, json, html, posixpath
import i18n
_H = os.path.dirname(os.path.abspath(__file__))
_D = json.load(open(os.path.join(_H, "src", "texte.json"), encoding="utf8"))
TEXTE, GLEICH = _D["texte"], set(_D["gleich"])
SEITEN = set()          # Pfade (ab Wurzel), die es in jeder Sprache gibt; füllt build.py
FEHLT = {}              # Sprache -> {Text: Seite}
BLOCK_ATTR = re.compile(r'\s(data-(n|v|t|o)=|data-z\b|translate="no")')
INLINE = {"a","b","strong","em","i","u","s","small","span","br","wbr","sup","sub","abbr","time"}
VOID = {"br","img","input","meta","link","source","hr","wbr"}
TOK = re.compile(r'<!--=-->.*?<!--/=-->|<!--.*?-->|<(script|style|svg|noscript|canvas)\b(?:[^"\'>]|"[^"]*"|\'[^\']*\')*>.*?</\1>|<!DOCTYPE[^>]*>|</?[a-zA-Z](?:[^"\'>]|"[^"]*"|\'[^\']*\')*>', re.S | re.I)
def fertig(h):
    """Markiert einen Teil, der schon in der Zielsprache steht und dessen Links schon stimmen"""
    return "<!--=-->" + roh(h) + "<!--/=-->"
def roh(h): return h.replace("<!--=-->", "").replace("<!--/=-->", "")
class K:
    __slots__ = ("art","tag","raw","ende")
    def __init__(s, art, tag, raw): s.art, s.tag, s.raw, s.ende = art, tag, raw, None
def zerlegen(h):
    t, pos, st = [], 0, []
    for m in TOK.finditer(h):
        if m.start() > pos: t.append(K("t", "", h[pos:m.start()]))
        r = m.group(0); pos = m.end()
        if m.group(1) or r.startswith("<!"): t.append(K("x", "", r)); continue
        tag = re.match(r'</?([a-zA-Z0-9]+)', r).group(1).lower()
        if r.startswith("</"):
            k = K("c", tag, r); t.append(k)
            for i in range(len(st) - 1, -1, -1):
                if t[st[i]].tag == tag: t[st[i]].ende = len(t) - 1; del st[i:]; break
        elif tag in VOID or r.endswith("/>"): t.append(K("v", tag, r))
        else: t.append(K("o", tag, r)); st.append(len(t) - 1)
    if pos < len(h): t.append(K("t", "", h[pos:]))
    return t
_BU = re.compile(r'[^\W\d_]', re.U)
def _buch(s): return bool(_BU.search(html.unescape(s)))
def _inline(t, a, b):
    for i in range(a, b):
        k = t[i]
        if k.art == "x" or k.art in "ov" and (k.tag not in INLINE or BLOCK_ATTR.search(k.raw)): return False
    return True
def abschnitte(t, a, b, aus):
    """Sammelt die Bereiche (von, bis), die je einen übersetzbaren Satz bilden"""
    lauf, i = [], a
    def zu():
        if not lauf: return
        if any(t[x].art == "t" and _buch(t[x].raw) for x, y in lauf if y == x + 1):
            while t[lauf[0][0]].art == "v" or t[lauf[0][0]].art == "t" and not t[lauf[0][0]].raw.strip(): lauf.pop(0)
            while t[lauf[-1][0]].art == "v" or t[lauf[-1][0]].art == "t" and not t[lauf[-1][0]].raw.strip(): lauf.pop()
            aus.append((lauf[0][0], lauf[-1][1]))
        else:
            for x, y in lauf:
                if t[x].art == "o": abschnitte(t, x + 1, y - 1, aus)
        lauf.clear()
    while i < b:
        k = t[i]
        if k.art == "t": lauf.append((i, i + 1)); i += 1
        elif k.art == "v" and k.tag in ("br", "wbr"): lauf.append((i, i + 1)); i += 1
        elif k.art == "o" and k.ende is not None and k.ende < b:
            if k.tag in INLINE and not BLOCK_ATTR.search(k.raw) and _inline(t, i + 1, k.ende): lauf.append((i, k.ende + 1))
            else:
                zu()
                if 'translate="no"' not in k.raw: abschnitte(t, i + 1, k.ende, aus)
            i = k.ende + 1
        else: zu(); i += 1
    zu(); return aus
def schluessel(t, a, b):
    s, n, st, te = "", 0, [], {}
    for i in range(a, b):
        k = t[i]
        if k.art == "t": s += html.unescape(k.raw)
        elif k.art == "o": n += 1; st.append(n); te[n] = [i, None]; s += f"<{n}>"
        elif k.art == "c":
            if st: x = st.pop(); te[x][1] = i; s += f"</{x}>"
        else: n += 1; te[n] = [i, None]; s += f"<{n}/>"
    return re.sub(r"[ \t\r\n]+", " ", s).strip(), te
ZAHL = re.compile(r"\d[\d.,]*\d|\d")
_muster = {}
def _ohne(s): return ZAHL.sub("#", s)
for _k in TEXTE: _muster.setdefault(_ohne(_k), _k)
def uebersetzt(s, l):
    """Übersetzung eines deutschen Textes oder None"""
    if s in GLEICH or not _buch(s): return s
    e = TEXTE.get(s)
    if e and e.get(l): return e[l]
    e = i18n.WERTE.get(s, {}).get(l) or i18n.OPT.get(l, {}).get(s)  # feste Werte der Stellen und Auswahltexte des Formulars
    if e: return e.replace("|", " ")
    k = _muster.get(_ohne(s)) if re.search(r"\d", s) else None  # nur Zahlen anders: Zahlen übernehmen
    if k and TEXTE[k].get(l):
        alt, neu, u = ZAHL.findall(re.sub(r"</?\d+/?>", "", k)), ZAHL.findall(re.sub(r"</?\d+/?>", "", s)), TEXTE[k][l]
        teile = re.split(r"(</?\d+/?>)", u)
        for x, y in dict(zip(alt, neu)).items():
            if x == y: continue
            ok = False
            for i in range(0, len(teile), 2):
                z = re.sub(r"(?<![\d.,])" + re.escape(x) + r"(?![\d]|[.,]\d)", "\x00" + y + "\x00", teile[i]); ok |= z != teile[i]; teile[i] = z
            if not ok: return None
        return "".join(teile).replace("\x00", "")
    return None
def melden(s, l, pfad): FEHLT.setdefault(l, {}).setdefault(s, pfad)
def text(s, l, pfad="", still=False):
    if l == "de": return s
    u = uebersetzt(s, l)
    if u is None and not still: melden(s, l, pfad)
    return s if u is None else u
_ATTR = re.compile(r'(?<=\s)(alt|title|aria-label|placeholder|label|data-an|data-aus)="([^"]*)"')
_URL = re.compile(r'(?<=\s)(href|src|poster|action|data-quer|data-hoch|srcset)="([^"]*)"')
def _adr(u, pfad):
    if not u or re.match(r'[a-zA-Z][a-zA-Z0-9+.-]*:|/|#|\?', u): return u
    z = posixpath.normpath(posixpath.join(posixpath.dirname(pfad), re.split(r"[?#]", u)[0]))
    return u if z in SEITEN else "../" + u
def marke(raw, l, pfad):
    """Ein Tag: Beschriftungen übersetzen, Links anpassen"""
    def at(m): return m.group(0) if not _buch(m.group(2)) else f'{m.group(1)}="{html.escape(text(html.unescape(m.group(2)), l, pfad))}"'
    if re.match(r'<html\b', raw): return re.sub(r'lang="de"', f'lang="{l}"', raw)
    if re.match(r'<meta\b', raw):
        if re.search(r'(name="description"|property="og:(title|description|image:alt)")', raw):
            return re.sub(r'content="([^"]*)"', lambda m: f'content="{html.escape(text(html.unescape(m.group(1)), l, pfad))}"', raw)
        return raw
    raw = _ATTR.sub(at, raw)
    def ur(m):
        if m.group(1) == "srcset": return 'srcset="' + ", ".join(" ".join([_adr(x.split()[0], pfad)] + x.split()[1:]) for x in m.group(2).split(",")) + '"'
        return f'{m.group(1)}="{_adr(m.group(2), pfad)}"'
    return _URL.sub(ur, raw)
def um(h, l, pfad):
    """Deutsche Seite oder ein Teil davon -> Fassung in Sprache l. pfad = Pfad der deutschen Seite ab Wurzel."""
    if l == "de": return roh(h)
    t = zerlegen(h); ab = abschnitte(t, 0, len(t), []); weg = {}
    eltern = {}
    for i, k in enumerate(t):
        if k.art == "o" and k.tag == "option" and k.ende and not re.search(r'\svalue=', k.raw): eltern[i] = k.ende
    for i, e in eltern.items():  # Formulare schicken immer den deutschen Wert, damit die Mails lesbar bleiben
        v = html.unescape("".join(x.raw for x in t[i + 1:e] if x.art == "t")).strip()
        if _buch(v): t[i].raw = t[i].raw[:-1] + f' value="{html.escape(v)}">'
    aus = {i: marke(k.raw, l, pfad) if k.art in "ov" else roh(k.raw) if k.art == "x" else k.raw for i, k in enumerate(t)}
    for a, b in ab:
        s, te = schluessel(t, a, b); u = uebersetzt(s, l)
        vor = re.match(r"\s*", t[a].raw).group(0) if t[a].art == "t" else ""; nach = re.search(r"\s*$", t[b - 1].raw).group(0) if t[b - 1].art == "t" else ""
        if u is None:
            melden(s, l, pfad); vt = next((t[i].tag for i in range(a - 1, -1, -1) if t[i].art == "o" and t[i].ende and t[i].ende >= b), "")
            if vt not in ("option", "title"): weg[a] = vor + '<span lang="de">' + "".join(aus[i] for i in range(a, b)).strip() + "</span>" + nach; weg.update({i: "" for i in range(a + 1, b)})
            continue
        z = ""
        for x in re.split(r"(</?\d+/?>)", u):
            m = re.fullmatch(r"<(/?)(\d+)(/?)>", x)
            if not m: z += html.escape(x, quote=False); continue
            i, e = te[int(m.group(2))]; z += aus[e] if m.group(1) else aus[i]
        weg[a] = vor + z + nach; weg.update({i: "" for i in range(a + 1, b)})
    return "".join(weg.get(i, aus[i]) for i in range(len(t)))
def pruefen():
    """Fehler in src/texte.json: Marken im Satz müssen in jeder Übersetzung genau einmal vorkommen"""
    f = []
    for s, e in TEXTE.items():
        m = sorted(re.findall(r"</?\d+/?>", s))
        for l, u in e.items():
            if sorted(re.findall(r"</?\d+/?>", u)) != m: f.append((l, s, u))
    return f
