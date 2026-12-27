#!/usr/bin/env python3
"""Erzeugt die Bilder zum Teilen einer Stelle (1080x1080): OUT/social/<id>.jpg (mit gelbem Lkw im Nebel, Vorschaubild beim Teilen)
und OUT/social/<id>.png (gleiche Tafel auf hellem Grund, klein). Gleiche Schilder wie auf der Website."""
import os, re
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "fonts_ttf"); BILD = os.path.join(HERE, "src", "bild")
INK=(20,26,34); SIG=(255,194,26); WEISS=(255,255,255); GRAU=(79,91,105); LINIE=(207,218,229); HIMMEL=(233,242,250); S=1080
def font(g, s): return ImageFont.truetype(os.path.join(F, f"DINish-{g}.ttf"), s)
def wrap(d, text, f, w):
    out, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if d.textlength(t, font=f) <= w: cur = t
        else:
            if cur: out.append(cur)
            cur = word
    if cur: out.append(cur)
    return out
def passend(d, t, g, gr, w, kl=22):
    """Schriftgröße so weit verkleinern, bis der Text in die Breite passt; erst danach kürzen"""
    while d.textlength(t, font=font(g, gr)) > w and gr > kl: gr -= 2
    f = font(g, gr); u = t
    while d.textlength(u, font=f) > w and len(u) > 4: u = u[:-2].rstrip(" ,·–") + "…" if not u.endswith("…") else u[:-3].rstrip(" ,·–") + "…"
    return u, f, gr
def ecken(im, box, r, farbe):
    """Rechteck mit sauberen Rundungen (4-fach gerechnet)"""
    x0,y0,x1,y1 = box; w,h = x1-x0, y1-y0; m = Image.new("L", (w*4, h*4), 0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*4-1,h*4-1), r*4, fill=255); im.paste(farbe, (x0,y0), m.resize((w,h), Image.LANCZOS))
def tafel(im, box, r, grund):
    x0,y0,x1,y1 = box; ecken(im, box, r, grund); ecken(im, (x0+9,y0+9,x1-9,y1-9), r-7, INK); ecken(im, (x0+15,y0+15,x1-15,y1-15), r-12, grund)
def pfosten(im, x, y0, y1, b=20):
    for i in range(b):
        t = i/(b-1); v = 121+(227-121)*(t/.36) if t < .36 else 227-(227-114)*((t-.36)/.64); ImageDraw.Draw(im).line((x+i,y0,x+i,y1), fill=(int(v),int(v+7),int(v+13)))
def ort_teile(j):
    o = j["ort"].strip(); orte = j.get("google", {}).get("orte") or []
    if len(orte) > 1: return f"{len(orte)} Standorte", ", ".join(x["ort"] for x in orte)
    m = re.match(r"^(.*?)\s*\((.*)\)$", o) or re.match(r"^(.*?) (bei .*)$", o) or re.match(r"^(.*?), (.*)$", o)
    a, b = (m.group(1), m.group(2)) if m else (o, ""); reg = orte[0].get("region", "") if orte else ""
    return a, ", ".join(x for x in (b, reg if reg != a else "") if x)
def lohn_teile(t):
    m = re.match(r"^((?:ab |bis |ca\. )?[\d.,]+(?:\s?–\s?[\d.,]+)? €)\s*(.*)$", (t or "").strip())
    if not m: return (t or "Lohn im Gespräch").strip(), ""
    r = re.sub(r"/\s?(Std\.|Stunde)", " pro Stunde", m.group(2)); return m.group(1), re.sub(r"/\s?Monat", " im Monat", r).strip()
def grund(foto):
    """Hintergrund: gelber Lkw im Nebel aus dem Film der Startseite, Schriftzug im freien Streifen oben"""
    if not foto: return Image.new("RGB", (S, S), HIMMEL)
    b = Image.open(os.path.join(HERE, "src", "film", "nebel.webp")).convert("RGB"); b = b.resize((806, 454), Image.LANCZOS); x = S - b.width
    im = Image.new("RGB", (S, S)); im.paste(b.crop((0, 0, 1, b.height)).resize((x, b.height)), (0, 0)); im.paste(b, (x, 0))
    unten = b.height - 2; im.paste(im.crop((0, unten, S, b.height)).resize((S, S - b.height), Image.BILINEAR), (0, b.height))
    return im
