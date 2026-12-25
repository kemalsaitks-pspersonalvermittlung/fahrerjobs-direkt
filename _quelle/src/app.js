(function(){
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))};
var Q=new URLSearchParams(location.search);
/* Navigation */
var nav=$("#nav");function sc(){nav&&nav.classList.toggle("s",scrollY>30)}addEventListener("scroll",sc,{passive:true});sc();
var bg=$("#burger"),menu=$("#menu");bg&&bg.addEventListener("click",function(){var o=menu.classList.toggle("open");bg.setAttribute("aria-expanded",o)});
$$("#menu a").forEach(function(a){a.addEventListener("click",function(){menu.classList.remove("open");bg&&bg.setAttribute("aria-expanded","false")})});
/* Einblenden beim Scrollen */
if("IntersectionObserver"in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px"});$$(".rv").forEach(function(el){io.observe(el)})}else $$(".rv").forEach(function(el){el.classList.add("in")});

/* Jobs: Die Karten stehen fertig im HTML (build.py). Hier nur filtern, abgleichen, merken, teilen. */
var LS={get:function(k,d){try{return JSON.parse(localStorage.getItem(k))||d}catch(e){return d}},set:function(k,v){try{v===null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v));return true}catch(e){return false}}};
var esc=function(s){return String(s||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
var list=$("#joblist");
$$(".jc[data-bis]").forEach(function(c){if(c.dataset.bis&&new Date(c.dataset.bis+"T23:59:59")<new Date())c.remove()});
if(list){
 var cards=$$(".jc",list),byId={};(window.JOBS||[]).forEach(function(j){byId[j.id]=j});
 var st={cat:"",lic:[],heim:"",lohn:false,q:""},alle=false,ERST=6,L0=window.LBL||{};
 var imp={"CE":["C","C1","B"],"C":["C1","B"],"C1":["B"],"DE":["D","B"],"D":["B"]},KL=["B","C1","C","CE","D","DE"];
 var klassen=function(){var h=st.lic.filter(function(x){return KL.indexOf(x)>-1}),a=h.slice();h.forEach(function(x){(imp[x]||[]).forEach(function(y){if(a.indexOf(y)<0)a.push(y)})});return a};
 var heimOk=function(c,h){return!h||(h==="t"?c.dataset.heim==="t":!!c.dataset.heim)};
 var passt=function(c,ohneHeim){var j=byId[c.dataset.id]||{},k=klassen();
  if(st.cat&&c.dataset.cat!==st.cat)return false;
  if(!ohneHeim&&!heimOk(c,st.heim))return false;
  if(st.lohn&&c.dataset.lohn!=="1")return false;
  if(k.length&&!c.dataset.kl.split(",").every(function(n){return k.indexOf(n)>-1}))return false;
  if(st.q){var t=(c.querySelector(".sign").textContent+" "+j.titel+" "+j.ort+" "+j.land+" "+j.tour+" "+(j.punkte||[]).join(" ")).toLowerCase();if(t.indexOf(st.q)<0)return false}
  return true};
 var more=document.createElement("button");more.type="button";more.className="btn y more";more.addEventListener("click",function(){alle=true;render();var n=cards.filter(function(c){return!c.hidden})[ERST];n&&n.querySelector("h3 a").focus({preventScroll:true})});
 var leer=document.createElement("div");leer.className="empty";leer.innerHTML='<b style="color:#fff;font-size:18px">Gerade keine passende Stelle.</b><br>Bewirb dich trotzdem – wir melden uns, sobald etwas Passendes reinkommt.<br><br><a class="btn y" href="#bewerben">Initiativ bewerben</a> <a class="btn wa" href="#alarm">Jobalarm aktivieren</a>';
 var ads=(window.ADS||[]).map(function(h){var d=document.createElement("div");d.innerHTML=h;return d.firstElementChild});
 var render=function(){
  var r=cards.filter(function(c){return passt(c)}),kl=klassen();
  cards.forEach(function(c){c.hidden=true});
  r.forEach(function(c,i){c.hidden=!alle&&i>=ERST;
   var m=c.querySelector(".mt");m.hidden=!kl.length;if(kl.length){var f=c.dataset.zu?c.dataset.zu.split(",").filter(function(x){return st.lic.indexOf(x)<0}):[];m.className="mt"+(f.length?" nd":"");m.textContent=f.length?"Klasse passt. Zusätzlich nötig: "+f.join(" und "):"Passt zu deinen Scheinen"}});
  /* Eigenwerbung PS immer sichtbar nach der ersten Kartenreihe, übrige Werbung nach je 6 Stellen */
  var ps=ads.filter(function(a){return a.classList.contains("ps")})[0],rest=ads.filter(function(a){return a!==ps}),sp=getComputedStyle(list).gridTemplateColumns.split(" ").length;
  var setz=function(a,pos,weg){var n=r[Math.min(pos,r.length)-1];a.hidden=!n||weg;a.style.display=a.hidden?"none":"";if(n)n.parentNode.insertBefore(a,n.nextSibling)};
  rest.forEach(function(a,k){setz(a,ERST*(k+1),k>0&&(!alle||r.length<=ERST*k))});if(ps)setz(ps,sp===2?4:3,false);
  more.hidden=alle||r.length<=ERST;more.style.display=more.hidden?"none":"";more.textContent=(L0.all||"Alle {n} Stellen zeigen").replace("{n}",r.length);
  if(!more.hidden)list.insertBefore(more,r[ERST-1].nextSibling);
  if(r.length)leer.remove();else list.appendChild(leer);
  $$("#heim button").forEach(function(b){b.querySelector("i").textContent=cards.filter(function(c){return passt(c,true)&&heimOk(c,b.dataset.h)}).length});
  var hc=$("#hits");hc&&(hc.textContent=r.length);suchleiste()};
 var such=function(){return{cat:st.cat,lic:st.lic,heim:st.heim,lohn:st.lohn,q:st.q}},aktiv=function(){return!!(st.cat||st.lic.length||st.heim||st.lohn||st.q)};
 var gem=$("#sbar")?LS.get("fj-suche",null):null,info="";
 var suchleiste=function(){var b=$("#sbar");if(!b)return;var s=$("#ssave"),gleich=gem&&JSON.stringify(gem.f)===JSON.stringify(such());
  b.hidden=!aktiv()&&!gem;s.textContent=gleich?"Suche löschen":"Suche merken";
  $("#smsg").textContent=gleich?(info||"Suche gemerkt. Beim nächsten Besuch zeigen wir dir hier, was neu dazugekommen ist."):"Diese Suche merken und beim nächsten Besuch nur sehen, was neu ist – ohne Konto."};
 var druecken=function(sel,f){$$(sel).forEach(function(x){x.setAttribute("aria-pressed",!!f(x))})};
 var zeigen=function(){druecken("#cat button",function(x){return x.dataset.c===st.cat});druecken("#heim button",function(x){return x.dataset.h===st.heim});druecken("#licChips .chip",function(x){return st.lic.indexOf(x.dataset.lic)>-1});
  $("#lohn")&&($("#lohn").checked=st.lohn);$("#q")&&($("#q").value=st.q);$$('#apply input[name="Fuehrerschein"]').forEach(function(i){if(st.lic.indexOf(i.value)>-1)i.checked=true})};
 $$("#cat button").forEach(function(b){b.addEventListener("click",function(){st.cat=b.dataset.c;alle=false;zeigen();render()})});
 $$("#heim button").forEach(function(b){b.addEventListener("click",function(){st.heim=b.dataset.h;alle=false;zeigen();render()})});
 $("#lohn")&&$("#lohn").addEventListener("change",function(e){st.lohn=e.target.checked;render()});
 $("#q")&&$("#q").addEventListener("input",function(e){st.q=e.target.value.trim().toLowerCase();render()});
 $$("#licChips .chip").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.lic,on=st.lic.indexOf(k)<0;st.lic=on?st.lic.concat(k):st.lic.filter(function(x){return x!==k});b.setAttribute("aria-pressed",on);
  $$('#apply input[name="Fuehrerschein"]').forEach(function(i){if(i.value===k)i.checked=on});render()})});
 $("#ssave")&&$("#ssave").addEventListener("click",function(){info="";if(gem&&JSON.stringify(gem.f)===JSON.stringify(such())){gem=null;LS.set("fj-suche",null);st={cat:"",lic:[],heim:"",lohn:false,q:""};zeigen()}
  else{gem={f:such(),ids:cards.map(function(c){return c.dataset.id}),am:new Date().toISOString().slice(0,10)};if(!LS.set("fj-suche",gem)){gem=null;$("#smsg").textContent="Dein Browser lässt das Speichern gerade nicht zu.";return}}render()});
 if(gem&&gem.f&&gem.f.lic){for(var gk in st)if(gk in gem.f)st[gk]=gem.f[gk];zeigen();
  var neu=cards.filter(function(c){return gem.ids.indexOf(c.dataset.id)<0&&passt(c)}),am=gem.am.split("-").reverse().slice(0,2).join(".")+".";
  neu.slice().reverse().forEach(function(c){var t=document.createElement("span");t.className="neu";t.textContent="Neu für dich";c.appendChild(t);cards.splice(cards.indexOf(c),1);cards.unshift(c);list.insertBefore(c,list.firstChild)});
  info="Willkommen zurück. "+(neu.length?(neu.length===1?"1 neue Stelle":neu.length+" neue Stellen")+" für deine Suche seit "+am:"Seit "+am+" ist für deine Suche nichts Neues dazugekommen.");
  gem.ids=cards.map(function(c){return c.dataset.id});gem.am=new Date().toISOString().slice(0,10);LS.set("fj-suche",gem)}else gem=null;
 render();
}

