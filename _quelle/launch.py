#!/usr/bin/env python3
"""Launch-Bilder für Social Media: OUT/marketing/*.png (Fahrer + Arbeitgeber)."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
from social import font, wrap, INK, PANEL, SIG, TXT, MUTE

def base(w, h):
    im = Image.new("RGB", (w, h), INK)
    glow = Image.new("RGB", (w, h), INK); g = ImageDraw.Draw(glow)
    g.ellipse((int(w*.5), -int(h*.25), int(w*1.25), int(h*.45)), fill=(70, 55, 10))
    glow = glow.filter(ImageFilter.GaussianBlur(int(w*.13)))
    return Image.blend(im, glow, .9)

def road(d, x, y0, n, step, s=1.0):
    for i in range(n):
        y = y0 + i*step; xx = x - i*4*s
        d.polygon([(xx, y), (xx+12*s, y), (xx+17*s, y+48*s), (xx-5*s, y+48*s)], fill=SIG)

def logo(d, x, y, s=1.0):
    a = int(54*s)
    d.rounded_rectangle((x, y, x+a, y+a), int(13*s), fill=SIG)
    d.line((x+18*s, y+44*s, x+25*s, y+12*s), fill=INK, width=max(3, int(5*s)))
    d.line((x+36*s, y+44*s, x+29*s, y+12*s), fill=INK, width=max(3, int(5*s)))
    fa = font("Anton-Regular.ttf", int(44*s)); tx = x + a + int(18*s)
    d.text((tx, y+4*s), "FAHRERJOBS", font=fa, fill=TXT)
    bx = tx + d.textlength("FAHRERJOBS", font=fa) + 14*s
    d.rounded_rectangle((bx, y+12*s, bx+112*s, y+46*s), int(7*s), fill=SIG)
    d.text((bx+13*s, y+16*s), "DIREKT", font=font("DMSans-ExtraBold.ttf", int(22*s)), fill=INK)

def chips(d, x, y, items, f, maxw, gap=14, pad=22, h=64):
    cx, cy = x, y
    for t in items:
        w = d.textlength(t, font=f) + 2*pad
        if cx + w > x + maxw: cx = x; cy += h + gap
        d.rounded_rectangle((cx, cy, cx+w, cy+h), h//2, fill=PANEL)
        d.text((cx+pad, cy+(h-f.size)//2-4), t, font=f, fill=TXT); cx += w + gap
    return cy + h

def fahrer(out, w=1080, h=1350):
    im = base(w, h); d = ImageDraw.Draw(im)
    road(d, w-40, int(h*.22), 7, 92)
    logo(d, 70, 66)
    d.text((70, 200), "NEU · DAS PORTAL NUR FÜR FAHRER", font=font("DMSans-ExtraBold.ttf", 30), fill=SIG)
    ft = font("Anton-Regular.ttf", 150); y = 250
    for ln, c in (("JOBS NUR", TXT), ("FÜR FAHRER.", SIG)):
        d.text((64, y), ln, font=ft, fill=c); y += 166
    y += 46
    for ln in wrap(d, "LKW, Bus und Zustellung. Jede Stelle zeigt sofort, was für Fahrer zählt.", font("DMSans-Medium.ttf", 38), 900):
        d.text((70, y), ln, font=font("DMSans-Medium.ttf", 38), fill=TXT); y += 52
    y += 34
    facts = [("FÜHRERSCHEIN", "B · C · CE · D · DE"), ("TOUR", "Nah · Fern · Linie"), ("HEIMKEHR", "Täglich oder Wochenende"), ("BEWERBEN", "60 Sek. · ohne Konto")]
    cw = 455
    for i, (k, v) in enumerate(facts):
        x = 70 + (i % 2)*(cw+20); yy = y + (i//2)*128
        d.rounded_rectangle((x, yy, x+cw, yy+112), 18, fill=PANEL)
        d.text((x+24, yy+18), k, font=font("DMSans-ExtraBold.ttf", 20), fill=MUTE)
        d.text((x+24, yy+52), v, font=font("DMSans-ExtraBold.ttf", 31), fill=TXT)
    y += 2*128 + 26
    d.text((70, y), "IN 6 SPRACHEN", font=font("DMSans-ExtraBold.ttf", 22), fill=MUTE); y += 36
    chips(d, 70, y, ["Deutsch", "English", "Polski", "Română", "Shqip", "Bosanski"], font("DMSans-Medium.ttf", 28), 940, h=56)
    d.rounded_rectangle((70, h-150, 640, h-70), 40, fill=SIG)
    d.text((104, h-132), "Jetzt Jobs ansehen →", font=font("DMSans-ExtraBold.ttf", 34), fill=INK)
    d.text((670, h-128), "fahrerjobs-direkt.de", font=font("DMSans-Medium.ttf", 30), fill=TXT)
    p = os.path.join(out, f"launch-fahrer-{w}x{h}.png"); im.save(p, optimize=True); return p

def fahrer_quadrat(out, s=1080):
    im = base(s, s); d = ImageDraw.Draw(im)
    road(d, s-40, 300, 6, 92)
    logo(d, 70, 66)
    d.text((70, 196), "NEU · DAS PORTAL NUR FÜR FAHRER", font=font("DMSans-ExtraBold.ttf", 28), fill=SIG)
    ft = font("Anton-Regular.ttf", 132); y = 244
    for ln, c in (("JOBS NUR", TXT), ("FÜR FAHRER.", SIG)):
        d.text((64, y), ln, font=ft, fill=c); y += 146
    y += 44
    for ln in wrap(d, "Führerschein, Tour und Heimkehr auf einen Blick. Bewerben in 60 Sekunden – ohne Konto.", font("DMSans-Medium.ttf", 36), 900):
        d.text((70, y), ln, font=font("DMSans-Medium.ttf", 36), fill=TXT); y += 50
    y += 34
    chips(d, 70, y, ["LKW C/CE", "Bus D/DE", "Zustellung B", "6 Sprachen"], font("DMSans-ExtraBold.ttf", 30), 900)
    d.rounded_rectangle((70, 930, 600, 1010), 40, fill=SIG)
    d.text((104, 948), "Jetzt Jobs ansehen →", font=font("DMSans-ExtraBold.ttf", 34), fill=INK)
    d.text((630, 952), "fahrerjobs-direkt.de", font=font("DMSans-Medium.ttf", 30), fill=TXT)
    p = os.path.join(out, "launch-fahrer-1080x1080.png"); im.save(p, optimize=True); return p

def arbeitgeber(out, w=1200, h=627):
    im = base(w, h); d = ImageDraw.Draw(im)
    road(d, w-40, 150, 5, 92, .9)
    logo(d, 56, 46, .8)
    d.text((58, 140), "FÜR SPEDITIONEN, BUS- UND LOGISTIKUNTERNEHMEN", font=font("DMSans-ExtraBold.ttf", 22), fill=SIG)
    ft = font("Anton-Regular.ttf", 86); y = 176
    for ln, c in (("FAHRER FINDEN,", TXT), ("WO FAHRER SUCHEN.", SIG)):
        d.text((54, y), ln, font=ft, fill=c); y += 98
    y += 32
    chips(d, 58, y, ["Nur Fahrer", "Fakten-Pflicht", "6 Sprachen", "EU + Westbalkan"], font("DMSans-ExtraBold.ttf", 24), 1000, h=52, pad=20)
    d.rounded_rectangle((58, h-104, 560, h-40), 32, fill=SIG)
    d.text((86, h-92), "Anzeige ab 79 € aufgeben →", font=font("DMSans-ExtraBold.ttf", 29), fill=INK)
    d.text((588, h-94), "fahrerjobs-direkt.de/arbeitgeber", font=font("DMSans-Medium.ttf", 26), fill=TXT)
    d.text((590, h-60), "Gründungspreis bis 31.03.2027 · nur für Unternehmen", font=font("DMSans-Medium.ttf", 18), fill=MUTE)
    p = os.path.join(out, "launch-arbeitgeber-1200x627.png"); im.save(p, optimize=True); return p

def fb_profil(out, s=720):
    im = Image.new("RGB", (s, s), INK); d = ImageDraw.Draw(im)
    ic = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "icons", "icon-512.png")).convert("RGBA").resize((440, 440), Image.LANCZOS)
    im.paste(ic, ((s-440)//2, (s-440)//2), ic)
    p = os.path.join(out, "facebook-profilbild-720.png"); im.save(p, optimize=True); return p

def fb_titel(out, w=1640, h=624):
    # sichere Zone: mittlere ~1200 px Breite (Handy schneidet links/rechts ab)
    im = base(w, h); d = ImageDraw.Draw(im)
    road(d, w-120, 120, 5, 92)
    x0 = 220
    d.text((x0, 128), "DAS JOBPORTAL NUR FÜR FAHRER", font=font("DMSans-ExtraBold.ttf", 30), fill=SIG)
    ft = font("Anton-Regular.ttf", 118); y = 174
    d.text((x0-4, y), "LKW · BUS · ZUSTELLUNG", font=ft, fill=TXT); y += 168
    d.text((x0, y), "Bewerben in 60 Sekunden – ohne Konto, in 6 Sprachen.", font=font("DMSans-Medium.ttf", 40), fill=TXT); y += 70
    d.text((x0, y), "fahrerjobs-direkt.de", font=font("DMSans-ExtraBold.ttf", 40), fill=SIG)
    p = os.path.join(out, "facebook-titelbild-1640x624.png"); im.save(p, optimize=True); return p

def gratis_quer(out, w=1200, h=627):
    im = base(w, h); d = ImageDraw.Draw(im)
    road(d, w-40, 150, 5, 92, .9)
    logo(d, 56, 46, .8)
    d.text((58, 140), "GRÜNDER-AKTION · NUR FÜR UNTERNEHMEN", font=font("DMSans-ExtraBold.ttf", 22), fill=SIG)
    ft = font("Anton-Regular.ttf", 86); y = 176
    for ln, c in (("10 PLÄTZE. 0 EURO.", TXT), ("IHRE ERSTE FAHRER-ANZEIGE.", SIG)):
        d.text((54, y), ln, font=ft, fill=c); y += 98
    y += 32
    chips(d, 58, y, ["30 Tage online", "Ohne Zahlung", "Ohne Abo", "In 3 Minuten"], font("DMSans-ExtraBold.ttf", 24), 1000, h=52, pad=20)
    d.rounded_rectangle((58, h-104, 520, h-40), 32, fill=SIG)
    d.text((86, h-92), "Jetzt gratis inserieren →", font=font("DMSans-ExtraBold.ttf", 29), fill=INK)
    d.text((548, h-94), "fahrerjobs-direkt.de/arbeitgeber", font=font("DMSans-Medium.ttf", 26), fill=TXT)
    d.text((550, h-60), "Eine Gratis-Anzeige pro Unternehmen · Buchung bis 31.03.2027", font=font("DMSans-Medium.ttf", 18), fill=MUTE)
    p = os.path.join(out, "gruender-aktion-1200x627.png"); im.save(p, optimize=True); return p

def gratis_hoch(out, w=1080, h=1350):
    im = base(w, h); d = ImageDraw.Draw(im)
    road(d, w-40, int(h*.22), 7, 92)
    logo(d, 70, 66)
    d.text((70, 200), "GRÜNDER-AKTION · NUR FÜR UNTERNEHMEN", font=font("DMSans-ExtraBold.ttf", 30), fill=SIG)
    ft = font("Anton-Regular.ttf", 150); y = 250
    for ln, c in (("10 PLÄTZE.", TXT), ("0 EURO.", SIG)):
        d.text((64, y), ln, font=ft, fill=c); y += 166
    y += 46
    for ln in wrap(d, "Die ersten 10 Unternehmen inserieren ihre erste Fahrer-Stelle gratis.", font("DMSans-Medium.ttf", 40), 900):
        d.text((70, y), ln, font=font("DMSans-Medium.ttf", 40), fill=TXT); y += 54
    y += 34
    facts = [("LAUFZEIT", "30 Tage online"), ("KOSTEN", "0 € · ohne Abo"), ("AUFWAND", "3 Minuten"), ("ZIELGRUPPE", "Nur Fahrer, 6 Sprachen")]
    cw = 455
    for i, (k, v) in enumerate(facts):
        x = 70 + (i % 2)*(cw+20); yy = y + (i//2)*128
        d.rounded_rectangle((x, yy, x+cw, yy+112), 18, fill=PANEL)
        d.text((x+24, yy+18), k, font=font("DMSans-ExtraBold.ttf", 20), fill=MUTE)
        d.text((x+24, yy+52), v, font=font("DMSans-ExtraBold.ttf", 31), fill=TXT)
    d.text((70, h-200), "Eine Gratis-Anzeige pro Unternehmen · Buchung bis 31.03.2027", font=font("DMSans-Medium.ttf", 24), fill=MUTE)
    d.rounded_rectangle((70, h-150, 640, h-70), 40, fill=SIG)
    d.text((104, h-132), "Jetzt gratis inserieren →", font=font("DMSans-ExtraBold.ttf", 34), fill=INK)
    d.text((670, h-128), "fahrerjobs-direkt.de", font=font("DMSans-Medium.ttf", 30), fill=TXT)
    p = os.path.join(out, "gruender-aktion-1080x1350.png"); im.save(p, optimize=True); return p

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "marketing")
    os.makedirs(out, exist_ok=True)
    for f in (fahrer, fahrer_quadrat, arbeitgeber, fb_profil, fb_titel, gratis_quer, gratis_hoch): print(f(out))
