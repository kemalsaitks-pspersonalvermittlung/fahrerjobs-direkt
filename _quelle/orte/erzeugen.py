#!/usr/bin/env python3
"""Erzeugt ../src/orte.txt. Aufruf: python3 -I erzeugen.py <cities.pbf> <zipcodes.de.csv>   (Quellen: LIESMICH.md)"""
import sys, os, csv

def cities(path):
    b = open(path, "rb").read(); i = 0
    def var():
        nonlocal i
        r = s = 0
        while True:
            c = b[i]; i += 1; r |= (c & 127) << s; s += 7
            if c < 128: return r
    zz = lambda v: (v >> 1) ^ -(v & 1)
    lat = lon = 0
    while i < len(b):
        end = var(); end += i; d = {"pop": 0, "adm": "", "fc": ""}
        while i < end:
            k = var(); t, w = k >> 3, k & 7
            if w == 0:
                v = var()
                if t == 9: d["pop"] = v
                elif t == 10: lon += zz(v)
                elif t == 11: lat += zz(v)
            else:
                n = var(); key = {2: "name", 3: "cc", 7: "fc", 8: "adm"}.get(t)
                if key: d[key] = b[i:i+n].decode()
                i += n
        d["lat"] = lat / 1e5; d["lon"] = lon / 1e5
        yield d

REST = "PL RO AL XK BA RS MK ME HR SI AT CH CZ SK HU BG NL BE LU FR IT GB IE LT LV EE ES PT DK GR".split()
# GeoNames-Name -> "Anzeige=Zweitname=..." (Landessprache zuerst, dazu gebräuchliche Namen)
NAMEN = {"DE": {"Munich": "München=Munich=Monachium", "Köln": "Köln=Cologne=Kolonia", "Nürnberg": "Nürnberg=Nuremberg=Norymberga", "Hannover": "Hannover=Hanover"},
 "PL": {"Warsaw": "Warszawa=Warsaw=Warschau", "Kraków": "Kraków=Krakau", "Wrocław": "Wrocław=Breslau", "Gdańsk": "Gdańsk=Danzig", "Szczecin": "Szczecin=Stettin", "Poznań": "Poznań=Posen"},
 "RO": {"Bucharest": "București=Bucharest=Bukarest"}, "XK": {"Pristina": "Prishtina=Pristina"}, "AL": {"Tirana": "Tirana=Tiranë"}, "RS": {"Belgrade": "Beograd=Belgrade=Belgrad"},
 "AT": {"Vienna": "Wien=Vienna"}, "CZ": {"Prague": "Praha=Prague=Prag", "Pilsen": "Plzeň=Pilsen"}, "CH": {"Genève": "Genève=Genf=Geneva", "Sankt Gallen": "Sankt Gallen=St. Gallen"},
 "IT": {"Rome": "Roma=Rome=Rom", "Milan": "Milano=Milan=Mailand", "Naples": "Napoli=Naples=Neapel", "Turin": "Torino=Turin", "Genoa": "Genova=Genoa=Genua", "Florence": "Firenze=Florence=Florenz", "Venice": "Venezia=Venice=Venedig"},
 "DK": {"Copenhagen": "København=Copenhagen=Kopenhagen"}, "PT": {"Lisbon": "Lisboa=Lisbon=Lissabon"}, "GR": {"Athens": "Athen=Athens=Athina"},
 "BE": {"Brussels": "Bruxelles=Brussels=Brüssel=Brussel", "Antwerpen": "Antwerpen=Antwerp", "Liège": "Liège=Lüttich"}, "NL": {"The Hague": "Den Haag=The Hague"},
 "IE": {"Luimneach": "Limerick=Luimneach", "Gaillimh": "Galway=Gaillimh"}, "LU": {"Luxembourg": "Luxembourg=Luxemburg"}, "FR": {"Strasbourg": "Strasbourg=Straßburg"}}
# Fehlen in der Quelle, werden aber als Stellenort gebraucht (Koordinaten von Hand)
EXTRA = [("Lorch am Rhein", 50.04, 7.80, "05", 3800), ("Knüllwald", 51.04, 9.51, "05", 4400)]

def b36(n):
    s, a = "", abs(n)
    while True:
        a, r = divmod(a, 36); s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not a: return ("-" if n < 0 else "") + s

def main(pbf, plz):
    rows = []
    for c in cities(pbf):
        cc = c["cc"]
        if c["fc"] == "PPLX": continue  # Stadtteile
        if not (cc == "DE" and c["pop"] >= 1000 or cc in REST and c["pop"] >= 10000): continue
        rows.append((c["pop"], NAMEN.get(cc, {}).get(c["name"], c["name"]), c["lat"], c["lon"], c["adm"] if cc == "DE" else cc))
    rows += [(pop, n, a, o, adm) for n, a, o, adm, pop in EXTRA]
    rows.sort(key=lambda r: -r[0])
    out = [f"{n.replace(';', ',')};{round(a*100)};{round(o*100)};{x}" for _, n, a, o, x in rows]
    # PLZ: Mittel aller Orte mit dieser PLZ; dazu die Zeile des Ortsnamens, wenn der Ort in der Liste steht
    wo = {}
    for i, (_, n, a, o, x) in enumerate(rows):
        if x.isdigit():
            for m in n.split("="): wo.setdefault(m.lower(), []).append((i, a, o))
    zip_ = {}
    with open(plz, encoding="utf8") as f:
        for r in csv.DictReader(f): zip_.setdefault(r["zipcode"], []).append((r["place"], float(r["latitude"]), float(r["longitude"])))
    teile = []; vor = (0, 0, 0)
    for z in sorted(zip_):
        q = zip_[z]; a = sum(x[1] for x in q)/len(q); o = sum(x[2] for x in q)/len(q); best = None
        for name, la, lo in q:
            for i, ra, ro in wo.get(name.lower(), []):
                if abs(ra-la) < .25 and abs(ro-lo) < .35 and (best is None or i < best): best = i
        jetzt = (int(z), round(a*100), round(o*100))
        teile.append(",".join(b36(x - y) for x, y in zip(jetzt, vor)) + ("," + b36(best) if best is not None else "")); vor = jetzt
    ziel = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "orte.txt")
    with open(ziel, "w", encoding="utf8", newline="\n") as f: f.write("\n".join(out) + "\n#PLZ\n" + ";".join(teile) + "\n")
    print(len(out), "Orte,", len(teile), "PLZ,", os.path.getsize(ziel), "Bytes")

if __name__ == "__main__": main(*sys.argv[1:3])

