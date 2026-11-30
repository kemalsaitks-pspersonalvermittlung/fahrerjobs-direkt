#!/usr/bin/env python3
"""Erzeugt Social-Media-Bilder (1080x1080) für Stellen: OUT/social/<id>.png"""
import os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(HERE, "fonts_ttf")
INK=(9,11,14); PANEL=(22,27,35); SIG=(255,194,26); TXT=(238,241,245); MUTE=(152,162,179)
def font(n, s): return ImageFont.truetype(os.path.join(F, n), s)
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
def make(j, out_dir, site="fahrerjobs-direkt.de"):
    S = 1080; im = Image.new("RGB", (S, S), INK); d = ImageDraw.Draw(im)
    # Lichtschein + Straße
    glow = Image.new("RGB", (S, S), INK); g = ImageDraw.Draw(glow)
    g.ellipse((560, -260, 1340, 520), fill=(70, 55, 10)); glow = glow.filter(ImageFilter.GaussianBlur(140))
    im = Image.blend(im, glow, .9); d = ImageDraw.Draw(im)
    for i in range(6):
        y0 = 300 + i * 92; x0 = 1040 - i * 4; d.polygon([(x0, y0), (x0 + 12, y0), (x0 + 17, y0 + 48), (x0 - 5, y0 + 48)], fill=SIG)
    # Kopf
    d.rounded_rectangle((70, 66, 124, 120), 13, fill=SIG)
    d.line((88, 110, 95, 78), fill=INK, width=5); d.line((106, 110, 99, 78), fill=INK, width=5)
    d.text((142, 70), "FAHRERJOBS", font=font("Anton-Regular.ttf", 44), fill=TXT)
    bx = 142 + d.textlength("FAHRERJOBS", font=font("Anton-Regular.ttf", 44)) + 14
    d.rounded_rectangle((bx, 78, bx + 112, 112), 7, fill=SIG); d.text((bx + 13, 82), "DIREKT", font=font("DMSans-ExtraBold.ttf", 22), fill=INK)
    # Eyebrow
    cat = {"lkw": "LKW", "bus": "BUS", "zustellung": "ZUSTELLUNG"}.get(j.get("kategorie"), "FAHRER")
    d.text((70, 196), "WIR SUCHEN · " + cat, font=font("DMSans-ExtraBold.ttf", 28), fill=SIG)
    # Titel
    title = re.sub(r"\s*\(m/w/d\)", "", j["titel"]); extra = ""
    if " – " in title: title, extra = title.split(" – ", 1)
    title = title.upper()
    # Titel muss so klein sein, dass die Fakten-Kacheln (240 px) oberhalb des Buttons (y=930) Platz haben
    for size in (110, 100, 90, 80, 72, 64, 58):
        ft = font("Anton-Regular.ttf", size); lines = wrap(d, title, ft, 900)
        if len(lines) * int(size * 1.12) <= 290 and (len(lines) == 1 or len(lines[-1]) >= 4): break
    y = 248; lh = int(size * 1.12)
    for ln in lines: d.text((66, y), ln, font=ft, fill=TXT); y += lh
    y += 30
    sub = "(m/w/d) · " + (extra + " · " if extra else "") + j["ort"]; fs = font("DMSans-Medium.ttf", 32)
    ss = 32
    while d.textlength(sub, font=fs) > 900 and ss > 24: ss -= 2; fs = font("DMSans-Medium.ttf", ss)
    if d.textlength(sub, font=fs) > 900:
        while d.textlength(sub + "…", font=fs) > 900 and len(sub) > 8: sub = sub[:-1]
        sub = sub.rstrip(" ·,") + "…"
    d.text((70, y), sub, font=fs, fill=MUTE); y += 60
    # Fakten
    facts = [("FÜHRERSCHEIN", " + ".join(j["fuehrerschein"])), ("TOUR", j["tour"]), ("HEIMKEHR", j["heimkehr"]), ("LOHN", j.get("lohn") or "–")]
    fy = min(max(y + 40, 540), 670); cw = 430
    for i, (k, v) in enumerate(facts):
        x = 70 + (i % 2) * (cw + 20); yy = fy + (i // 2) * 128
        d.rounded_rectangle((x, yy, x + cw, yy + 112), 18, fill=PANEL)
        d.text((x + 24, yy + 18), k, font=font("DMSans-ExtraBold.ttf", 20), fill=MUTE)
        fsz = 32; fv = font("DMSans-ExtraBold.ttf", fsz); vv = v
        while d.textlength(vv, font=fv) > cw - 48 and fsz > 24: fsz -= 2; fv = font("DMSans-ExtraBold.ttf", fsz)
        while d.textlength(vv, font=fv) > cw - 48 and len(vv) > 4: vv = vv[:-2]
        if vv != v: vv = vv.rstrip() + "…"
        d.text((x + 24, yy + 52 + (32 - fsz) // 2), vv, font=fv, fill=TXT)
    # CTA
    d.rounded_rectangle((70, 930, 600, 1010), 40, fill=SIG)
    d.text((104, 948), "In 60 Sek. bewerben →", font=font("DMSans-ExtraBold.ttf", 34), fill=INK)
    d.text((630, 952), site, font=font("DMSans-Medium.ttf", 30), fill=TXT)
    os.makedirs(out_dir, exist_ok=True); p = os.path.join(out_dir, j["id"] + ".png"); im.save(p, optimize=True); return p
