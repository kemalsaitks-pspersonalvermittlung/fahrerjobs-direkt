"""Schriftzug des Scroll-Films als Umrisse: FAHRERJOBS DIREKT, das O ist ein rundes Fenster (dahinter dreht sich das Lkw-Rad).
   Ergebnis: _quelle/src/film/zug.json. Aufruf: python3 schriftzug.py"""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__)); Q = os.path.join(HERE, "..")
f = TTFont(os.path.join(Q, "fonts_ttf", "Anton-Regular.ttf")); GS = f.getGlyphSet(); CM = f.getBestCmap()
def glyph(ch):
    p = DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(p); return p.value
def box(ops):
    P = [q for o, a in ops for q in a if q]; return min(x for x, y in P), min(y for x, y in P), max(x for x, y in P), max(y for x, y in P)
CAP = box(glyph("H"))[3]; LUFT = .062; RAD = 1.10   # Buchstabenabstand und Raddurchmesser in Versalhöhen
def zeile(t):
    """Glyphen einer Zeile ab x=0, Versalhöhe 1; ein kleines o steht für das Rad"""
    x = 0; L = []
    for ch in t:
        if ch == "o": L.append((None, None, x)); x += RAD + LUFT; continue
        b = box(glyph(ch)); L.append((ch, glyph(ch), x - b[0] / CAP)); x += (b[2] - b[0]) / CAP + (LUFT * .45 if ch in "JA" else LUFT)
    return L, x - LUFT
def d(ops, dx, X, Y, K):
    t = lambda p: f"{round(X + (p[0]/CAP + dx)*K, 1):g} {round(Y - p[1]/CAP*K, 1):g}"; r = ""
    for o, a in ops:
        if o == "moveTo": r += "M" + t(a[0])
        elif o == "lineTo": r += "L" + t(a[0])
        elif o == "curveTo": r += "C" + " ".join(t(q) for q in a)
        elif o == "qCurveTo":
            pts = list(a)
            for i, c in enumerate(pts[:-1]):
                e = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i+1][0]) / 2, (c[1] + pts[i+1][1]) / 2); r += "Q" + t(c) + " " + t(e)
        elif o in ("closePath", "endPath"): r += "Z"
    return r
def satz(zeilen, W=1000, gap=42, breit=None):
    p = ""; y = 0; O = None
    for n, z in enumerate(zeilen):
        L, w = zeile(z); K = W / w if not breit or n == 0 else K; y += K + (gap if n else 0)
        if "o" in z: rand = (RAD - 1) / 2 * K; y += rand if n else rand
        for ch, o, dx in L:
            if ch is None: O = [round((dx + RAD/2) * K, 1), round(y - K/2, 1), round(RAD/2 * K, 1)]
            else: p += d(o, dx, 0, y, K)
        if "o" in z: y += rand
    return dict(b=W, h=round(y, 1), p=p, o=O, w2=round(w * K, 1), k=round(K, 1))
if __name__ == "__main__":
    J = dict(hoch=satz(["FAHRER", "JoBS", "DIREKT"], gap=30), quer=satz(["FAHRERJoBS", "DIREKT"], gap=16, breit=True))
    json.dump(J, open(os.path.join(Q, "src", "film", "zug.json"), "w"), separators=(",", ":")); print({k: (v["h"], v["o"], v["w2"], v["k"]) for k, v in J.items()})

