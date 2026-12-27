"""Sprachen der Fahrerseiten (en, pl, ro, sq, bs): feste Texte, übersetzte Stellen und Formular-Auswahl.
Stellen kommen aus src/stellen_i18n.json. Fehlt dort etwas oder hat sich der deutsche Text geändert, zeigt die Seite den deutschen Text (nie falsch übersetzt)."""
import os, re, json, hashlib
_H = os.path.dirname(os.path.abspath(__file__))
_D = json.load(open(os.path.join(_H, "src", "stellen_i18n.json"), encoding="utf8"))
WERTE, STELLEN = _D["werte"], _D["stellen"]
L = ["en", "pl", "ro", "sq", "bs"]

def stand(j): return hashlib.md5((j["titel"] + "\n" + "\n".join(j["punkte"])).encode()).hexdigest()[:10]
def wert(t, l):
    """(Text, übersetzt?) eines festen Werts wie Heimkehr oder Fahrzeug"""
    if l == "de": return t, True
    v = WERTE.get(t.strip(), {}).get(l)
    return (v, True) if v else (t, False)
_gemeldet = set()
def stelle(j, l):
    """Titel und Punkte einer Stelle in Sprache l oder None, wenn die Übersetzung fehlt oder veraltet ist"""
    if l == "de": return {"t": j["titel"], "p": j["punkte"]}
    e = STELLEN.get(j["id"])
    if e and e.get("stand") == stand(j) and l in e: return e[l]
    if j["id"] not in _gemeldet:
        _gemeldet.add(j["id"]); print(f'i18n.py: Übersetzung fehlt oder ist veraltet: {j["id"]} (stand jetzt {stand(j)}), Sprachseiten zeigen Deutsch')
    return None
def standorte(n, l):
    if l == "de": return f"{n} Standorte"
    e, z = n % 10, n % 100
    if l == "en": return f"{n} locations"
    if l == "pl": return f"{n} lokalizacje" if e in (2,3,4) and z not in (12,13,14) else f"{n} lokalizacji"
    if l == "ro": return f"{n} locații" if 0 < z < 20 else f"{n} de locații"
    if l == "sq": return f"{n} vende"
    return f"{n} lokacije" if e in (2,3,4) and z not in (12,13,14) else f"{n} lokacija"

