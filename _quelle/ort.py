"""Ortseingabe: Feld (ort_feld) und Koordinaten der Stellenorte (geo_attr). Daten: src/orte.txt, orte/stellen.json."""
import os, re, json, html, hashlib
_H = os.path.dirname(os.path.abspath(__file__))
_TXT = os.path.join(_H, "src", "orte.txt")
DE = {"feld": "Dein Ort oder deine PLZ", "bsp": "z. B. Heilbronn", "los": "Aufs Schild", "leer": "Dein Ort", "job": "nächster Job",
      "nah": "unter 5 km", "luft": "ca. {km} km Luftlinie", "treffer": "Nächste Stelle: {ort}, ca. {km} km Luftlinie.",
      "fern": "Im Umkreis von 100 km haben wir gerade keine passende Stelle. Die nächste liegt ca. {km} km Luftlinie entfernt.",
      "kein": "Diesen Ort haben wir nicht gefunden. Versuch es mit der nächsten größeren Stadt.", "ohne": "Ohne Ort weiter",
      "weg": "Ort entfernen", "sort": "Sortiert nach Entfernung von {ort}", "unbek": "Entfernung unbekannt",
      "ohnef": "Ohne Filter: {ort}, {luft}.", "meint": "Meintest du:",
      "priv": "Dein Ort bleibt auf deinem Gerät. Wir übertragen ihn nicht."}
LAENDER = {"Baden-Württemberg": "01", "Bayern": "02", "Bremen": "03", "Hamburg": "04", "Hessen": "05", "Niedersachsen": "06",
    "Nordrhein-Westfalen": "07", "Rheinland-Pfalz": "08", "Saarland": "09", "Schleswig-Holstein": "10", "Brandenburg": "11",
    "Mecklenburg-Vorpommern": "12", "Sachsen": "13", "Sachsen-Anhalt": "14", "Thüringen": "15", "Berlin": "16"}
_cache = {}

def texte(l="de"):
    f = os.path.join(_H, "src", "ort.json")
    d = {}
    if os.path.exists(f):
        d = json.load(open(f, encoding="utf8")); d = d.get("texte", d)
    return {**DE, **d.get("de", {}), **d.get(l, {})}

def _ver():
    if "ver" not in _cache: _cache["ver"] = hashlib.md5(open(_TXT, "rb").read()).hexdigest()[:8]
    return _cache["ver"]

def _orte():
    """(Name, Land/Bundesland-Code) -> (lat, lon); bei Gleichnamigen gewinnt der größte Ort (Datei ist sortiert)."""
    if "orte" not in _cache:
        d = {}
        for z in open(_TXT, encoding="utf8").read().split("\n#PLZ\n")[0].split("\n"):
            n, a, o, x = z.split(";")
            for name in n.split("="):
                d.setdefault((name.lower(), x), (int(a) / 100, int(o) / 100))
        _cache["orte"] = d
    return _cache["orte"]

def punkt(ort, region="", land="DE"):
    """Koordinate eines Stellenorts oder None. Deutsche Orte nur mit passendem Bundesland."""
    hand = json.load(open(os.path.join(_H, "orte", "stellen.json"), encoding="utf8"))
    k = f"{ort}|{region}"
    if k in hand: return tuple(hand[k]) if hand[k] else None
    d = _orte(); name = re.sub(r"\s*\(.*?\)| bei .*$|,.*$", "", ort).strip().lower()
    if land != "DE": return d.get((name, land))
    codes = [LAENDER[region]] if region in LAENDER else list(LAENDER.values()) if not region else []
    treffer = [d[(name, c)] for c in codes if (name, c) in d]
    if len(treffer) == 1: return treffer[0]
    print(f"ort.py: kein eindeutiger Treffer für {k!r}, bitte in orte/stellen.json ergänzen")
    return None

def stellen(j):
    """[(Ortsname, (lat, lon)), …] einer Stelle; Unbekanntes fehlt."""
    orte = (j.get("google") or {}).get("orte") or [{"ort": j["ort"]}]
    r = [(o["ort"], punkt(o["ort"], o.get("region", ""), j.get("land", "DE"))) for o in orte]
    return [(n, p) for n, p in r if p]

def geo_attr(j):
    s = stellen(j)
    if not s: return ""
    return f' data-geo="{";".join(f"{a:.2f},{o:.2f}" for _, (a, o) in s)}" data-gn="{html.escape(";".join(n for n, _ in s))}"'

def ort_feld(l, p="", id="ort", kompakt=False):
    """HTML des Eingabefelds. l = Sprache, p = Pfad zur Wurzel. kompakt = helle Fassung über der Stellenliste."""
    t = texte(l); e = html.escape
    los = "" if kompakt else f'<button type="button" class="ortf-los">{e(t["los"])}</button>'
    ohne = "" if kompakt else f'<a class="ortf-ohne" href="#jobs" data-los>{e(t["ohne"])}</a>'
    return f'''<div class="ortf{" kompakt" if kompakt else ""}" id="{id}" data-l="{l}" data-orte="{p}orte.txt?v={_ver()}" data-t="{e(json.dumps(t, ensure_ascii=False))}">
<label class="ortf-lb" for="{id}-in">{e(t["feld"])}</label>
<div class="ortf-z"><span class="ortf-e"><input id="{id}-in" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="{id}-ls" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="go" maxlength="60" placeholder="{e(t["bsp"])}"><button type="button" class="ortf-x" aria-label="{e(t["weg"])}" hidden>×</button></span>{los}<ul class="ortf-ls" id="{id}-ls" role="listbox" aria-label="{e(t["feld"])}" hidden></ul></div>
<p class="ortf-m" role="status"></p>
<p class="ortf-p">{e(t["priv"])}</p>{ohne}</div>'''