/* Merken, Vergleichen, Teilen (Merkliste liegt nur im Browser des Fahrers) */
(function(){var L=window.LBL||{},J={};(window.JOBS||[]).forEach(function(j){if(!j.online_bis||new Date(j.online_bis+"T23:59:59")>=new Date())J[j.id]=j});if(!$("[data-save]"))return;
 var ids=LS.get("fj-merk",[]).filter(function(i){return J[i]}),bar=null,dlg=null,base=window.JOBBASE||"";
 function url(id){return new URL(base+"stellen/"+id+".html",location.href).href.split("?")[0]}
 function sync(){$$("[data-save]").forEach(function(b){var on=ids.indexOf(b.dataset.save)>-1;b.setAttribute("aria-pressed",on);var s=b.querySelector("span");s&&(s.textContent=on?L.saved:L.save)});
  if(list){if(!bar){bar=document.createElement("button");bar.type="button";bar.className="mk";bar.addEventListener("click",auf);document.body.appendChild(bar)}
   bar.hidden=!ids.length;bar.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h12v16l-6-4.5L6 20z"/></svg>'+esc(L.mine)+": "+ids.length}}
 function toggle(id){var i=ids.indexOf(id);i<0?ids.push(id):ids.splice(i,1);LS.set("fj-merk",ids.length?ids:null);sync()}
 function auf(){if(!dlg){dlg=document.createElement("dialog");dlg.className="cmpd";dlg.setAttribute("aria-label",L.mine);document.body.appendChild(dlg);
   dlg.addEventListener("click",function(e){var r=e.target.closest("[data-rm]");if(r){toggle(r.dataset.rm);ids.length?auf():dlg.close();return}if(e.target===dlg||e.target.closest("[data-x]"))dlg.close()})}
  var js=ids.slice(0,3).map(function(i){return J[i]}),row=function(k,f){return'<tr><th scope="row">'+esc(k)+"</th>"+js.map(function(j){return"<td>"+f(j)+"</td>"}).join("")+"</tr>"};
  var sg=function(j){var c=$('.jc[data-id="'+j.id+'"] .sign');return c?c.outerHTML:'<span class="sign"><b>'+esc(j.ort)+"</b></span>"};
  dlg.innerHTML='<div class="vh"><h2>'+esc(js.length>1?L.cmp:L.mine)+'</h2><button type="button" class="tl" data-x>'+esc(L.close)+'</button></div><div class="vs"><table><thead><tr><th></th>'+js.map(function(j){return'<th scope="col">'+sg(j)+"</th>"}).join("")+"</tr></thead><tbody>"+
   row(L.job||"Stelle",function(j){return esc(j.titel)})+row(L.pay,function(j){return'<b>'+esc(j.lohn)+"</b>"})+row(L.home,function(j){return esc(j.heimkehr)})+row(L.tour,function(j){return esc(j.tour)})+row(L.lic,function(j){return esc(j.fuehrerschein.join(" + "))})+row(L.veh,function(j){return esc(j.fahrzeug)})+
   row("",function(j){return'<a class="btn y" href="'+base+"stellen/"+esc(j.id)+'.html">'+esc(L.go)+'</a><button type="button" class="rm" data-rm="'+esc(j.id)+'">'+esc(L.rm)+"</button>"})+"</tbody></table></div>"+(ids.length>3?'<p class="note">'+esc(L.max)+"</p>":"");
  if(!dlg.open)dlg.showModal()}
 document.addEventListener("click",function(e){var s=e.target.closest("[data-save]"),t=e.target.closest("[data-share]");if(s){e.preventDefault();toggle(s.dataset.save)}
  if(t){e.preventDefault();var j=J[t.dataset.share];if(!j)return;var txt=j.titel+"\n"+j.ort+"\n"+j.lohn,u=url(j.id);
   if(navigator.share)navigator.share({title:j.titel,text:txt,url:u}).catch(function(){});else window.open("https://wa.me/?text="+encodeURIComponent(txt+"\n"+u),"_blank","noopener")}});
 sync()})();

/* Fahrer-Bewerbung */
var ap=$("#apply");
if(ap){
 var I=window.I18N||{},DE={};$$("[data-t]",ap).forEach(function(e){DE[e.dataset.t]=e.textContent});
 $$(".langs button",ap).forEach(function(b){b.addEventListener("click",function(){var l=b.dataset.l;$$(".langs button",ap).forEach(function(x){x.setAttribute("aria-pressed",x===b)});
  $$("[data-t]",ap).forEach(function(e){var k=e.dataset.t;e.textContent=(l==="de"?DE[k]:(I[l]&&I[l][k]))||DE[k]});ap.Sprache.value=l.toUpperCase()})});
 if(window.LANG){var lb=$('.langs button[data-l="'+window.LANG+'"]',ap);lb&&lb.click()}
 if(Q.get("job")){var jj=(window.JOBS||[]).filter(function(j){return j.id===Q.get("job")})[0];if(jj){ap.Job.value=jj.titel+" – "+jj.ort+" [ID "+jj.id+"]";
  if(jj.paket&&jj.paket!=="ps"){var fw=document.createElement("label");fw.className="cons";fw.innerHTML='<input type="checkbox" name="Weiterleitung" value="JA" required><span>Ich bewerbe mich bei <b></b> und bin einverstanden, dass PS Personalvermittlung meine Bewerbung mit Kontaktdaten und Unterlagen an diesen Arbeitgeber weiterleitet.</span>';fw.querySelector("b").textContent=jj.arbeitgeber;var cn=ap.querySelector('input[name="Einwilligung"]').closest("label");cn.parentNode.insertBefore(fw,cn);
   var h=document.createElement("input");h.type="hidden";h.name="Arbeitgeber_Job";h.value=jj.id;ap.appendChild(h)}}}
 var ok=["anderes",""];function geo(){var bad=ap.Wohnland.value==="anderes"&&ap.Staatsangehoerigkeit.value==="anderes";$("#geo").hidden=!bad;return!bad}
 ap.Wohnland.addEventListener("change",geo);ap.Staatsangehoerigkeit.addEventListener("change",geo);
 ap.addEventListener("submit",function(e){
  if(ap._honey.value){e.preventDefault();return}
  if(!ap.checkValidity()||!geo()){e.preventDefault();ap.reportValidity();return}
  var fs=$$('input[name="Fuehrerschein"]:checked',ap).map(function(i){return i.value}).join(", ")||"ohne Angabe";
  ap._subject.value="Neue Bewerbung (Fahrerjobs): "+ap.Name.value.trim()+" – "+fs+" ("+ap.Wohnland.value+")"+(ap.Arbeitgeber_Job?" [Job "+ap.Arbeitgeber_Job.value+"]":"");
  ap._next.value=new URL((window.JOBBASE||"")+"danke-fahrer.html?l="+encodeURIComponent((ap.Sprache.value||"DE").toLowerCase()),location.href).href});
}
/* Danke-Seite: Unterlagen per WhatsApp nachreichen, wenn die Anhänge nicht ankamen */
if(/(danke-(fahrer|arbeitgeber)|werben)\.html$/.test(location.pathname)&&Q.get("docs")==="wa"){(function(){var D={sie:["Ihre Angaben sind angekommen, aber Ihr Logo konnten wir leider nicht empfangen. Bitte senden Sie es uns kurz per WhatsApp oder an info@ps-personalvermittlung.de.","Logo per WhatsApp senden","Guten Tag, hier ist unser Logo für die Anzeige bei Fahrerjobs direkt."],
  de:["Deine Bewerbung ist da, aber deine Unterlagen (Lebenslauf, Führerschein) konnten wir leider nicht empfangen. Schick sie uns bitte kurz per WhatsApp.","Unterlagen per WhatsApp senden","Hallo, hier sind meine Unterlagen zur Bewerbung bei Fahrerjobs direkt."],
  en:["We received your application, but unfortunately not your documents (CV, driving licence). Please send them to us via WhatsApp.","Send documents via WhatsApp","Hello, here are my documents for my application at Fahrerjobs direkt."],
  pl:["Twoje zgłoszenie dotarło, ale niestety nie otrzymaliśmy dokumentów (CV, prawo jazdy). Wyślij je nam proszę przez WhatsApp.","Wyślij dokumenty przez WhatsApp","Dzień dobry, przesyłam moje dokumenty do zgłoszenia w Fahrerjobs direkt."],
  ro:["Am primit candidatura ta, dar din păcate nu și documentele (CV, permis). Te rugăm să ni le trimiți pe WhatsApp.","Trimite documentele pe WhatsApp","Bună ziua, vă trimit documentele pentru candidatura mea la Fahrerjobs direkt."],
  sq:["Aplikimi yt arriti, por fatkeqësisht dokumentet (CV, patenta) nuk na arritën. Të lutem na i dërgo në WhatsApp.","Dërgo dokumentet në WhatsApp","Përshëndetje, ja dokumentet e mia për aplikimin në Fahrerjobs direkt."],
  bs:["Tvoja prijava je stigla, ali nažalost nismo primili tvoje dokumente (biografija, vozačka dozvola). Molimo pošalji nam ih preko WhatsAppa.","Pošalji dokumente preko WhatsAppa","Pozdrav, šaljem svoje dokumente za prijavu na Fahrerjobs direkt."]};
 var t=/danke-fahrer/.test(location.pathname)?D[(Q.get("l")||"de").toLowerCase()]||D.de:D.sie,ld=$("#pbox")||$("main .lead")||$(".lead");if(!ld)return;
 var p=document.createElement("p");p.className="lead";p.style.marginTop="18px";p.textContent=t[0];
 var a=document.createElement("a");a.className="btn y";a.target="_blank";a.rel="noopener";a.href="https://wa.me/491739505568?text="+encodeURIComponent(t[2]);a.textContent=t[1];
 var w=document.createElement("p");w.style.marginTop="18px";w.appendChild(a);ld.parentNode.insertBefore(p,ld.nextSibling);p.parentNode.insertBefore(w,p.nextSibling)})()}

/* Arbeitgeber-Anzeige */
var po=$("#post");
if(po){
 var pk=Q.get("paket");if(pk&&po.Paket.querySelector('option[value="'+pk+'"]'))po.Paket.value=pk;
 function abo(){var a=po.Paket.value==="abo"||po.Paket.value==="werbung";$("#stelle").hidden=a;$$("#stelle input,#stelle textarea,#stelle select").forEach(function(i){if(/^(Stellentitel|Einsatzort|Beschreibung|Fahrzeug|Lohn_von|Heimkehr)$/.test(i.name))i.required=!a})}
 po.Paket.addEventListener("change",abo);abo();
 po.addEventListener("submit",function(e){
  if(po._honey.value){e.preventDefault();return}
  if(!po.checkValidity()){e.preventDefault();po.reportValidity();return}
  var p=(window.PREISE||{})[po.Paket.value]||{};
  po._subject.value="Neue Stellenanzeige (Fahrerjobs): "+(p.name||po.Paket.value)+" – "+po.Firma.value.trim();
  po._next.value=new URL("danke-arbeitgeber.html?paket="+po.Paket.value,location.href).href});
 var sb=po.querySelector('button[type="submit"]'),sbt=sb&&sb.textContent;function gb(){if(sb)sb.textContent=po.Paket.value==="gratis"?"Gratis-Anzeige absenden →":sbt}
 po.Paket.addEventListener("change",gb);gb();
 /* Live-Vorschau: Die Anzeige entsteht beim Ausfüllen als Stellenkarte, mit Fakten-Check */
 (function(){var pv=$("#pv");if(!pv)return;var mm=matchMedia("(max-width:900px)"),home=pv.parentNode,agb=po.querySelector('input[name="AGB"]').closest("label");
  function platz(){mm.matches?po.insertBefore(pv,agb):home.appendChild(pv)}mm.addEventListener&&mm.addEventListener("change",platz);platz();
  function set(k,v,leer){var e=pv.querySelector('[data-v="'+k+'"]');e.textContent=v||leer;e.classList.toggle("leer",!v)}
  function eur(x,st){return(+x).toLocaleString("de-DE",st&&x%1?{minimumFractionDigits:2}:{})}
  function upd(){pv.hidden=$("#stelle").hidden;var g=function(n){return(po[n]&&po[n].value||"").trim()},lic=$$('#stelle input[name="Fuehrerschein"]:checked').map(function(i){return i.value}),std=g("Lohn_Einheit")==="Stunde",v=g("Lohn_von"),b=g("Lohn_bis");
   set("ort",g("Einsatzort"),"Ihr Einsatzort");set("firma",g("Firma"),"Ihre Firma");set("titel",g("Stellentitel"),"Ihr Stellentitel");
   set("lohn",v?eur(v,std)+(b&&+b>+v?"–"+eur(b,std):"")+" €":"","Lohn fehlt noch");set("einh",v?"brutto "+(std?"pro Stunde":"im Monat"):"","");
   set("heim",g("Heimkehr").replace(" (in Beschreibung)",""),"fehlt noch");set("tour",g("Tour"),"fehlt noch");set("lic",lic.join(" + "),"fehlt noch");set("veh",g("Fahrzeug"),"fehlt noch");
   var c=[["Einsatzort",g("Einsatzort")],["Lohn",v],["Heimkehr",g("Heimkehr")],["Führerschein",lic.length],["Fahrzeug",g("Fahrzeug")],["Antwort in 48 Stunden (freiwillig)",po.Antwortgarantie&&po.Antwortgarantie.checked]],n=c.filter(function(x){return x[1]}).length;
   $("#pvn").textContent="Fakten-Check: "+n+" von "+c.length;$("#pvl").innerHTML=c.map(function(x){return'<li class="'+(x[1]?"ok":"")+'">'+(x[1]?"✓ ":"○ ")+x[0]+(x[1]||/freiwillig/.test(x[0])?"":" fehlt noch")+"</li>"}).join("")}
  po.addEventListener("input",upd);po.addEventListener("change",upd);upd()})();
}

/* Danke Arbeitgeber: Zahlung */
var pb=$("#pbox");
if(pb){var k=Q.get("paket")||"",P=(window.PREISE||{})[k],L=(window.PAY||{})[k];
 if(k==="gratis"){var h=$("h1");h&&(h.innerHTML="Danke! <em>Gratis-Anzeige ist da.</em>");var ey=$("main .eye");ey&&(ey.textContent="Gründer-Aktion");var nt=pb.nextElementSibling;nt&&nt.classList.contains("note")&&(nt.textContent="Es entstehen keine Kosten und kein Abo. Fragen: +49 173 9505568 · info@ps-personalvermittlung.de");$("#pmsg").textContent="Ihre Gratis-Anzeige aus der Gründer-Aktion ist bei uns angekommen. Es fällt keine Zahlung an. Wir prüfen die Anzeige und schalten sie in der Regel am selben Werktag frei – den Link bekommen Sie per E-Mail. Sind alle Gratis-Plätze schon vergeben, melden wir uns vorher bei Ihnen."}
 else if(P&&L){pb.innerHTML='<a class="btn y" href="'+L+'">'+P.name+' jetzt bezahlen – '+P.preis+' € →</a>'}
 else{$("#pmsg").textContent="Ihre Anzeige ist bei uns angekommen. Sie erhalten den Zahlungslink"+(P?" für das Paket „"+P.name+"“":"")+" in Kürze per E-Mail – die Freischaltung erfolgt nach Zahlungseingang."}}

/* Kategorie-Videos, Zähler, Spotlight */
(function(){
 var cats=$$(".cat");if(cats.length){
  var J=(window.JOBS||[]).filter(function(j){return!j.online_bis||new Date(j.online_bis+"T23:59:59")>=new Date()});
  cats.forEach(function(c){var k=c.dataset.go,n=J.filter(function(j){return j.kategorie===k}).length;var s=c.querySelector(".cn");s&&(s.textContent=n);
   c.addEventListener("click",function(){var b=$('#cat button[data-c="'+k+'"]');b&&b.click();var t=$("#jobs");t&&t.scrollIntoView({behavior:"smooth"})})});
  var red=matchMedia("(prefers-reduced-motion: reduce)").matches;
  if(!red&&"IntersectionObserver"in window){var vo=new IntersectionObserver(function(es){es.forEach(function(e){var v=e.target;if(e.isIntersecting){if(!v.src)v.src=v.dataset.src;var p=v.play();p&&p.catch(function(){})}else v.pause()})},{threshold:.35});cats.forEach(function(c){vo.observe(c.querySelector("video"))})}}
 $$("[data-count]").forEach(function(el){var t=+el.dataset.count,s=null;if(!t)return;function f(ts){s=s||ts;var p=Math.min((ts-s)/900,1);el.textContent=Math.round(t*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)});
 document.addEventListener("pointermove",function(e){var el=e.target.closest&&e.target.closest(".pk");if(!el)return;var r=el.getBoundingClientRect();el.style.setProperty("--mx",(e.clientX-r.left)+"px");el.style.setProperty("--my",(e.clientY-r.top)+"px")},{passive:true});
})();

/* App: Service Worker + Installieren */
(function(){
 if("serviceWorker"in navigator&&location.protocol==="https:")navigator.serviceWorker.register((window.SWP||"")+"sw.js").catch(function(){});
 var btns=$$("[data-inst]"),dp=null,sa=matchMedia("(display-mode: standalone)").matches||navigator.standalone;
 if(sa)return;
 var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)||(navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1);
 function show(){btns.forEach(function(b){b.hidden=false})}
 addEventListener("beforeinstallprompt",function(e){e.preventDefault();dp=e;show()});
 if(ios)show();
 var h=$("#iosHint");$("#iosOk")&&$("#iosOk").addEventListener("click",function(){h.hidden=true});
 btns.forEach(function(b){b.addEventListener("click",function(){if(dp){dp.prompt();dp.userChoice.then(function(){dp=null;btns.forEach(function(x){x.hidden=true})})}else if(ios&&h){h.hidden=false}})});
 addEventListener("appinstalled",function(){btns.forEach(function(x){x.hidden=true})});
})();



/* Signal-Hero: echtes LKW-Video in der Schrift FAHRERJOBS, Scroll-Flug durch das O ins Kinobild */
(function(){var hx=$("#hx"),v=$("#hv"),cv=$("#hcv");if(!hx||!v||!cv||!cv.getContext)return;
 var x=cv.getContext("2d"),Y="#FFC21A",RED=matchMedia("(prefers-reduced-motion: reduce)").matches,nav=$("#nav"),vb=$("#hvb");
 v.muted=true;v.src=innerWidth<760?v.dataset.srcM:v.dataset.src;
 var V=document.createElement("canvas"),vx=V.getContext("2d"),M=document.createElement("canvas"),mx=M.getContext("2d"),D=Math.min(window.devicePixelRatio||1,2),W,H,lines,fs,ox,oy,tx,ty,lh,mob,P=0,vis=true,raf=0;
 function lx(k){return mob?tx:tx+(W*.92-mx.measureText(lines[k]).width)/2}
 function lay(){W=cv.clientWidth;H=cv.clientHeight;[cv,V,M].forEach(function(c){c.width=Math.round(W*D);c.height=Math.round(H*D)});mob=W<760;lines=mob?["FAHRER","JOBS"]:["FAHRERJOBS"];
  mx.font="400 100px Anton";var wm=0;lines.forEach(function(l){wm=Math.max(wm,mx.measureText(l).width)});fs=100*W*(mob?.9:.92)/wm;lh=fs*.98;
  ty=mob?H*.14+fs*.84:H*.36-lh*lines.length/2+fs*.84;tx=(W-W*(mob?.9:.92))/2;mx.font="400 "+fs+"px Anton";
  var L=lines.length-1,o=lines[L].indexOf("O");ox=lx(L)+mx.measureText(lines[L].slice(0,o)).width+mx.measureText("O").width*.13;oy=ty+L*lh-fs*.36}
 function duo(a){vx.setTransform(D,0,0,D,0,0);vx.globalCompositeOperation="source-over";vx.globalAlpha=1;var r=Math.max(W/(v.videoWidth||1280),H/(v.videoHeight||720)),w=(v.videoWidth||1280)*r,h=(v.videoHeight||720)*r;
  vx.fillStyle="#000";vx.fillRect(0,0,W,H);if(v.readyState>=2)vx.drawImage(v,(W-w)/2,(H-h)/2,w,h);
  vx.globalCompositeOperation="saturation";vx.fillStyle="#000";vx.fillRect(0,0,W,H);vx.globalCompositeOperation="multiply";vx.fillStyle="#7d7d7d";vx.fillRect(0,0,W,H);
  vx.globalCompositeOperation="color-dodge";vx.fillStyle="#555";vx.fillRect(0,0,W,H);vx.globalCompositeOperation="multiply";vx.globalAlpha=a;vx.fillStyle=Y;vx.fillRect(0,0,W,H);vx.globalAlpha=1}
 function cl(a,b,p){return Math.min(1,Math.max(0,(p-a)/(b-a)))}function ez(p){return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2}
 function draw(){var p=RED?0:P;x.setTransform(D,0,0,D,0,0);x.globalAlpha=1;x.globalCompositeOperation="source-over";var fly=ez(cl(.04,.62,p)),full=cl(.5,.6,p),k=1+fly*fly*90;
  duo(1-.82*cl(.5,.9,p));x.fillStyle=Y;x.fillRect(0,0,W,H);
  if(full<1){mx.setTransform(D,0,0,D,0,0);mx.globalCompositeOperation="source-over";mx.clearRect(0,0,W,H);mx.setTransform(D*k,0,0,D*k,D*(ox-ox*k),D*(oy-oy*k));mx.fillStyle="#000";mx.font="400 "+fs+"px Anton";
   lines.forEach(function(l,i){mx.fillText(l,lx(i),ty+i*lh)});mx.setTransform(1,0,0,1,0,0);mx.globalCompositeOperation="source-in";mx.drawImage(V,0,0);x.drawImage(M,0,0,W,H);
   var da=1-cl(.03,.2,p);if(da>0){var L=lines.length,ds=fs*(L>1?.62:.5);x.save();x.setTransform(D*k,0,0,D*k,D*(ox-ox*k),D*(oy-oy*k));x.font="400 "+ds+"px Anton";var dw=x.measureText("DIREKT").width,re=lx(L-1)+mx.measureText(lines[L-1]).width;
    x.globalAlpha=da;x.fillStyle="#050506";x.fillText("DIREKT",L>1?lx(0):re-dw,ty+(L-1)*lh+ds*1.02);x.restore()}}
  if(full>0){x.globalAlpha=full;x.drawImage(V,0,0,W,H);x.globalAlpha=1}
  var s=cl(.62,.82,p),l1=$("#hl1"),l2=$("#hl2");l1.style.opacity=1-cl(.02,.16,p);l1.style.transform="translateY("+(-cl(.02,.16,p)*30)+"px)";l1.style.visibility=p>.18?"hidden":"visible";
  $("#hshade").style.opacity=s;$("#hbt").style.height=$("#hbb").style.height=(s*9)+"vh";l2.style.opacity=s;l2.style.visibility=s>.05?"visible":"hidden";
  $("#h1a").style.transform="translateY("+((1-cl(.64,.8,p))*110)+"%)";$("#h1b").style.transform="translateY("+((1-cl(.7,.88,p))*110)+"%)";$("#hcnt").style.opacity=cl(.75,.92,p);
  nav&&nav.classList.toggle("on-y",full<.5&&scrollY<hx.offsetHeight-100);vb.style.opacity=s>.5||RED?1:0;vb.style.pointerEvents=s>.5||RED?"auto":"none";document.body.classList.toggle("inhero",p<.9&&scrollY<hx.offsetHeight-innerHeight)}
 function scr(){var r=hx.getBoundingClientRect(),run=hx.offsetHeight-innerHeight;P=run>0?Math.min(1,Math.max(0,-r.top/run)):0}
 function loop(){scr();draw();raf=vis?requestAnimationFrame(loop):0}
 function lab(){vb.textContent=v.paused?"Video abspielen":"Video anhalten"}
 vb.hidden=false;vb.addEventListener("click",function(){v.paused?v.play():v.pause();lab()});v.addEventListener("play",lab);v.addEventListener("pause",lab);
 function start(){lay();if(RED){hx.classList.add("still");$("#hl2").style.visibility="hidden";v.addEventListener("loadeddata",draw);draw();lab();return}var pr=v.play();pr&&pr.catch(lab);lab();loop()}
 (document.fonts&&document.fonts.load?document.fonts.load("400 100px Anton").then(start,start):start());
 addEventListener("resize",function(){lay();draw()});
 if("IntersectionObserver"in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting;if(RED)return;if(vis&&!raf){raf=requestAnimationFrame(loop)}vis?v.play().catch(function(){}):v.pause()}).observe(hx);
})();

/* Kampagnen-Parameter (UTM) bei internen Links und Formularen erhalten – ohne Speicherung auf dem Gerät */
(function(){var Q=new URLSearchParams(location.search),U=new URLSearchParams();["utm_source","utm_medium","utm_campaign","utm_content","utm_term"].forEach(function(k){Q.get(k)&&U.set(k,Q.get(k))});
 var us=U.toString();
 $$("form").forEach(function(f){if(!f.action||f.action.indexOf("formsubmit")<0)return;var h=f.querySelector('input[name="Kampagne"]');if(!us)return;if(!h){h=document.createElement("input");h.type="hidden";h.name="Kampagne";f.appendChild(h)}h.value=decodeURIComponent(us)});
 if(!us)return;window.FJ_UTM=us;
 $$("a[href]").forEach(function(a){var u;try{u=new URL(a.getAttribute("href"),location.href)}catch(e){return}if(u.origin!==location.origin||!/(\.html|\/)$/.test(u.pathname))return;U.forEach(function(v,k){u.searchParams.set(k,v)});a.href=u.pathname+u.search+u.hash});
})();

/* Formulare: verständliche Fehler, Upload-Prüfung, kein doppeltes Absenden */
(function(){var MAXMB=5;
 /* Versand im Hintergrund. Reihenfolge: mit Anhängen -> ohne Anhänge (mit Vermerk) -> WhatsApp mit ausgefüllten Angaben.
    So geht auch bei einer Störung des Formulardienstes keine Anfrage verloren. */
 var TX={DE:["Wird gesendet …","Wird gesendet. Das kann bis zu 4 Minuten dauern – bitte die Seite nicht schließen.","Das Senden hat leider nicht geklappt. Schick uns deine Angaben bitte mit einem Klick per WhatsApp:","Per WhatsApp senden"],
  SIE:["Wird gesendet …","Wird gesendet. Das kann bis zu 4 Minuten dauern – bitte schließen Sie die Seite nicht.","Das Senden hat leider nicht geklappt. Bitte senden Sie uns Ihre Angaben mit einem Klick per WhatsApp:","Per WhatsApp senden"],
  EN:["Sending …","Sending. This can take up to 4 minutes – please do not close the page.","Sorry, sending did not work. Please send us your details via WhatsApp with one click:","Send via WhatsApp"],
  PL:["Wysyłanie …","Wysyłanie. Może to potrwać do 4 minut – nie zamykaj strony.","Niestety wysyłanie się nie powiodło. Wyślij nam swoje dane jednym kliknięciem przez WhatsApp:","Wyślij przez WhatsApp"],
  RO:["Se trimite …","Se trimite. Poate dura până la 4 minute – te rugăm să nu închizi pagina.","Din păcate, trimiterea nu a reușit. Trimite-ne datele tale cu un clic pe WhatsApp:","Trimite pe WhatsApp"],
  SQ:["Duke u dërguar …","Duke u dërguar. Mund të zgjasë deri në 4 minuta – të lutem mos e mbyll faqen.","Fatkeqësisht dërgimi nuk funksionoi. Na i dërgo të dhënat me një klik në WhatsApp:","Dërgo në WhatsApp"],
  BS:["Šalje se …","Šalje se. To može potrajati do 4 minute – molimo ne zatvaraj stranicu.","Nažalost, slanje nije uspjelo. Pošalji nam svoje podatke jednim klikom preko WhatsAppa:","Pošalji preko WhatsAppa"]};
 function tx(f,i){var l=f.id==="apply"?f.Sprache.value:f.id==="alarmf"?"DE":"SIE";return(TX[l]||TX.DE)[i]}
 function post(f,fd,ms){var c=new AbortController(),t=setTimeout(function(){c.abort()},ms);
  return fetch(f.action.replace("formsubmit.co/","formsubmit.co/ajax/"),{method:"POST",body:fd,headers:{Accept:"application/json"},signal:c.signal}).then(function(r){return r.json().then(function(j){if(!r.ok||String(j.success)!=="true")throw new Error("Versand "+r.status)})}).then(function(){clearTimeout(t)},function(x){clearTimeout(t);throw x})}
 /* Anhänge: normaler Formularversand in einem unsichtbaren Rahmen. Der /ajax/-Weg von FormSubmit lässt Dateien
    stillschweigend weg! Erfolg = Rahmen landet auf unserer eigenen Danke-Seite, bei Serverfehler ist er fremd. */
 function upload(f,ms){return new Promise(function(ok,no){var i=document.createElement("iframe"),n="fjup"+Date.now(),weg=false,ziel=f._next.value,tg=f.getAttribute("target"),
   leer=$$('input[type="file"]',f).filter(function(x){return!(x.files&&x.files[0])});
  i.name=n;i.hidden=true;i.style.display="none";i.setAttribute("aria-hidden","true");document.body.appendChild(i);
  function ende(fn,x){clearTimeout(t);i.onload=null;setTimeout(function(){i.remove()},0);fn(x)}
  var t=setTimeout(function(){ende(no,new Error("Zeit"))},ms);
  i.onload=function(){if(!weg)return;var h="";try{h=i.contentWindow.location.href}catch(e){}if(h==="about:blank")return;h.indexOf(location.origin+"/")===0?ende(ok):ende(no,new Error("Server"))};
  f._next.value=new URL((window.JOBBASE||"")+"upload-ok.html",location.href).href;f.target=n;leer.forEach(function(x){x.disabled=true});weg=true;
  HTMLFormElement.prototype.submit.call(f);
  f._next.value=ziel;tg===null?f.removeAttribute("target"):f.setAttribute("target",tg);leer.forEach(function(x){x.disabled=false})})}
 function send(f,btn,er){var st=f.querySelector(".fst");
  if(!st){st=document.createElement("p");st.className="note fst";st.setAttribute("role","status");btn.parentNode.insertBefore(st,btn.nextSibling)}
  st.textContent=tx(f,1);
  var files=$$('input[type="file"]',f).filter(function(i){return i.files&&i.files[0]}),names=files.map(function(i){return i.files[0].name}).join(", ");
  function data(){var fd=new FormData(f);$$('input[type="file"]',f).forEach(function(i){fd.delete(i.name)});
   if(files.length){fd.set("_subject",f._subject.value+" [ohne Anhang]");fd.append("Hinweis","Anhang konnte technisch nicht übertragen werden ("+names+"). Absender wurde gebeten, ihn per WhatsApp zu schicken.")}return fd}
  /* Bei schnellem Serverfehler einmal wiederholen, nach Zeitüberschreitung nicht (Mail könnte schon raus sein) */
  function text(){return post(f,data(),170000).catch(function(x){if(x&&x.name==="AbortError")throw x;return new Promise(function(r){setTimeout(r,3000)}).then(function(){return post(f,data(),170000)})})}
  function done(docs){var u=new URL(f._next.value,location.href);if(docs)u.searchParams.set("docs","wa");location.href=u.href}
  /* FormSubmit braucht oft über eine Minute: Upload läuft bis 220 s weiter, nach 100 s geht zusätzlich die Fassung ohne Anhang raus. Wer zuerst fertig ist, zählt. */
  function mitDatei(){return new Promise(function(ok,no){var offen=2,an=false,fertig=false;
   function weg(){if(!--offen)no(new Error("Versand"))}
   function ersatz(){if(an||fertig)return;an=true;text().then(function(){fertig=true;ok(true)},weg)}
   upload(f,220000).then(function(){fertig=true;ok(false)},function(){ersatz();weg()});setTimeout(ersatz,100000)})}
  (files.length?mitDatei():text().then(function(){return false})).then(done)
  .catch(function(){delete f.dataset.sent;btn.disabled=false;btn.textContent=btn.dataset.lbl;st.textContent="";
   var z=[f._subject.value];new FormData(f).forEach(function(v,k){if(typeof v==="string"&&v&&k[0]!=="_"&&!/^(Quelle|Einwilligungstext|Kampagne)$/.test(k))z.push(k+": "+v)});
   er.textContent=tx(f,2)+" ";var a=document.createElement("a");a.className="btn y";a.style.marginTop="12px";a.href="https://wa.me/491739505568?text="+encodeURIComponent(z.join("\n").slice(0,1500));a.target="_blank";a.rel="noopener";a.textContent=tx(f,3);
   er.appendChild(document.createElement("br"));er.appendChild(a);er.hidden=false;er.scrollIntoView({block:"center"})})}
 $$("form.f").forEach(function(f){var btn=f.querySelector('button[type="submit"]');var er=f.querySelector(".ferr");if(!er){er=document.createElement("p");er.className="ferr";er.setAttribute("role","alert");er.hidden=true;btn&&btn.parentNode.insertBefore(er,btn)}
  f.addEventListener("input",function(e){e.target.classList&&e.target.classList.remove("bad")});
  f.addEventListener("change",function(e){var i=e.target;if(i.type==="file"){var big=i.files&&i.files[0]&&i.files[0].size>MAXMB*1048576;i.setCustomValidity(big?"Datei zu groß (höchstens "+MAXMB+" MB)":"");i.classList.toggle("bad",!!big)}});
  f.addEventListener("submit",function(e){var pre=e.defaultPrevented;var bad=[];
   $$('input[type="file"]',f).forEach(function(i){i.setCustomValidity(i.files&&i.files[0]&&i.files[0].size>MAXMB*1048576?"Datei zu groß":"")});
   $$("input,select,textarea",f).forEach(function(i){if(i.type!=="hidden"&&i.name&&i.name[0]!=="_"&&!i.checkValidity()){i.classList.add("bad");bad.push(i)}});
   if(bad.length){e.preventDefault();var lab=function(i){var l=i.closest("label");return l?(l.querySelector("span")||l).textContent.replace(/\s+/g," ").replace("*","").trim().slice(0,60):i.name};
    er.textContent="Bitte prüfen: "+bad.slice(0,4).map(lab).join(", ")+(bad.some(function(i){return i.type==="file"})?" (Dateien höchstens "+MAXMB+" MB, gern als Handyfoto)":"")+".";er.hidden=false;bad[0].focus();return}
   er.hidden=true;if(pre)return;if(f.dataset.sent){e.preventDefault();return}
   f.dataset.sent="1";if(btn){btn.disabled=true;btn.dataset.lbl=btn.textContent;btn.textContent=tx(f,0)}
   if(window.fetch&&window.AbortController&&window.FormData&&FormData.prototype.delete&&f.action.indexOf("formsubmit.co/")>0){e.preventDefault();send(f,btn,er)}});
 });
 addEventListener("pageshow",function(){$$("form.f").forEach(function(f){delete f.dataset.sent;var b=f.querySelector('button[type="submit"]');if(b&&b.dataset.lbl){b.disabled=false;b.textContent=b.dataset.lbl}})});
 var al=$("#alarmf");if(al){al.addEventListener("submit",function(e){if(al._honey.value){e.preventDefault();return}al._next.value=new URL("danke-fahrer.html?alarm=1"+(window.FJ_UTM?"&"+window.FJ_UTM:""),location.href).href},true)}
})();

/* Cookie-Einstellungen / Einwilligung: Tracking (TikTok-Pixel, Google Ads) startet nur nach Zustimmung.
   Google Ads nur auf Arbeitgeber-Seiten (kein Tracking der Fahrer). */
(function(){var PX=window.FJ_TIKTOK||"",AG=/(^|\/)(arbeitgeber|danke-arbeitgeber|zahlung)\.html$/.test(location.pathname),GA=AG&&window.FJ_GADS||"",GC=window.FJ_GADS_CONV||"",K="fj-consent";function get(){try{return JSON.parse(localStorage.getItem(K)||"null")}catch(e){return null}}function set(m){try{localStorage.setItem(K,JSON.stringify({v:1,marketing:!!m,ts:new Date().toISOString()}))}catch(e){}}
 function gads(){if(!GA||window.gtag)return;window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments)};gtag("consent","default",{ad_storage:"granted",ad_user_data:"granted",ad_personalization:"denied",analytics_storage:"denied"});var s=document.createElement("script");s.async=!0;s.src="https://www.googletagmanager.com/gtag/js?id="+GA;document.head.appendChild(s);gtag("js",new Date());gtag("config",GA);if(GC&&/danke-arbeitgeber/.test(location.pathname))gtag("event","conversion",{send_to:GC})}
 function load(){gads();if(!PX||window.ttq)return;!function(w,d,t){w.TiktokAnalyticsObject=t;var ttq=w[t]=w[t]||[];ttq.methods=["page","track","identify","instances","debug","on","off","once","ready","alias","group","enableCookie","disableCookie"];ttq.setAndDefer=function(t,e){t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}};for(var i=0;i<ttq.methods.length;i++)ttq.setAndDefer(ttq,ttq.methods[i]);ttq.load=function(e){var s=d.createElement("script");s.async=!0;s.src="https://analytics.tiktok.com/i18n/pixel/events.js?sdkid="+e+"&lib="+t;var a=d.getElementsByTagName("script")[0];a.parentNode.insertBefore(s,a)};ttq.load(PX);ttq.page();if(/danke-/.test(location.pathname))ttq.track("SubmitForm")}(window,document,"ttq")}
 var dlg=document.createElement("div");dlg.className="cdlg";dlg.setAttribute("role","dialog");dlg.setAttribute("aria-label","Cookie-Einstellungen");dlg.hidden=true;
 var ANY=PX||GA,WER=[PX?"TikTok":"",GA?"Google Ads":""].filter(Boolean).join(" und "),TXT=GA&&!PX?'Wir möchten messen, ob Sie über unsere Google-Anzeige zu uns gekommen sind und ob danach eine Anfrage eingeht. Das passiert nur, wenn Sie zustimmen. Notwendige Funktionen laufen immer.':'Wir möchten messen, über welche Werbeanzeige ('+WER+') du zu uns kommst. Das passiert nur, wenn du zustimmst. Notwendige Funktionen laufen immer.';
 function show(full){var c=get();dlg.innerHTML=ANY?'<div><b>Cookies und Tracking</b><p>'+TXT+'</p>'+(full?'<label class="tog"><input type="checkbox" checked disabled> Notwendig (immer aktiv)</label><label class="tog"><input type="checkbox" id="cmk"'+(c&&c.marketing?" checked":"")+'> Marketing ('+WER+')</label>':'')+'<div class="cb"><button type="button" class="btn y" data-c="all">Alle akzeptieren</button><button type="button" class="btn y" data-c="nec">Nur notwendige</button>'+(full?'<button type="button" class="btn o" data-c="save">Auswahl speichern</button>':'<button type="button" class="btn o" data-c="set">Einstellungen</button>')+'</div><p class="note"><a href="'+(window.SWP||"")+'datenschutz.html">Datenschutz</a></p></div>'
  :'<div><b>Cookie-Einstellungen</b><p>Diese Seite setzt keine Cookies oder Tracking-Dienste für Statistik oder Werbung ein. Es ist daher keine Einwilligung nötig. Auf den Seiten für Arbeitgeber messen wir nach Einwilligung den Erfolg unserer Google-Anzeigen; dort können Sie zustimmen oder ablehnen.</p><div class="cb"><button type="button" class="btn y" data-c="close">Verstanden</button></div></div>';dlg.hidden=false;var f=dlg.querySelector("button");f&&f.focus()}
 dlg.addEventListener("click",function(e){var b=e.target.closest("button[data-c]");if(!b)return;var c=b.dataset.c,was=get();if(c==="set"){show(true);return}
  if(c==="all")set(true);else if(c==="nec")set(false);else if(c==="save")set($("#cmk",dlg).checked);dlg.hidden=true;var now=get();if(now&&now.marketing)load();else if(was&&was.marketing)location.reload()});
 document.body.appendChild(dlg);$$("[data-cookie]").forEach(function(b){b.addEventListener("click",function(){show(true)})});
 if(ANY){var c=get();if(!c)show(false);else if(c.marketing)load()}
})();
})();