# Menü und Seitenfuß
NAV = {
 "de": {"menu":"Hauptmenü","auf":"Menü öffnen","sprache":"Sprache wählen","app":"App laden"},
 "en": {"jobs":"Jobs","bew":"Apply","alarm":"Job alerts","visum":"Visa guide","ag":"For employers","cta":"Apply now","menu":"Main menu","auf":"Open menu","sprache":"Choose language","app":"Get the app","start":"Home"},
 "pl": {"jobs":"Oferty","bew":"Zgłoszenie","alarm":"Powiadomienia","visum":"","ag":"Dla pracodawców","cta":"Wyślij zgłoszenie","menu":"Menu główne","auf":"Otwórz menu","sprache":"Wybierz język","app":"Pobierz aplikację","start":"Start"},
 "ro": {"jobs":"Oferte","bew":"Candidatură","alarm":"Alerte","visum":"","ag":"Pentru angajatori","cta":"Trimite candidatura","menu":"Meniu principal","auf":"Deschide meniul","sprache":"Alege limba","app":"Ia aplicația","start":"Start"},
 "sq": {"jobs":"Ofertat","bew":"Apliko","alarm":"Njoftime","visum":"Viza","ag":"Për punëdhënës","cta":"Apliko tani","menu":"Menuja kryesore","auf":"Hap menunë","sprache":"Zgjidh gjuhën","app":"Merr aplikacionin","start":"Fillimi"},
 "bs": {"jobs":"Poslovi","bew":"Prijava","alarm":"Obavještenja","visum":"Viza","ag":"Za poslodavce","cta":"Prijavi se","menu":"Glavni meni","auf":"Otvori meni","sprache":"Izaberi jezik","app":"Preuzmi aplikaciju","start":"Početna"},
}
FUSS = {
 "en": {"was":"The job portal just for drivers: truck, bus, delivery, taxi, patient transport, forklift, excavator and crane. A service of PS Personalvermittlung, Sulzfeld (Germany).","frei":"Always free for drivers.","kontakt":"Contact","imp":"Legal notice (German)","ds":"Privacy (German)","cookie":"Cookie settings","wa":"Hello, I have a question about Fahrerjobs direkt.","ios":["Add the app to your home screen","Tap <b>Share</b> at the bottom, then <b>“Add to Home Screen”</b>.","Got it"]},
 "pl": {"was":"Portal z pracą tylko dla kierowców: ciężarówka, autobus, dostawy, taxi, transport sanitarny, wózek widłowy, koparka i dźwig. Serwis PS Personalvermittlung, Sulzfeld (Niemcy).","frei":"Dla kierowców zawsze bezpłatnie.","kontakt":"Kontakt","imp":"Dane firmy (po niemiecku)","ds":"Ochrona danych (po niemiecku)","cookie":"Ustawienia cookies","wa":"Dzień dobry, mam pytanie dotyczące Fahrerjobs direkt.","ios":["Dodaj aplikację do ekranu głównego","Stuknij na dole <b>Udostępnij</b>, a potem <b>„Do ekranu początkowego”</b>.","Rozumiem"]},
 "ro": {"was":"Portalul de joburi doar pentru șoferi: camion, autobuz, livrări, taxi, transport sanitar, stivuitor, excavator și macara. Un serviciu PS Personalvermittlung, Sulzfeld (Germania).","frei":"Mereu gratuit pentru șoferi.","kontakt":"Contact","imp":"Date firmă (în germană)","ds":"Protecția datelor (în germană)","cookie":"Setări cookie","wa":"Bună ziua, am o întrebare despre Fahrerjobs direkt.","ios":["Pune aplicația pe ecranul principal","Apasă jos <b>Partajează</b>, apoi <b>„Pe ecranul principal”</b>.","Am înțeles"]},
 "sq": {"was":"Portali i punës vetëm për shoferë: kamion, autobus, shpërndarje, taksi, transport pacientësh, pirun, ekskavator dhe vinç. Shërbim i PS Personalvermittlung, Sulzfeld (Gjermani).","frei":"Gjithmonë falas për shoferët.","kontakt":"Kontakti","imp":"Të dhënat e firmës (gjermanisht)","ds":"Privatësia (gjermanisht)","cookie":"Cilësimet e cookies","wa":"Përshëndetje, kam një pyetje për Fahrerjobs direkt.","ios":["Vendose aplikacionin në ekranin kryesor","Shtyp poshtë <b>Ndaje</b> dhe pastaj <b>“Shto në ekranin bazë”</b>.","E kuptova"]},
 "bs": {"was":"Portal za posao samo za vozače: kamion, autobus, dostava, taksi, sanitetski prevoz, viljuškar, bager i kran. Usluga firme PS Personalvermittlung, Sulzfeld (Njemačka).","frei":"Za vozače uvijek besplatno.","kontakt":"Kontakt","imp":"Podaci o firmi (njemački)","ds":"Zaštita podataka (njemački)","cookie":"Postavke kolačića","wa":"Pozdrav, imam pitanje o Fahrerjobs direkt.","ios":["Dodaj aplikaciju na početni ekran","Dodirni dole <b>Podijeli</b>, zatim <b>„Dodaj na početni ekran”</b>.","Razumijem"]},
}
# Stellenseite
JP = {
 "de": {"start":"Start","jobs":"Jobs","lohn":"Lohn","anst":"Anstellung","ag":"Arbeitgeber","hl":"Das bringst du mit, das erwartet dich","bw":"Bewerben in 60 Sekunden","bt":"Kein Konto, kein Lebenslauf nötig. Wir melden uns per WhatsApp.","jb":"Jetzt bewerben","wa":"Per WhatsApp fragen","bis":"Online bis","meld":"Anzeige melden","auch":"Das könnte auch passen","alle":"Alle Stellen","weg":["Diese Stelle ist nicht mehr online","Die Laufzeit dieser Anzeige ist abgelaufen. Aktuelle Fahrerjobs findest du hier:","Aktuelle Jobs ansehen"]},
 "en": {"start":"Fahrerjobs direkt","jobs":"Jobs","lohn":"Pay","anst":"Contract","ag":"Employer","hl":"What you bring and what to expect","bw":"Apply in 60 seconds","bt":"No account, no CV needed. We will contact you on WhatsApp.","jb":"Apply now","wa":"Ask on WhatsApp","wt":"Hello, I am interested in this job: ","bis":"Online until","meld":"Report this ad","auch":"These could also suit you","alle":"All jobs","weg":["This job is no longer online","This ad has expired. You can find current driver jobs here:","See current jobs"],"ub":"Translated from German. What counts is your employment contract.","orig":"German original"},
 "pl": {"start":"Fahrerjobs direkt","jobs":"Oferty","lohn":"Płaca","anst":"Umowa","ag":"Pracodawca","hl":"Wymagania i warunki","bw":"Zgłoszenie w 60 sekund","bt":"Bez konta i bez CV. Odezwiemy się przez WhatsApp.","jb":"Wyślij zgłoszenie","wa":"Zapytaj na WhatsApp","wt":"Dzień dobry, interesuje mnie ta oferta: ","bis":"Oferta aktualna do","meld":"Zgłoś ogłoszenie","auch":"To też może Ci pasować","alle":"Wszystkie oferty","weg":["Ta oferta jest już nieaktualna","Ogłoszenie wygasło. Aktualne oferty dla kierowców znajdziesz tutaj:","Zobacz aktualne oferty"],"ub":"Tłumaczenie z niemieckiego. Decyduje Twoja umowa o pracę.","orig":"Oryginał po niemiecku"},
 "ro": {"start":"Fahrerjobs direkt","jobs":"Oferte","lohn":"Salariu","anst":"Contract","ag":"Angajator","hl":"Cerințe și condiții","bw":"Candidatură în 60 de secunde","bt":"Fără cont, fără CV. Te contactăm pe WhatsApp.","jb":"Trimite candidatura","wa":"Întreabă pe WhatsApp","wt":"Bună ziua, mă interesează acest job: ","bis":"Online până la","meld":"Raportează anunțul","auch":"Ți s-ar putea potrivi și","alle":"Toate ofertele","weg":["Acest job nu mai este online","Anunțul a expirat. Joburile actuale pentru șoferi sunt aici:","Vezi joburile actuale"],"ub":"Tradus din germană. Contează contractul tău de muncă.","orig":"Originalul în germană"},
 "sq": {"start":"Fahrerjobs direkt","jobs":"Ofertat","lohn":"Paga","anst":"Kontrata","ag":"Punëdhënësi","hl":"Kushtet dhe çfarë të pret","bw":"Apliko në 60 sekonda","bt":"Pa llogari, pa CV. Të kontaktojmë në WhatsApp.","jb":"Apliko tani","wa":"Pyet në WhatsApp","wt":"Përshëndetje, më intereson kjo punë: ","bis":"Online deri më","meld":"Raporto njoftimin","auch":"Mund të të përshtaten edhe","alle":"Të gjitha ofertat","weg":["Kjo punë nuk është më online","Njoftimi ka skaduar. Punët aktuale për shoferë i gjen këtu:","Shiko punët aktuale"],"ub":"Përkthyer nga gjermanishtja. Vlen kontrata jote e punës.","orig":"Origjinali në gjermanisht"},
 "bs": {"start":"Fahrerjobs direkt","jobs":"Poslovi","lohn":"Plata","anst":"Ugovor","ag":"Poslodavac","hl":"Šta donosiš i šta te očekuje","bw":"Prijava za 60 sekundi","bt":"Bez naloga, bez biografije. Javljamo se preko WhatsAppa.","jb":"Prijavi se","wa":"Pitaj na WhatsApp","wt":"Pozdrav, zanima me ovaj posao: ","bis":"Online do","meld":"Prijavi oglas","auch":"Moglo bi ti odgovarati i","alle":"Svi oglasi","weg":["Ovaj oglas više nije aktivan","Oglas je istekao. Aktuelne poslove za vozače nađi ovdje:","Pogledaj aktuelne poslove"],"ub":"Prevedeno s njemačkog. Vrijedi tvoj ugovor o radu.","orig":"Original na njemačkom"},
}
# Filter und Hinweise der Stellenliste (app.js liest sie aus window.LBL)
LISTE = {
 "de": {"passt":"Passt zu deinen Scheinen","fehlt":"Klasse passt. Zusätzlich nötig: ","und":" und "},
 "en": {"zuh":"At home","jeden":"Every evening","woe":"At weekends","egal":"Any","lic1":"Your licence","passt":"Matches your licences","fehlt":"Class fits. Also needed: ","und":" and ","leer":["No matching job right now","Apply anyway. We will contact you as soon as something suitable comes in.","Apply","Job alerts"]},
 "pl": {"zuh":"W domu","jeden":"Codziennie","woe":"W weekendy","egal":"Obojętnie","lic1":"Twoje prawo jazdy","passt":"Pasuje do Twoich uprawnień","fehlt":"Kategoria pasuje. Potrzebne jeszcze: ","und":" i ","leer":["Teraz nie ma pasującej oferty","Zgłoś się mimo to. Odezwiemy się, gdy pojawi się coś odpowiedniego.","Wyślij zgłoszenie","Powiadomienia"]},
 "ro": {"zuh":"Acasă","jeden":"În fiecare seară","woe":"În weekend","egal":"Oricum","lic1":"Permisul tău","passt":"Se potrivește cu permisele tale","fehlt":"Categoria se potrivește. Mai e nevoie de: ","und":" și ","leer":["Acum nu e niciun job potrivit","Candidează oricum. Te contactăm imediat ce apare ceva potrivit.","Trimite candidatura","Alerte"]},
 "sq": {"zuh":"Në shtëpi","jeden":"Çdo mbrëmje","woe":"Në fundjavë","egal":"S'ka rëndësi","lic1":"Patenta jote","passt":"Përshtatet me patentat e tua","fehlt":"Kategoria përshtatet. Duhet edhe: ","und":" dhe ","leer":["Tani nuk ka punë të përshtatshme","Apliko gjithsesi. Të kontaktojmë sapo të dalë diçka e përshtatshme.","Apliko","Njoftime"]},
 "bs": {"zuh":"Kod kuće","jeden":"Svaku večer","woe":"Vikendom","egal":"Svejedno","lic1":"Tvoja vozačka","passt":"Odgovara tvojim dozvolama","fehlt":"Kategorija odgovara. Potrebno još: ","und":" i ","leer":["Trenutno nema odgovarajućeg posla","Prijavi se svejedno. Javljamo se čim stigne nešto odgovarajuće.","Prijavi se","Obavještenja"]},
}
# Eigenanzeige PS auf den Sprachseiten: richtet sich dort an Fahrer
PS = {
 "en": ["Ad","Who is behind this?","PS Personalvermittlung places drivers directly with employers in Germany. No temp work, free for you.","About us (German)"],
 "pl": ["Reklama","Kto za tym stoi?","PS Personalvermittlung pośredniczy bezpośrednio między kierowcą a pracodawcą w Niemczech. Bez pracy tymczasowej, dla Ciebie bezpłatnie.","O nas (po niemiecku)"],
 "ro": ["Publicitate","Cine este în spate?","PS Personalvermittlung intermediază șoferi direct la angajatori din Germania. Fără muncă temporară, gratuit pentru tine.","Despre noi (în germană)"],
 "sq": ["Reklamë","Kush qëndron pas kësaj?","PS Personalvermittlung ndërmjetëson shoferë direkt te punëdhënës në Gjermani. Pa punë të përkohshme, falas për ty.","Rreth nesh (gjermanisht)"],
 "bs": ["Oglas","Ko stoji iza ovoga?","PS Personalvermittlung posreduje vozače direktno poslodavcima u Njemačkoj. Bez privremenog rada, za tebe besplatno.","O nama (njemački)"],
}
# Auswahltexte im Bewerbungsformular. Gesendet wird immer der deutsche Wert (value), damit die Bewerbungen lesbar bleiben. Länder übersetzt der Browser.
OPT = {
 "en": {"unter 1 Jahr":"under 1 year","1–3 Jahre":"1–3 years","3–10 Jahre":"3–10 years","über 10 Jahre":"over 10 years","keine":"none","B2 oder besser":"B2 or better","Nahverkehr – jeden Abend zu Hause":"Local routes – home every evening","Fernverkehr":"Long haul","Linienbus / Reisebus":"City bus / coach","Zustellung / Kurier":"Delivery / courier","Staplerfahrer":"Forklift driver","Taxifahrer":"Taxi driver","Krankentransport":"Patient transport","Baggerfahrer":"Excavator operator","Kranfahrer":"Crane operator","Egal – Hauptsache guter Job":"Any, as long as the job is good","Anderes Land":"Other country","EU":"EU","Westbalkan":"Western Balkans","Weitere":"Other"},
 "pl": {"unter 1 Jahr":"poniżej 1 roku","1–3 Jahre":"1–3 lata","3–10 Jahre":"3–10 lat","über 10 Jahre":"ponad 10 lat","keine":"brak","B2 oder besser":"B2 lub lepiej","Nahverkehr – jeden Abend zu Hause":"Ruch lokalny – codziennie w domu","Fernverkehr":"Trasy dalekobieżne","Linienbus / Reisebus":"Autobus liniowy / turystyczny","Zustellung / Kurier":"Dostawy / kurier","Staplerfahrer":"Operator wózka widłowego","Taxifahrer":"Taksówkarz","Krankentransport":"Transport sanitarny","Baggerfahrer":"Operator koparki","Kranfahrer":"Operator dźwigu","Egal – Hauptsache guter Job":"Obojętnie, byle dobra praca","Anderes Land":"Inny kraj","EU":"UE","Westbalkan":"Bałkany Zachodnie","Weitere":"Inne"},
 "ro": {"unter 1 Jahr":"sub 1 an","1–3 Jahre":"1–3 ani","3–10 Jahre":"3–10 ani","über 10 Jahre":"peste 10 ani","keine":"deloc","B2 oder besser":"B2 sau mai bine","Nahverkehr – jeden Abend zu Hause":"Trafic local – acasă în fiecare seară","Fernverkehr":"Curse lungi","Linienbus / Reisebus":"Autobuz de linie / autocar","Zustellung / Kurier":"Livrări / curier","Staplerfahrer":"Stivuitorist","Taxifahrer":"Taximetrist","Krankentransport":"Transport sanitar","Baggerfahrer":"Excavatorist","Kranfahrer":"Macaragiu","Egal – Hauptsache guter Job":"Oricare, să fie un job bun","Anderes Land":"Altă țară","EU":"UE","Westbalkan":"Balcanii de Vest","Weitere":"Altele"},
 "sq": {"unter 1 Jahr":"nën 1 vit","1–3 Jahre":"1–3 vjet","3–10 Jahre":"3–10 vjet","über 10 Jahre":"mbi 10 vjet","keine":"aspak","B2 oder besser":"B2 ose më mirë","Nahverkehr – jeden Abend zu Hause":"Linja lokale – çdo mbrëmje në shtëpi","Fernverkehr":"Linja të gjata","Linienbus / Reisebus":"Autobus linje / turistik","Zustellung / Kurier":"Shpërndarje / korrier","Staplerfahrer":"Operator piruni","Taxifahrer":"Shofer taksie","Krankentransport":"Transport pacientësh","Baggerfahrer":"Operator ekskavatori","Kranfahrer":"Operator vinçi","Egal – Hauptsache guter Job":"S'ka rëndësi, vetëm punë e mirë","Anderes Land":"Vend tjetër","EU":"BE","Westbalkan":"Ballkani Perëndimor","Weitere":"Të tjera"},
 "bs": {"unter 1 Jahr":"manje od 1 godine","1–3 Jahre":"1–3 godine","3–10 Jahre":"3–10 godina","über 10 Jahre":"preko 10 godina","keine":"nikakvo","B2 oder besser":"B2 ili bolje","Nahverkehr – jeden Abend zu Hause":"Lokalni prevoz – svaku večer kod kuće","Fernverkehr":"Duge relacije","Linienbus / Reisebus":"Linijski / turistički autobus","Zustellung / Kurier":"Dostava / kurir","Staplerfahrer":"Viljuškarista","Taxifahrer":"Taksista","Krankentransport":"Sanitetski prevoz","Baggerfahrer":"Bagerista","Kranfahrer":"Kranista","Egal – Hauptsache guter Job":"Svejedno, samo da je dobar posao","Anderes Land":"Druga zemlja","EU":"EU","Westbalkan":"Zapadni Balkan","Weitere":"Ostalo"},
}
for _l in L:
    for _k in ("Fahrerkarte", "P-Schein", "Staplerschein", "Kranschein", "Baumaschinen", "Code 95"): OPT[_l][_k] = WERTE[_k][_l]