def male(j, foto, site):
    im = grund(foto); d = ImageDraw.Draw(im); a, b = ort_teile(j)
    # mit Foto bleibt oben ein Streifen für den Lkw frei, die Schilder rücken zusammen
    o0, o1, z0, z1, u0, u1 = (262, 446, 456, 946, 956, 1054) if foto else (48, 292, 304, 902, 914, 1030)
    for x in (236, 824): pfosten(im, x, o0 + 42, S)
    tafel(im, (60, o0, 1020, o1), 34, SIG); m = (o0 + o1) / 2
    t, f, g = passend(d, a, 600, 96 if foto else 128, 850, 54); d.text((540, (m - 22 if foto else 148) if b else m), t, font=f, fill=INK, anchor="mm")
    if b: t, f, g = passend(d, b, 500, 36 if foto else 42, 850, 26); d.text((540, o1 - (42 if foto else 52)), t, font=f, fill=INK, anchor="mm")
    tafel(im, (60, z0, 1020, z1), 34, WEISS)
    titel = re.sub(r"\s*\(m/w/d\)", " (m/w/d)", j["titel"])
    for g in ((46, 42, 38) if foto else (54, 50, 46, 42, 38)):
        f = font(700, g); z = wrap(d, titel, f, 860)
        if len(z) <= 2: break
    y = z0 + (30 if foto else 40)
    for ln in z[:2]: d.text((108, y), ln, font=f, fill=INK); y += int(g*1.2)
    lz, lr = lohn_teile(j.get("lohn")); num = any(c.isdigit() for c in lz); y += 6 if foto else 16
    if num:
        t, f, g = passend(d, lz, 800, 74 if foto else 92, 860, 54); d.text((108, y), t, font=f, fill=INK); w = d.textlength(t, font=f)
        if lr:
            if w + 40 + d.textlength(lr, font=font(500, 34)) <= 860: d.text((108+w+22, y+g*.95), lr, font=font(500, 34), fill=GRAU, anchor="ls")
            else: t2, f2, g2 = passend(d, lr, 500, 30 if foto else 32, 860); y += int(g*1.12); d.text((108, y), t2, font=f2, fill=GRAU); y += g2 - int(g*.28)
        y += int(g*1.22)
    else: t, f, g = passend(d, lz if "lohn" in lz.lower() else "Lohn " + lz[0].lower() + lz[1:], 600, 46, 860); d.text((108, y), t, font=f, fill=GRAU); y += 74
    fakten = [("Heimkehr", j["heimkehr"]), ("Tour", j["tour"]), ("Führerschein", " + ".join(j["fuehrerschein"])), ("Fahrzeug", j["fahrzeug"])]
    n = 4; e = z1 - (18 if foto else 30); zh = min(66, (e - y) // n); y = max(y, e - zh*n)
    for k, v in fakten:
        d.line((108, y, 972, y), fill=LINIE, width=2); d.text((108, y+zh/2), k, font=font(500, 31), fill=GRAU, anchor="lm")
        t, f, g = passend(d, v, 600, 35, 560); d.text((408, y+zh/2), t, font=f, fill=INK, anchor="lm"); y += zh
    tafel(im, (60, u0, 1020, u1), 28, SIG); um = (u0 + u1) // 2; d.text((108, um), "Bewerben in 60 Sekunden", font=font(700, 38), fill=INK, anchor="lm")
    t, f, g = passend(d, site, 600, 32, 380); d.text((972, um), t, font=f, fill=INK, anchor="rm")
    return im
def make(j, out_dir, site="fahrerjobs-direkt.de"):
    os.makedirs(out_dir, exist_ok=True); p = os.path.join(out_dir, j["id"])
    male(j, True, site).save(p + ".jpg", quality=80, optimize=True, progressive=True)
    male(j, False, site).quantize(64, dither=Image.Dither.NONE).save(p + ".png", optimize=True); return p + ".jpg"
if __name__ == "__main__":
    import json, sys
    for j in json.load(open(os.path.join(HERE, "src", "jobs.json"), encoding="utf8"))[:3]: print(make(j, sys.argv[1]))