# Einwilligung zur Weitergabe an einen Kunden-Arbeitgeber ({ag} = Name)
FW = {
 "en":"I am applying to {ag} and agree that PS Personalvermittlung passes my application with contact details and documents to this employer.",
 "pl":"Zgłaszam się do {ag} i zgadzam się, aby PS Personalvermittlung przekazała moje zgłoszenie z danymi kontaktowymi i dokumentami temu pracodawcy.",
 "ro":"Candidez la {ag} și sunt de acord ca PS Personalvermittlung să transmită candidatura mea cu datele de contact și documentele acestui angajator.",
 "sq":"Aplikoj te {ag} dhe pajtohem që PS Personalvermittlung t'ia dërgojë aplikimin tim me të dhënat e kontaktit dhe dokumentet këtij punëdhënësi.",
 "bs":"Prijavljujem se kod {ag} i slažem se da PS Personalvermittlung proslijedi moju prijavu s kontakt podacima i dokumentima ovom poslodavcu."}
LAND = {"Belgien":"BE","Bulgarien":"BG","Dänemark":"DK","Deutschland":"DE","Estland":"EE","Finnland":"FI","Frankreich":"FR","Griechenland":"GR","Irland":"IE","Italien":"IT","Kroatien":"HR","Lettland":"LV","Litauen":"LT","Luxemburg":"LU","Malta":"MT","Niederlande":"NL","Österreich":"AT","Polen":"PL","Portugal":"PT","Rumänien":"RO","Schweden":"SE","Slowakei":"SK","Slowenien":"SI","Spanien":"ES","Tschechien":"CZ","Ungarn":"HU","Zypern":"CY","Albanien":"AL","Bosnien und Herzegowina":"BA","Kosovo":"XK","Montenegro":"ME","Nordmazedonien":"MK","Serbien":"RS","Vereinigtes Königreich":"GB"}
# Kleiner Hinweis auf der deutschen Seite, wenn das Handy eine andere Sprache spricht (app.js)
HINWEIS = {"en":["This page is also in English.","English"],"pl":["Strona jest też po polsku.","Po polsku"],"ro":["Pagina este și în română.","Română"],"sq":["Faqja është edhe në shqip.","Shqip"],"bs":["Stranica je i na našem jeziku.","Otvori"]}
# Ländernamen für Sprachen, die viele Browser nicht eingebaut haben (die anderen liefert Intl.DisplayNames)
OPT["sq"].update(dict(zip(LAND, ["Belgjikë","Bullgari","Danimarkë","Gjermani","Estoni","Finlandë","Francë","Greqi","Irlandë","Itali","Kroaci","Letoni","Lituani","Luksemburg","Maltë","Holandë","Austri","Poloni","Portugali","Rumani","Suedi","Sllovaki","Slloveni","Spanjë","Çeki","Hungari","Qipro","Shqipëri","Bosnjë dhe Hercegovinë","Kosovë","Mal i Zi","Maqedoni e Veriut","Serbi","Mbretëria e Bashkuar"])))
OPT["bs"].update(dict(zip(LAND, ["Belgija","Bugarska","Danska","Njemačka","Estonija","Finska","Francuska","Grčka","Irska","Italija","Hrvatska","Letonija","Litvanija","Luksemburg","Malta","Holandija","Austrija","Poljska","Portugal","Rumunija","Švedska","Slovačka","Slovenija","Španija","Češka","Mađarska","Kipar","Albanija","Bosna i Hercegovina","Kosovo","Crna Gora","Sjeverna Makedonija","Srbija","Ujedinjeno Kraljevstvo"])))
