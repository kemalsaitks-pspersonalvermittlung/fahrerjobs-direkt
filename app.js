(function(){
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))};
var Q=new URLSearchParams(location.search);
/* Texte: _t(…) mit dem deutschen Text liefert auf den Sprachseiten die Übersetzung aus txt.js (src/texte.json), sonst den deutschen Text */
var TXT=window.TXT||{},LG=window.LANG||"de",_t=function(s){return TXT[s]||s};
/* Navigation */
var nav=$("#nav");function sc(){var st=$("#start");nav&&nav.classList.toggle("s",scrollY>(st?st.offsetHeight-90:30))}addEventListener("scroll",sc,{passive:true});sc();
var bg=$("#burger"),menu=$("#menu");bg&&bg.addEventListener("click",function(){var o=menu.classList.toggle("open");bg.setAttribute("aria-expanded",o)});
$$("#menu a").forEach(function(a){a.addEventListener("click",function(){menu.classList.remove("open");bg&&bg.setAttribute("aria-expanded","false")})});
/* Sprachumschalter: Klick daneben oder Escape schließt ihn; das Menü und die Sprachliste sind nie gleichzeitig offen */
var ls=$(".ls");ls&&(document.addEventListener("click",function(e){ls.contains(e.target)||(ls.open=false)}),document.addEventListener("keydown",function(e){if(e.key==="Escape"&&ls.open){ls.open=false;$("summary",ls).focus()}}),
 ls.addEventListener("toggle",function(){if(ls.open&&menu){menu.classList.remove("open");bg&&bg.setAttribute("aria-expanded","false")}}));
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
 var more=document.createElement("button");more.type="button";more.className="btn y more";more.addEventListener("click",function(){alle=true;render();var n=$$(".jc",list).filter(function(c){return!c.hidden})[ERST];n&&n.querySelector("h3 a").focus({preventScroll:true})});
 var leer=document.createElement("div");leer.className="empty";var LX=L0.leer||["Gerade keine passende Stelle","Bewirb dich trotzdem, wir melden uns, sobald etwas Passendes reinkommt.","Initiativ bewerben","Jobalarm aktivieren"];leer.innerHTML='<b>'+esc(LX[0])+'</b><br>'+esc(LX[1])+'<br><br><a class="btn y" href="#bewerben">'+esc(LX[2])+'</a> <a class="btn wa" href="#alarm">'+esc(LX[3])+'</a>';
 var ads=(window.ADS||[]).map(function(h){var d=document.createElement("div");d.innerHTML=h;return d.firstElementChild});
 /* Ort gewählt (ort.js): Entfernung auf die Karten, Liste danach sortieren; ohne Ort wieder die alte Reihenfolge */
 var sortiert=false,oz=null,ortAlt=null;
 var nachOrt=function(r){var O=window.FJ_ORT,T=window.FJ_ORT_T;if(!O&&!sortiert)return r;
  var d=new Map();
  cards.forEach(function(c){var m=c.querySelector(".km"),n=O?window.FJ_NAH(c):null;d.set(c,n?n.d:1e9);
   if(O&&!m){m=document.createElement("p");var bd=c.querySelector(".bd");bd.insertBefore(m,bd.firstChild)}
   if(m){m.hidden=!O;m.className="km"+(n?"":" unb");m.textContent=!O?"":!n?T.unbek:n.km<5?T.nah:T.luft.replace("{km}",n.km)}});
  if(O){if(!oz){oz=document.createElement("div");oz.className="ortsort";oz.innerHTML='<p role="status"></p><button type="button" class="btn o"></button>';oz.lastChild.textContent=T.weg;oz.lastChild.addEventListener("click",function(){window.FJ_ORT_WEG()});list.parentNode.insertBefore(oz,list)}
   oz.firstChild.textContent=T.sort.replace("{ort}",O.n);r=r.slice().sort(function(a,b){return d.get(a)-d.get(b)||cards.indexOf(a)-cards.indexOf(b)})}
  oz&&(oz.hidden=!O);
  (O?r.concat(cards.filter(function(c){return r.indexOf(c)<0})):cards).forEach(function(c){list.appendChild(c)});sortiert=!!O;return r};
 var render=function(){
  var r=nachOrt(cards.filter(function(c){return passt(c)})),kl=klassen();
  cards.forEach(function(c){c.hidden=true});
  r.forEach(function(c,i){c.hidden=!alle&&i>=ERST;
   var m=c.querySelector(".mt");m.hidden=!kl.length;if(kl.length){var f=c.dataset.zu?c.dataset.zu.split(",").filter(function(x){return st.lic.indexOf(x)<0}):[];m.className="mt"+(f.length?" nd":"");m.textContent=f.length?(L0.fehlt||"Klasse passt. Zusätzlich nötig: ")+f.map(function(x){return((window.OPT||{})[window.LANG]||{})[x]||x}).join(L0.und||" und "):L0.passt||"Passt zu deinen Scheinen"}});
  /* Eigenwerbung PS immer sichtbar nach der ersten Kartenreihe, übrige Werbung nach je 6 Stellen */
  var ps=ads.filter(function(a){return a.classList.contains("ps")})[0],rest=ads.filter(function(a){return a!==ps}),sp=getComputedStyle(list).gridTemplateColumns.split(" ").length;
  var setz=function(a,pos,weg){var n=r[Math.min(pos,r.length)-1];a.hidden=!n||weg;a.style.display=a.hidden?"none":"";if(n)n.parentNode.insertBefore(a,n.nextSibling)};
  rest.forEach(function(a,k){setz(a,ERST*(k+1),k>0&&(!alle||r.length<=ERST*k))});if(ps)setz(ps,sp===2?4:3,false);
  more.hidden=alle||r.length<=ERST;more.style.display=more.hidden?"none":"";more.textContent=(L0.all||"Alle {n} Stellen zeigen").replace("{n}",r.length);
  if(!more.hidden)list.insertBefore(more,r[ERST-1].nextSibling);
  if(r.length)leer.remove();else list.appendChild(leer);
  $$("#suche [data-n]").forEach(function(i){i.textContent=cards.filter(function(c){return passt(c,true)&&heimOk(c,i.dataset.n)}).length});
  /* Drei Schilder im Film: ist der Ort bekannt, steht dort die Entfernung zur nächsten passenden Stelle statt der Anzahl */
  $$("#heim [data-h]").forEach(function(b){var s=b.querySelector("small"),T=window.FJ_ORT_T,d=null;if(!s)return;if(!s._v)s._v=s.innerHTML;
   if(window.FJ_ORT)cards.forEach(function(c){var n=heimOk(c,b.dataset.h)?window.FJ_NAH(c):null;if(n&&(!d||n.d<d.d))d=n});
   if(d)s.textContent=d.km<5?T.nah:T.luft.split("{km} km")[0]+d.km+" km";else if(s.innerHTML!==s._v)s.innerHTML=s._v});
  var hc=$("#hits");hc&&(hc.textContent=r.length);suchleiste();window.FJ_ORT_NEU&&window.FJ_ORT_NEU()};
 window.FJ_PASST=function(c){return passt(c)};
 document.addEventListener("ort",function(e){if(e.detail.typ==="tippt")return;if(window.FJ_ORT!==ortAlt){ortAlt=window.FJ_ORT;alle=false}render()});
 var such=function(){return{cat:st.cat,lic:st.lic,heim:st.heim,lohn:st.lohn,q:st.q}},aktiv=function(){return!!(st.cat||st.lic.length||st.heim||st.lohn||st.q)};
 var gem=$("#sbar")?LS.get("fj-suche",null):null,info="";
 var suchleiste=function(){var b=$("#sbar");if(!b)return;var s=$("#ssave"),gleich=gem&&JSON.stringify(gem.f)===JSON.stringify(such());
  b.hidden=!aktiv()&&!gem;s.textContent=gleich?_t("Suche löschen"):_t("Suche merken");
  $("#smsg").textContent=gleich?(info||_t("Suche gemerkt. Beim nächsten Besuch zeigen wir dir hier, was neu dazugekommen ist.")):_t("Diese Suche merken und beim nächsten Besuch nur sehen, was neu ist – ohne Konto.")};
 var druecken=function(sel,f){$$(sel).forEach(function(x){x.setAttribute("aria-pressed",!!f(x))})};
 var zeigen=function(){druecken("#cat button",function(x){return x.dataset.c===st.cat});druecken("#suche [data-h]",function(x){return x.dataset.h===st.heim});druecken("#licChips .chip",function(x){return st.lic.indexOf(x.dataset.lic)>-1});
  $("#lohn")&&($("#lohn").checked=st.lohn);$("#q")&&($("#q").value=st.q);$$('#apply input[name="Fuehrerschein"]').forEach(function(i){if(st.lic.indexOf(i.value)>-1)i.checked=true})};
 $$("#cat button").forEach(function(b){b.addEventListener("click",function(){st.cat=b.dataset.c;alle=false;zeigen();render()})});
 $$("[data-h]").forEach(function(b){b.addEventListener("click",function(){if("los"in b.dataset)st={cat:"",lic:[],heim:"",lohn:false,q:""};st.heim=b.dataset.h;alle=false;zeigen();render()})});
 var fil=$("#fil");fil&&innerWidth<900&&(fil.open=false);
 $("#lohn")&&$("#lohn").addEventListener("change",function(e){st.lohn=e.target.checked;render()});
 $("#q")&&$("#q").addEventListener("input",function(e){st.q=e.target.value.trim().toLowerCase();render()});
 $$("#licChips .chip").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.lic,on=st.lic.indexOf(k)<0;st.lic=on?st.lic.concat(k):st.lic.filter(function(x){return x!==k});b.setAttribute("aria-pressed",on);
  $$('#apply input[name="Fuehrerschein"]').forEach(function(i){if(i.value===k)i.checked=on});render()})});
 $("#ssave")&&$("#ssave").addEventListener("click",function(){info="";if(gem&&JSON.stringify(gem.f)===JSON.stringify(such())){gem=null;LS.set("fj-suche",null);st={cat:"",lic:[],heim:"",lohn:false,q:""};zeigen()}
  else{gem={f:such(),ids:cards.map(function(c){return c.dataset.id}),am:new Date().toISOString().slice(0,10)};if(!LS.set("fj-suche",gem)){gem=null;$("#smsg").textContent=_t("Dein Browser lässt das Speichern gerade nicht zu.");return}}render()});
 if(gem&&gem.f&&gem.f.lic){for(var gk in st)if(gk in gem.f)st[gk]=gem.f[gk];zeigen();
  var neu=cards.filter(function(c){return gem.ids.indexOf(c.dataset.id)<0&&passt(c)}),am=gem.am.split("-").reverse().slice(0,2).join(".")+".";
  neu.slice().reverse().forEach(function(c){var t=document.createElement("span");t.className="neu";t.textContent=_t("Neu für dich");c.appendChild(t);cards.splice(cards.indexOf(c),1);cards.unshift(c);list.insertBefore(c,list.firstChild)});
  info=(!neu.length?_t("Willkommen zurück. Seit {am} ist für deine Suche nichts Neues dazugekommen."):neu.length===1?_t("Willkommen zurück. Eine neue Stelle für deine Suche seit {am}"):_t("Willkommen zurück. {n} neue Stellen für deine Suche seit {am}")).replace("{n}",neu.length).replace("{am}",am);
  gem.ids=cards.map(function(c){return c.dataset.id});gem.am=new Date().toISOString().slice(0,10);LS.set("fj-suche",gem)}else gem=null;
 render();
}

/* Merken, Vergleichen, Teilen (Merkliste liegt nur im Browser des Fahrers) */
(function(){var L=window.LBL||{},J={};(window.JOBS||[]).forEach(function(j){if(!j.online_bis||new Date(j.online_bis+"T23:59:59")>=new Date())J[j.id]=j});if(!$("[data-save]"))return;
 var ids=LS.get("fj-merk",[]).filter(function(i){return J[i]}),bar=null,dlg=null,stb=window.STB!=null?window.STB:window.JOBBASE||"";
 function url(id){return new URL(stb+"stellen/"+id+".html",location.href).href.split("?")[0]}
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
   row("",function(j){return'<a class="btn y" href="'+stb+"stellen/"+esc(j.id)+'.html">'+esc(L.go)+'</a><button type="button" class="rm" data-rm="'+esc(j.id)+'">'+esc(L.rm)+"</button>"})+"</tbody></table></div>"+(ids.length>3?'<p class="note">'+esc(L.max)+"</p>":"");
  if(!dlg.open)dlg.showModal()}
 document.addEventListener("click",function(e){var s=e.target.closest("[data-save]"),t=e.target.closest("[data-share]");if(s){e.preventDefault();toggle(s.dataset.save)}
  if(t){e.preventDefault();var j=J[t.dataset.share];if(!j)return;var txt=j.titel+"\n"+j.ort+"\n"+j.lohn,u=url(j.id);
   if(navigator.share)navigator.share({title:j.titel,text:txt,url:u}).catch(function(){});else window.open("https://wa.me/?text="+encodeURIComponent(txt+"\n"+u),"_blank","noopener")}});
 sync()})();

/* Danke-Seite in der Sprache des Formulars */
var DANKE=function(l){return(window.JOBBASE||"")+(l==="de"?"":l+"/")+"danke-fahrer.html"};
/* Fahrer-Bewerbung */
var ap=$("#apply");
if(ap){
 var I=window.I18N||{},DE=I.de||{};
 var fwz=null;function wahl(l){var O=(window.OPT||{})[l]||{},dn=null;try{dn=l==="de"?null:new Intl.DisplayNames(l==="bs"?["bs","hr"]:[l],{type:"region"})}catch(e){}
  $$("[data-o]",ap).forEach(function(e){var k=e.dataset.o,v=l==="de"?k:O[k]||k;e.tagName==="OPTGROUP"?e.label=v:e.textContent=v});
  $$("optgroup",ap).forEach(function(g){var a=$$("option[data-c]",g);a.forEach(function(o){var v=l==="de"?o.value:O[o.value]||"";if(!v&&dn)try{v=dn.of(o.dataset.c)}catch(e){}o.textContent=!v||v===o.dataset.c?o.value:v});a.sort(function(x,y){return x.textContent.localeCompare(y.textContent,l)}).forEach(function(o){g.appendChild(o)})});
  if(fwz){var q=(l!=="de"&&(window.FW||{})[l])||"Ich bewerbe mich bei {ag} und bin einverstanden, dass PS Personalvermittlung meine Bewerbung mit Kontaktdaten und Unterlagen an diesen Arbeitgeber weiterleitet.",t=q.split("{ag}"),bz=document.createElement("b");bz.textContent=fwz.dataset.ag;fwz.textContent=t[0];fwz.appendChild(bz);fwz.appendChild(document.createTextNode(t[1]||""))}}
 $$(".langs button",ap).forEach(function(b){b.addEventListener("click",function(){var l=b.dataset.l;$$(".langs button",ap).forEach(function(x){x.setAttribute("aria-pressed",x===b)});
  $$("[data-t]",ap).forEach(function(e){var k=e.dataset.t;e.textContent=(l==="de"?DE[k]:(I[l]&&I[l][k]))||DE[k]});ap.Sprache.value=l.toUpperCase();wahl(l)})});
 if(LG!=="de"){var lb=$('.langs button[data-l="'+LG+'"]',ap);lb&&lb.click()}
 if(Q.get("job")){var jj=(window.JOBS||[]).filter(function(j){return j.id===Q.get("job")})[0];if(jj){ap.Job.value=(jj.titel_de||jj.titel)+" – "+(jj.ort_de||jj.ort)+" [ID "+jj.id+"]";
  if(jj.paket&&jj.paket!=="ps"){var fw=document.createElement("label");fw.className="cons";fw.innerHTML='<input type="checkbox" name="Weiterleitung" value="JA" required><span></span>';fwz=fw.querySelector("span");fwz.dataset.ag=jj.arbeitgeber;wahl(ap.Sprache.value.toLowerCase());var cn=ap.querySelector('input[name="Einwilligung"]').closest("label");cn.parentNode.insertBefore(fw,cn);
   var h=document.createElement("input");h.type="hidden";h.name="Arbeitgeber_Job";h.value=jj.id;ap.appendChild(h)}}}
 var ok=["anderes",""];function geo(){var bad=ap.Wohnland.value==="anderes"&&ap.Staatsangehoerigkeit.value==="anderes";$("#geo").hidden=!bad;return!bad}
 ap.Wohnland.addEventListener("change",geo);ap.Staatsangehoerigkeit.addEventListener("change",geo);
 ap.addEventListener("submit",function(e){
  if(ap._honey.value){e.preventDefault();return}
  if(!ap.checkValidity()||!geo()){e.preventDefault();ap.reportValidity();return}
  var fs=$$('input[name="Fuehrerschein"]:checked',ap).map(function(i){return i.value}).join(", ")||"ohne Angabe";
  ap._subject.value="Neue Bewerbung (Fahrerjobs): "+ap.Name.value.trim()+" – "+fs+" ("+ap.Wohnland.value+")"+(ap.Arbeitgeber_Job?" [Job "+ap.Arbeitgeber_Job.value+"]":"");
  ap._next.value=new URL(DANKE((ap.Sprache.value||"DE").toLowerCase()),location.href).href});
}
/* Danke-Seite: Unterlagen per WhatsApp nachreichen, wenn die Anhänge nicht ankamen */
if(/(danke-(fahrer|arbeitgeber)|werben)\.html$/.test(location.pathname)&&Q.get("docs")==="wa"){(function(){var D={sie:[_t("Ihre Angaben sind angekommen, aber Ihr Logo konnten wir leider nicht empfangen. Bitte senden Sie es uns kurz per WhatsApp oder an info@ps-personalvermittlung.de."),_t("Logo per WhatsApp senden"),"Guten Tag, hier ist unser Logo für die Anzeige bei Fahrerjobs direkt."],
  de:["Deine Bewerbung ist da, aber deine Unterlagen (Lebenslauf, Führerschein) konnten wir leider nicht empfangen. Schick sie uns bitte kurz per WhatsApp.","Unterlagen per WhatsApp senden","Hallo, hier sind meine Unterlagen zur Bewerbung bei Fahrerjobs direkt."],
  en:["We received your application, but unfortunately not your documents (CV, driving licence). Please send them to us via WhatsApp.","Send documents via WhatsApp","Hello, here are my documents for my application at Fahrerjobs direkt."],
  pl:["Twoje zgłoszenie dotarło, ale niestety nie otrzymaliśmy dokumentów (CV, prawo jazdy). Wyślij je nam proszę przez WhatsApp.","Wyślij dokumenty przez WhatsApp","Dzień dobry, przesyłam moje dokumenty do zgłoszenia w Fahrerjobs direkt."],
  ro:["Am primit candidatura ta, dar din păcate nu și documentele (CV, permis). Te rugăm să ni le trimiți pe WhatsApp.","Trimite documentele pe WhatsApp","Bună ziua, vă trimit documentele pentru candidatura mea la Fahrerjobs direkt."],
  sq:["Aplikimi yt arriti, por fatkeqësisht dokumentet (CV, patenta) nuk na arritën. Të lutem na i dërgo në WhatsApp.","Dërgo dokumentet në WhatsApp","Përshëndetje, ja dokumentet e mia për aplikimin në Fahrerjobs direkt."],
  bs:["Tvoja prijava je stigla, ali nažalost nismo primili tvoje dokumente (biografija, vozačka dozvola). Molimo pošalji nam ih preko WhatsAppa.","Pošalji dokumente preko WhatsAppa","Pozdrav, šaljem svoje dokumente za prijavu na Fahrerjobs direkt."]};
 var t=/danke-fahrer/.test(location.pathname)?D[LG]||D.de:D.sie,ld=$("#pbox")||$("main .lead")||$(".lead");if(!ld)return;
 var p=document.createElement("p");p.className="lead";p.textContent=t[0];
 var a=document.createElement("a");a.className="btn y";a.target="_blank";a.rel="noopener";a.href="https://wa.me/491739505568?text="+encodeURIComponent(t[2]);a.textContent=t[1];
 var w=document.createElement("p");w.style.marginTop="18px";w.appendChild(a);ld.parentNode.insertBefore(p,ld.nextSibling);p.parentNode.insertBefore(w,p.nextSibling)})()}

/* Fahrer empfehlen */
var em=$("#empf");
if(em){if(Q.get("gesendet")){em.hidden=true;var eo=$("#empfOk");eo.hidden=false;eo.focus({preventScroll:true})}
em.addEventListener("submit",function(e){if(em._honey.value){e.preventDefault();return}
 em._subject.value="Fahrer-Empfehlung: "+em.Empfohlener_Fahrer.value.trim()+" – empfohlen von "+em.Name.value.trim();
 em._next.value=new URL("empfehlen.html?gesendet=1"+(window.FJ_UTM?"&"+window.FJ_UTM:"")+"#empfehlen",location.href).href},true)}
/* Anfrage Direktvermittlung */
var bd=$("#bedarf");
if(bd)bd.addEventListener("submit",function(e){if(bd._honey.value){e.preventDefault();return}
 bd._subject.value="Fahrer-Anfrage (Direktvermittlung): "+bd.Firma.value.trim()+" – "+bd.Anzahl_Fahrer.value+" Fahrer, "+bd.Einsatzort.value.trim();
 bd._next.value=new URL("danke-arbeitgeber.html?paket=vermittlung",location.href).href},true);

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
 var sb=po.querySelector('button[type="submit"]'),sbt=sb&&sb.textContent;function gb(){if(sb)sb.textContent=po.Paket.value==="gratis"?_t("Gratis-Anzeige absenden"):sbt}
 po.Paket.addEventListener("change",gb);gb();
 /* Live-Vorschau: Die Anzeige entsteht beim Ausfüllen als Stellenkarte, mit Fakten-Check */
 (function(){var pv=$("#pv");if(!pv)return;var mm=matchMedia("(max-width:900px)"),home=pv.parentNode,agb=po.querySelector('input[name="AGB"]').closest("label");
  function platz(){mm.matches?po.insertBefore(pv,agb):home.appendChild(pv)}mm.addEventListener&&mm.addEventListener("change",platz);platz();
  function set(k,v,leer){var e=pv.querySelector('[data-v="'+k+'"]');e.textContent=v||leer;e.classList.toggle("leer",!v)}
  function eur(x,st){return(+x).toLocaleString("de-DE",st&&x%1?{minimumFractionDigits:2}:{})}
  function upd(){pv.hidden=$("#stelle").hidden;var g=function(n){return(po[n]&&po[n].value||"").trim()},w=function(n){var e=po[n],o=e.selectedOptions&&e.selectedOptions[0];return e.value&&o?o.textContent.trim():""},lic=$$('#stelle input[name="Fuehrerschein"]:checked').map(function(i){return i.value}),std=g("Lohn_Einheit")==="Stunde",v=g("Lohn_von"),b=g("Lohn_bis");
   set("ort",g("Einsatzort"),_t("Ihr Einsatzort"));set("firma",g("Firma"),_t("Ihre Firma"));set("titel",g("Stellentitel"),_t("Ihr Stellentitel"));
   set("lohn",v?eur(v,std)+(b&&+b>+v?"–"+eur(b,std):"")+" €":"",_t("Lohn fehlt noch"));set("einh",v?std?_t("brutto pro Stunde"):_t("brutto im Monat"):"","");
   var fn=_t("fehlt noch");set("heim",w("Heimkehr").replace(/ \(.*\)$/,""),fn);set("tour",w("Tour"),fn);set("lic",$$('#stelle input[name="Fuehrerschein"]:checked').map(function(i){return i.parentNode.textContent.trim()}).join(" + "),fn);set("veh",g("Fahrzeug"),fn);
   var c=[[_t("Einsatzort"),g("Einsatzort")],[_t("Lohn"),v],[_t("Heimkehr"),g("Heimkehr")],[_t("Führerschein"),lic.length],[_t("Fahrzeug"),g("Fahrzeug")],[_t("Antwort in 48 Stunden (freiwillig)"),po.Antwortgarantie&&po.Antwortgarantie.checked,1]],n=c.filter(function(x){return x[1]}).length;
   $("#pvn").textContent=_t("Fakten-Check: {n} von {m}").replace("{n}",n).replace("{m}",c.length);$("#pvl").innerHTML=c.map(function(x){return'<li class="'+(x[1]?"ok":"")+'">'+(x[1]?"✓ ":"○ ")+esc(x[0])+(x[1]||x[2]?"":" · "+esc(fn))+"</li>"}).join("")}
  po.addEventListener("input",upd);po.addEventListener("change",upd);upd()})();
}

/* Danke Arbeitgeber: Zahlung */
var pb=$("#pbox");
if(pb){var k=Q.get("paket")||"",P=(window.PREISE||{})[k],L=(window.PAY||{})[k];
 if(k==="vermittlung"){$("h1").textContent=_t("Danke! Ihre Anfrage ist da.");var vy=$("main .eye");vy&&(vy.textContent=_t("Direktvermittlung"));pb.hidden=true;var vn=pb.nextElementSibling;vn&&(vn.textContent=_t("Fragen:")+" +49 173 9505568 · info@ps-personalvermittlung.de");
  $("#pmsg").textContent=_t("Wir melden uns in der Regel innerhalb eines Werktags bei Ihnen. Heute kostet Sie das nichts. Das Honorar fällt erst an, wenn ein Fahrer bei Ihnen anfängt.");var va=$("main .psa");va&&(va.closest("section").hidden=true)}
 else if(k==="gratis"){var h=$("h1");h&&(h.textContent=_t("Danke! Gratis-Anzeige ist da."));var ey=$("main .eye");ey&&(ey.textContent=_t("Gründer-Aktion"));var nt=pb.nextElementSibling;nt&&nt.classList.contains("note")&&(nt.textContent=_t("Es entstehen keine Kosten und kein Abo.")+" "+_t("Fragen:")+" +49 173 9505568 · info@ps-personalvermittlung.de");$("#pmsg").textContent=_t("Ihre Gratis-Anzeige aus der Gründer-Aktion ist bei uns angekommen. Es fällt keine Zahlung an. Wir prüfen die Anzeige und schalten sie in der Regel am selben Werktag frei – den Link bekommen Sie per E-Mail. Sind alle Gratis-Plätze schon vergeben, melden wir uns vorher bei Ihnen.")}
 else if(P&&L){pb.innerHTML='<a class="btn y" href="'+L+'">'+esc(_t("{name} jetzt bezahlen – {preis} €").replace("{name}",P.name).replace("{preis}",P.preis))+'</a>'}
 else{$("#pmsg").textContent=_t("Ihre Anzeige ist bei uns angekommen. Sie erhalten den Zahlungslink in Kürze per E-Mail – die Freischaltung erfolgt nach Zahlungseingang.")}}

/* Reflexfolie: Auf dem PC folgt das Licht der Maus, am Handy leuchten Schilder beim Scrollen auf (style.css) */
(function(){if(!matchMedia("(hover:hover)").matches)return;var an=null;
 document.addEventListener("pointermove",function(e){var t=e.target.closest&&(e.target.closest(".sign")||(e.target.closest(".jc")||document.createElement("i")).querySelector(".sign"));
  if(an&&an!==t)an.classList.remove("an");an=t||null;if(!t)return;var r=t.getBoundingClientRect();t.style.setProperty("--mx",((e.clientX-r.left)/r.width*100).toFixed(1)+"%");t.style.setProperty("--my",((e.clientY-r.top)/r.height*100).toFixed(1)+"%");t.classList.add("an")},{passive:true});
 var pc=$("#pcard"),pb=pc&&pc.closest(".prof");pb&&pb.addEventListener("pointermove",function(e){var r=pb.getBoundingClientRect();pc.style.setProperty("--ry",((e.clientX-r.left)/r.width*16-11).toFixed(1)+"deg");pc.style.setProperty("--rx",(6-(e.clientY-r.top)/r.height*10).toFixed(1)+"deg")},{passive:true})})();

/* Kurze Filmszenen: laden erst kurz bevor man hinkommt. „vorbei“ läuft einmal und bleibt auf dem letzten Bild stehen,
   „heim“ läuft weiter, solange man hinsieht. Ohne Film (Datensparen, langsames Netz, reduzierte Bewegung) bleibt das Bild. */
(function(){var S=$$(".szene"),N=navigator.connection||{};if(!S.length||!window.IntersectionObserver||matchMedia("(prefers-reduced-motion: reduce)").matches||N.saveData||/(^|-)2g|^3g$/.test(N.effectiveType||""))return;
 S.forEach(function(s){var v=$("video",s),kn=$(".vbtn",s),da=false,halt=false;
  function hol(){if(da)return;da=true;v.src=matchMedia("(max-aspect-ratio:1/1)").matches?v.dataset.hoch:v.dataset.quer;v.preload="auto";v.load()}
  new IntersectionObserver(function(e){e[e.length-1].isIntersecting&&hol()},{rootMargin:"140% 0px"}).observe(s);
  new IntersectionObserver(function(e){var x=e[e.length-1];if(x.isIntersecting&&x.intersectionRatio>=(v.loop?.05:.5)){hol();if(v.paused&&!v.ended&&!halt){var p=v.play();p&&p.catch(function(){})}}else if(!x.isIntersecting){v.pause();if(!v.loop&&v.readyState){v.currentTime=0;s.classList.remove("an")}halt=false}},{threshold:[0,.05,.5]}).observe(s);
  function bild(){kn.classList.toggle("an",halt);kn.title=halt?kn.dataset.an:kn.dataset.aus;kn.setAttribute("aria-label",kn.title)}
  v.addEventListener("playing",function(){s.classList.add("an");kn.hidden=false;bild()});v.addEventListener("ended",function(){kn.hidden=true});
  kn.addEventListener("click",function(){halt=!v.paused;halt?v.pause():v.play();bild()})})})();

/* Große Hintergrundbilder erst laden, wenn sie in die Nähe kommen */
$$(".ausgang").forEach(function(el){if(!window.IntersectionObserver){el.classList.add("nah");return}var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){el.classList.add("nah");o.disconnect()}},{rootMargin:"120% 0px"});o.observe(el)});

/* WhatsApp-Knopf verdeckt am Handy keine Formularfelder */
(function(){var F=$$("form.f"),an=[];if(!F.length||!window.IntersectionObserver)return;var o=new IntersectionObserver(function(es){es.forEach(function(e){an=an.filter(function(x){return x!==e.target});if(e.isIntersecting)an.push(e.target)});document.body.classList.toggle("imform",an.length>0)},{rootMargin:"-45% 0px -8% 0px"});F.forEach(function(f){o.observe(f)})})();

/* Schild-Übergang: Das angetippte Ortsschild wandert mit auf die Stellenseite (Browser ohne View Transitions wechseln normal) */
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(".jc h3 a");if(!a||e.defaultPrevented)return;$$(".sign").forEach(function(x){x.style.viewTransitionName="none"});a.closest(".jc").querySelector(".sign").style.viewTransitionName="schild"},true);

/* Tachoscheibe: Mit jeder Angabe im Bewerbungsformular fährt der Schreiber ein Stück weiter. Nur Anzeige, nichts wird übertragen. */
(function(){var T=$("#tacho"),f=$("#apply");if(!T||!f)return;var N="http://www.w3.org/2000/svg",C=220;
 function pt(h,r){var a=(h/24*360-90)*Math.PI/180;return(C+r*Math.cos(a)).toFixed(1)+" "+(C+r*Math.sin(a)).toFixed(1)}
 var i,g="",z="";for(i=0;i<288;i++){var h=i/12,l=i%12===0?14:i%6===0?9:5;g+="M"+pt(h,206)+"L"+pt(h,206-l)}
 for(i=0;i<24;i++){var p=pt(i,183).split(" "),q=pt(i,104).split(" ");z+='<text x="'+p[0]+'" y="'+(+p[1]+4.5)+'" font-size="13" font-weight="700">'+(i||24)+'</text><text x="'+q[0]+'" y="'+(+q[1]+3)+'" font-size="8.5">'+(i||24)+"</text>"}
 var rg="";for(i=0;i<6;i++)rg+='<circle cx="220" cy="220" r="'+(116+i*11)+'"/>';
 /* Fahrtverlauf: Uhrzeit und Tempo eines Beispieltags mit Pausen */
 var K=[6,0,6.05,45,6.2,82,7.1,84,7.15,60,7.2,83,8.4,85,8.45,30,8.6,0,9.35,0,9.4,50,9.55,84,10.8,86,10.85,55,10.95,84,11.9,83,12,20,12.05,0,12.8,0,12.85,40,13,82,14.2,85,14.25,70,14.3,84,15.3,82,15.4,35,15.5,50,15.6,15,15.7,0],d="";
 for(i=0;i<K.length-2;i+=2){var n=Math.max(1,Math.round((K[i+2]-K[i])*14));for(var j=0;j<n;j++){var u=j/n,v=K[i+1]+(K[i+3]-K[i+1])*u;if(v>70)v+=Math.sin(i*9+j*2.3)*2.4;d+=(d?"L":"M")+pt(K[i]+(K[i+2]-K[i])*u,116+v*.55)}}
 function svg(klein){return'<svg viewBox="0 0 440 440" xmlns="'+N+'"><circle cx="220" cy="220" r="214" fill="#FBFBF6" stroke="#B9C2CB" stroke-width="2"/><g fill="none" stroke="#5E7A6B" stroke-width=".8" opacity=".75">'+rg+'<circle cx="220" cy="220" r="96"/></g><path d="'+g+'" stroke="#2F5A46" stroke-width="1" fill="none"/>'+(klein?"":'<g fill="#23412F" text-anchor="middle">'+z+'</g><g fill="#23412F" font-size="9"><text x="220" y="163" text-anchor="middle" font-size="10" font-weight="700">'+esc(_t("FAHRER"))+'</text><path d="M160 186h120M150 262h140M166 288h108" stroke="#23412F" stroke-width=".8"/><text x="150" y="273">'+esc(_t("Klasse"))+'</text><text x="166" y="299">'+esc(_t("Datum"))+'</text></g><g fill="#1D3E8F" text-anchor="middle" style="font-family:\'Bradley Hand\',\'Segoe Print\',\'Ink Free\',cursive"><text class="tn" x="220" y="182" font-size="17"></text><text class="tk" x="226" y="258" font-size="15"></text><text x="226" y="284" font-size="14">'+new Date().toLocaleDateString("de-DE")+"</text></g>")+'<path d="M220 198a22 22 0 1 0 .1 0M213 200q7-15 14 0" fill="#E9F2FA" stroke="#9AA6B1" stroke-width="1.4"/><path class="sp" pathLength="1" d="'+d+'"'+(klein?' style="stroke-width:7"':"")+"/></svg>"}
 T.innerHTML=svg();var M=document.createElement("div");M.className="tmini";M.setAttribute("aria-hidden","true");M.innerHTML=svg(1)+"<span></span>";f.insertBefore(M,f.firstChild);
 var F=["Name","Telefon","Fuehrerschein","Erfahrung","Deutsch","Wohnland","Staatsangehoerigkeit","Wunsch"];
 function neu(){var kl=$$('input[name="Fuehrerschein"]:checked',f).map(function(x){return x.value}),n=F.filter(function(k){return k==="Fuehrerschein"?kl.length:(f[k].value||"").trim()}).length;
  $$(".sp",document).forEach(function(x){x.style.strokeDashoffset=1-n/F.length});var a=f.Name.value.trim();$(".tn",T).textContent=a.length>17?a.slice(0,16)+"…":a;var ks=kl.slice(0,4).join(", ");$(".tk",T).textContent=ks.length>21?ks.slice(0,20)+"…":ks;$("span",M).textContent=n+" / "+F.length}
 f.addEventListener("input",neu);f.addEventListener("change",neu);neu();addEventListener("pageshow",neu)})();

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

/* Start: Scroll-Film (film/kino.js). Wer scrollt, fährt die Kamera. Im Datensparmodus, bei langsamem Netz oder reduzierter Bewegung
   stehen Schriftzug und Schlussbild einfach untereinander, dann wird nichts vom Film geladen. */
(function(){var K=$("#start");if(!K)return;var NC=navigator.connection||{},ti=$(".ktitel",K);
 function im(){document.body.classList.toggle("inhero",scrollY<K.offsetHeight-140);if(!K.classList.contains("film"))document.body.classList.toggle("imfilm",scrollY>ti.offsetHeight-60)}addEventListener("scroll",im,{passive:true});im();
 if(!window.Path2D||!window.IntersectionObserver)return;
 /* „3g“ ist nur eine Schätzung des Browsers und kein Grund, den Film wegzulassen. In den übrigen Fällen gibt es einen Startknopf. */
 if(matchMedia("(prefers-reduced-motion: reduce)").matches||NC.saveData||/(^|-)2g$/.test(NC.effectiveType||"")){
  var kf=document.createElement("button"),kl=(document.documentElement.lang||"de").slice(0,2);kf.type="button";kf.className="btn k filmstart";
  kf.textContent="▶ "+({de:"Film starten",en:"Play film",pl:"Odtwórz film",ro:"Pornește filmul",sq:"Nis filmin",bs:"Pokreni film"}[kl]||"Film starten")+" (ca. 4 MB)";
  kf.style.cssText="margin-top:10px;background:transparent;color:inherit;box-shadow:inset 0 0 0 2px currentColor";kf.addEventListener("click",function(){var a=$(".ku a",K);a&&a.focus({preventScroll:true});kf.remove();scrollTo({top:0,behavior:"instant"});film(function(){K.classList.remove("film");ort.appendChild(kf)},fahrt)});var ort=$(".ku",K)||ti;ort.appendChild(kf);return}
 film();
 /* nach „Film starten“ von selbst losfahren, bis der Lkw zu sehen ist; jede Berührung übernimmt das Steuer */
 function fahrt(){var t0=0,ab=false,ev=["touchstart","wheel","keydown","pointerdown"];function stop(){ab=true;ev.forEach(function(e){removeEventListener(e,stop)})}
  setTimeout(function(){ev.forEach(function(e){addEventListener(e,stop,{passive:true})});requestAnimationFrame(function f(t){if(ab)return;t0=t0||t;var x=Math.min(1,(t-t0)/5000);scrollTo({top:1.75*innerHeight*x*x*(3-2*x),behavior:"instant"});x<1?requestAnimationFrame(f):stop()})},700)}
 function film(fehler,bereit){
 K.classList.add("film");document.body.classList.remove("imfilm");im();
 var s=document.createElement("script"),v=(document.querySelector('script[src*="app.js"]')||{}).src||"";s.src=(K.dataset.base||"")+"film/kino.js"+(v.split("?")[1]?"?"+v.split("?")[1]:"");s.onerror=fehler||function(){K.classList.remove("film")};if(bereit)s.onload=bereit;document.head.appendChild(s)}})();

/* Kampagnen-Parameter (UTM) bei internen Links und Formularen erhalten – ohne Speicherung auf dem Gerät */
(function(){var Q=new URLSearchParams(location.search),U=new URLSearchParams();["utm_source","utm_medium","utm_campaign","utm_content","utm_term"].forEach(function(k){Q.get(k)&&U.set(k,Q.get(k))});
 var us=U.toString();
 $$("form").forEach(function(f){if(!f.action||f.action.indexOf("formsubmit")<0)return;var h=f.querySelector('input[name="Kampagne"]');if(!us)return;if(!h){h=document.createElement("input");h.type="hidden";h.name="Kampagne";f.appendChild(h)}h.value=decodeURIComponent(us)});
 if(!us)return;window.FJ_UTM=us;
 $$("a[href]").forEach(function(a){var u;try{u=new URL(a.getAttribute("href"),location.href)}catch(e){return}if(u.origin!==location.origin||!/(\.html|\/)$/.test(u.pathname))return;U.forEach(function(v,k){u.searchParams.set(k,v)});a.href=u.pathname+u.search+u.hash});
})();

/* Handy spricht eine andere Sprache als die Seite: kleiner Hinweis auf die passende Fassung. Keine Umleitung, nichts wird übertragen. */
(function(){var W=$$(".ls a[data-lang]"),H=window.HINWEIS;W.forEach(function(a){a.addEventListener("click",function(){LS.set("fj-lang",a.dataset.lang)})});
 if(!H||!W.length||LS.get("fj-lang",null))return;
 var M={en:"en",pl:"pl",ro:"ro",mo:"ro",sq:"sq",bs:"bs",hr:"bs",sr:"bs",sh:"bs"},n=(navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||""]).map(function(x){return String(x).slice(0,2).toLowerCase()}),l=M[n[0]];
 if(!l||l==="en"&&n.indexOf("de")>-1)return;
 var z=W.filter(function(a){return a.dataset.lang===l})[0],b=document.createElement("div");b.className="lhin";b.lang=l;b.innerHTML='<p>'+esc(H[l][0])+'</p><a class="btn y">'+esc(H[l][1])+'</a><button type="button" aria-label="Schließen">×</button>';
 var a=$("a",b);a.href=z.href;a.addEventListener("click",function(){LS.set("fj-lang",l)});$("button",b).addEventListener("click",function(){LS.set("fj-lang","de");b.remove()});document.body.appendChild(b)})();

/* Formulare: verständliche Fehler, Upload-Prüfung, kein doppeltes Absenden */
(function(){var MAXMB=5;
 /* Versand im Hintergrund. Reihenfolge: mit Anhängen -> ohne Anhänge (mit Vermerk) -> WhatsApp mit ausgefüllten Angaben.
    So geht auch bei einer Störung des Formulardienstes keine Anfrage verloren. */
 var TX={DE:["Wird gesendet …","Wird gesendet. Das kann bis zu 4 Minuten dauern – bitte die Seite nicht schließen.","Das Senden hat leider nicht geklappt. Schick uns deine Angaben bitte mit einem Klick per WhatsApp:","Per WhatsApp senden"],
  SIE:[_t("Wird gesendet …"),_t("Wird gesendet. Das kann bis zu 4 Minuten dauern – bitte schließen Sie die Seite nicht."),_t("Das Senden hat leider nicht geklappt. Bitte senden Sie uns Ihre Angaben mit einem Klick per WhatsApp:"),_t("Per WhatsApp senden")],
  EN:["Sending …","Sending. This can take up to 4 minutes – please do not close the page.","Sorry, sending did not work. Please send us your details via WhatsApp with one click:","Send via WhatsApp"],
  PL:["Wysyłanie …","Wysyłanie. Może to potrwać do 4 minut – nie zamykaj strony.","Niestety wysyłanie się nie powiodło. Wyślij nam swoje dane jednym kliknięciem przez WhatsApp:","Wyślij przez WhatsApp"],
  RO:["Se trimite …","Se trimite. Poate dura până la 4 minute – te rugăm să nu închizi pagina.","Din păcate, trimiterea nu a reușit. Trimite-ne datele tale cu un clic pe WhatsApp:","Trimite pe WhatsApp"],
  SQ:["Duke u dërguar …","Duke u dërguar. Mund të zgjasë deri në 4 minuta – të lutem mos e mbyll faqen.","Fatkeqësisht dërgimi nuk funksionoi. Na i dërgo të dhënat me një klik në WhatsApp:","Dërgo në WhatsApp"],
  BS:["Šalje se …","Šalje se. To može potrajati do 4 minute – molimo ne zatvaraj stranicu.","Nažalost, slanje nije uspjelo. Pošalji nam svoje podatke jednim klikom preko WhatsAppa:","Pošalji preko WhatsAppa"]};
 var PR={DE:["Bitte prüfen","Dateien höchstens {n} MB, gern als Handyfoto"],EN:["Please check","files up to {n} MB, a phone photo is fine"],PL:["Sprawdź","pliki do {n} MB, wystarczy zdjęcie z telefonu"],RO:["Te rugăm să verifici","fișiere de max. {n} MB, merge și o poză cu telefonul"],SQ:["Kontrollo","skedarë deri {n} MB, mjafton një foto me telefon"],BS:["Provjeri","fajlovi do {n} MB, može i slika s telefona"]};
 function pr(f){return PR[f.id==="apply"?f.Sprache.value:LG.toUpperCase()]||PR.DE}
 function tx(f,i){var l=f.id==="apply"?f.Sprache.value:f.id==="alarmf"||f.id==="empf"?LG.toUpperCase():"SIE";return(TX[l]||TX.DE)[i]}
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
  f.addEventListener("change",function(e){var i=e.target;if(i.type==="file"){var big=i.files&&i.files[0]&&i.files[0].size>MAXMB*1048576;i.setCustomValidity(big?_t("Datei zu groß (höchstens {n} MB)").replace("{n}",MAXMB):"");i.classList.toggle("bad",!!big)}});
  f.addEventListener("submit",function(e){var pre=e.defaultPrevented;var bad=[];
   $$('input[type="file"]',f).forEach(function(i){i.setCustomValidity(i.files&&i.files[0]&&i.files[0].size>MAXMB*1048576?_t("Datei zu groß (höchstens {n} MB)").replace("{n}",MAXMB):"")});
   $$("input,select,textarea",f).forEach(function(i){if(i.type!=="hidden"&&i.name&&i.name[0]!=="_"&&!i.checkValidity()){i.classList.add("bad");bad.push(i)}});
   if(bad.length){e.preventDefault();var lab=function(i){var l=i.closest("label");return l?(l.querySelector("span")||l).textContent.replace(/\s+/g," ").replace("*","").trim().slice(0,60):i.name};
    er.textContent=pr(f)[0]+": "+bad.slice(0,4).map(lab).join(", ")+(bad.some(function(i){return i.type==="file"})?" ("+pr(f)[1].replace("{n}",MAXMB)+")":"")+".";er.hidden=false;bad[0].focus();return}
   er.hidden=true;if(pre)return;if(f.dataset.sent){e.preventDefault();return}
   f.dataset.sent="1";if(btn){btn.disabled=true;btn.dataset.lbl=btn.textContent;btn.textContent=tx(f,0)}
   if(window.fetch&&window.AbortController&&window.FormData&&FormData.prototype.delete&&f.action.indexOf("formsubmit.co/")>0){e.preventDefault();send(f,btn,er)}});
 });
 addEventListener("pageshow",function(){$$("form.f").forEach(function(f){delete f.dataset.sent;var b=f.querySelector('button[type="submit"]');if(b&&b.dataset.lbl){b.disabled=false;b.textContent=b.dataset.lbl}})});
 var al=$("#alarmf");if(al){al.addEventListener("submit",function(e){if(al._honey.value){e.preventDefault();return}al._next.value=new URL(DANKE(LG)+"?alarm=1"+(window.FJ_UTM?"&"+window.FJ_UTM:""),location.href).href},true)}
})();

/* Cookie-Einstellungen / Einwilligung: Tracking (TikTok-Pixel, Google Ads) startet nur nach Zustimmung.
   Google Ads läuft nur auf Arbeitgeber-Seiten (kein Tracking der Fahrer). Der Hinweis erscheint seit 28.12.2026 auf jeder Seite, die Auswahl gilt überall. */
(function(){var PX=window.FJ_TIKTOK||"",AG=/(^|\/)(arbeitgeber|danke-arbeitgeber|zahlung)\.html$/.test(location.pathname),GA=AG&&window.FJ_GADS||"",GC=window.FJ_GADS_CONV||"",K="fj-consent";function get(){try{return JSON.parse(localStorage.getItem(K)||"null")}catch(e){return null}}function set(m){try{localStorage.setItem(K,JSON.stringify({v:1,marketing:!!m,ts:new Date().toISOString()}))}catch(e){}}
 function gads(){if(!GA||window.gtag)return;window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments)};gtag("consent","default",{ad_storage:"granted",ad_user_data:"granted",ad_personalization:"denied",analytics_storage:"denied"});var s=document.createElement("script");s.async=!0;s.src="https://www.googletagmanager.com/gtag/js?id="+GA;document.head.appendChild(s);gtag("js",new Date());gtag("config",GA);if(GC&&/danke-arbeitgeber/.test(location.pathname))gtag("event","conversion",{send_to:GC})}
 function load(){gads();if(!PX||window.ttq)return;!function(w,d,t){w.TiktokAnalyticsObject=t;var ttq=w[t]=w[t]||[];ttq.methods=["page","track","identify","instances","debug","on","off","once","ready","alias","group","enableCookie","disableCookie"];ttq.setAndDefer=function(t,e){t[e]=function(){t.push([e].concat(Array.prototype.slice.call(arguments,0)))}};for(var i=0;i<ttq.methods.length;i++)ttq.setAndDefer(ttq,ttq.methods[i]);ttq.load=function(e){var s=d.createElement("script");s.async=!0;s.src="https://analytics.tiktok.com/i18n/pixel/events.js?sdkid="+e+"&lib="+t;var a=d.getElementsByTagName("script")[0];a.parentNode.insertBefore(s,a)};ttq.load(PX);ttq.page();if(/danke-/.test(location.pathname))ttq.track("SubmitForm")}(window,document,"ttq")}
 var dlg=document.createElement("div");dlg.className="cdlg";dlg.setAttribute("role","dialog");dlg.setAttribute("aria-label",_t("Cookie-Einstellungen"));dlg.hidden=true;
 var GG=window.FJ_GADS||"",ANY=PX||GG,WER=[PX?"TikTok":"",GG?"Google Ads":""].filter(Boolean).join(" + "),CTX=GG&&!GA&&!PX?_t("Fahrer verfolgen wir nicht. Nur auf den Seiten für Arbeitgeber möchten wir messen, ob über unsere Google-Anzeigen Anfragen kommen. Das passiert nur mit deiner Zustimmung. Notwendige Funktionen laufen immer."):GA&&!PX?_t("Wir möchten messen, ob Sie über unsere Google-Anzeige zu uns gekommen sind und ob danach eine Anfrage eingeht. Das passiert nur, wenn Sie zustimmen. Notwendige Funktionen laufen immer."):_t("Wir möchten messen, über welche Werbeanzeige ({wer}) du zu uns kommst. Das passiert nur, wenn du zustimmst. Notwendige Funktionen laufen immer.").replace("{wer}",WER);
 function show(full){var c=get();dlg.innerHTML=ANY?'<div><b>'+_t("Cookies und Tracking")+'</b><p>'+CTX+'</p>'+(full?'<label class="tog"><input type="checkbox" checked disabled> '+_t("Notwendig (immer aktiv)")+'</label><label class="tog"><input type="checkbox" id="cmk"'+(c&&c.marketing?" checked":"")+'> '+_t("Marketing")+' ('+WER+')</label>':'')+'<div class="cb"><button type="button" class="btn y" data-c="all">'+_t("Alle akzeptieren")+'</button><button type="button" class="btn y" data-c="nec">'+_t("Nur notwendige")+'</button>'+(full?'<button type="button" class="btn o" data-c="save">'+_t("Auswahl speichern")+'</button>':'')+'</div><p class="note">'+(full?'':'<button type="button" class="lnk" data-c="set">'+_t("Einstellungen")+'</button>')+'<a href="'+(window.SWP||"")+(window.SEITEN_L&&LG!=="de"?LG+"/":"")+'datenschutz.html">'+_t("Datenschutz")+'</a></p></div>'
  :'<div><b>'+_t("Cookie-Einstellungen")+'</b><p>'+_t("Diese Seite setzt keine Cookies oder Tracking-Dienste für Statistik oder Werbung ein. Es ist daher keine Einwilligung nötig. Auf den Seiten für Arbeitgeber messen wir nach Einwilligung den Erfolg unserer Google-Anzeigen; dort können Sie zustimmen oder ablehnen.")+'</p><div class="cb"><button type="button" class="btn y" data-c="close">'+_t("Verstanden")+'</button></div></div>';dlg.hidden=false;var f=dlg.querySelector("button");f&&f.focus()}
 dlg.addEventListener("click",function(e){var b=e.target.closest("button[data-c]");if(!b)return;var c=b.dataset.c,was=get();if(c==="set"){show(true);return}
  if(c==="all")set(true);else if(c==="nec")set(false);else if(c==="save")set($("#cmk",dlg).checked);dlg.hidden=true;var now=get();if(now&&now.marketing)load();else if(was&&was.marketing)location.reload()});
 document.body.appendChild(dlg);$$("[data-cookie]").forEach(function(b){b.addEventListener("click",function(){show(true)})});
 if(ANY){var c=get();if(!c)show(false);else if(c.marketing)load()}
})();
})();


/* Ortseingabe: Vorschläge aus orte.txt, Auswahl nur auf dem Gerät (sessionStorage). Meldet "ort" auf document. */
(function(){
var felder=[].slice.call(document.querySelectorAll(".ortf"));if(!felder.length)return;
var T=JSON.parse(felder[0].getAttribute("data-t")),URL_=felder[0].getAttribute("data-orte"),LANG=felder[0].getAttribute("data-l"),KEY="fj-ort";
var BL=["Baden-Württemberg","Bayern","Bremen","Hamburg","Hessen","Niedersachsen","Nordrhein-Westfalen","Rheinland-Pfalz","Saarland","Schleswig-Holstein","Brandenburg","Mecklenburg-Vorpommern","Sachsen","Sachsen-Anhalt","Thüringen","Berlin"];
var orte=null,plz=null,laden=null,wahl=null,letztKm;
var land=function(cc){try{return new Intl.DisplayNames([LANG],{type:"region"}).of(cc)}catch(e){return cc}};
var SON={"ß":"ss","ł":"l","đ":"d","ø":"o","æ":"ae","œ":"oe","ı":"i"};
function falt(s){return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[ßłđøæœı]/g,function(c){return SON[c]}).replace(/[\s\-.\/'’(),]+/g," ").trim()}
function uml(s){return s.toLowerCase().replace(/ä/g,"ae").replace(/ö/g,"oe").replace(/ü/g,"ue")}
function lies(txt){
 var t=txt.split("\n#PLZ\n");
 orte=t[0].split("\n").map(function(z){var f=z.split(";"),n=f[0].split("="),de=/^\d/.test(f[3]),k=[];
  n.forEach(function(x){k.push(falt(x));var u=falt(uml(x));if(u!==k[k.length-1])k.push(u)});
  return{n:n[0],a:f[1]/100,b:f[2]/100,c:de?"DE":f[3],r:de?BL[f[3]-1]:"",k:k}});
 var z=0,a=0,b=0;
 plz=t[1].trim().split(";").map(function(x){var f=x.split(",");z+=parseInt(f[0],36);a+=parseInt(f[1],36);b+=parseInt(f[2],36);return{z:("0000"+z).slice(-5),a:a/100,b:b/100,o:f[3]?orte[parseInt(f[3],36)]:null}});
}
function hole(){
 if(!laden)laden=fetch(URL_).then(function(r){if(!r.ok)throw 0;return r.text()}).then(lies).catch(function(e){laden=null;throw e});
 return laden}
function km(a,b,c,d){var R=Math.PI/180,x=Math.sin((c-a)*R/2),y=Math.sin((d-b)*R/2);return 12742*Math.asin(Math.sqrt(x*x+Math.cos(a*R)*Math.cos(c*R)*y*y))}
/* PLZ -> Name des nächsten deutschen Orts; große Orte reichen etwas weiter (Außenbezirke) */
function plzOrt(p){if(p.o)return p.o;var best=null,bd=1e9;
 orte.forEach(function(o,i){if(o.c!=="DE"||Math.abs(o.a-p.a)>.4||Math.abs(o.b-p.b)>.6)return;var d=km(p.a,p.b,o.a,o.b)-(i<60?6:i<400?2:0);if(d<bd){bd=d;best=o}});
 return p.o=best}
function eintrag(o){return{n:o.n,c:o.c,a:o.a,b:o.b,t:o.n,z:o.c==="DE"?o.r:land(o.c),o:o}}
function ausPlz(p){var o=plzOrt(p),n=o?o.n:p.z;return{n:n,c:"DE",a:p.a,b:p.b,t:p.z+" "+n,z:o?o.r:""}}
/* höchstens ein Tippfehler (falscher, fehlender, zusätzlicher oder vertauschter Buchstabe) */
function fast(a,b){var i=0,x=a.length,y=b.length;if(Math.abs(x-y)>1)return false;while(i<x&&i<y&&a[i]===b[i])i++;
 if(x===y)return a.slice(i+1)===b.slice(i+1)||a[i]===b[i+1]&&a[i+1]===b[i]&&a.slice(i+2)===b.slice(i+2);return x<y?a.slice(i)===b.slice(i+1):a.slice(i+1)===b.slice(i)}
function suche(q){
 var zahl=q.match(/^\s*(\d{2,5})(?!\d)/),r=[],i,j;
 if(/^\s*\d/.test(q)){if(!zahl)return r;var gesehen={};
  for(i=0;i<plz.length&&r.length<8;i++)if(plz[i].z.indexOf(zahl[1])===0){var e=ausPlz(plz[i]);if(zahl[1].length===5||!gesehen[e.n]){gesehen[e.n]=1;r.push(e)}}
  return r}
 var s=falt(q);if(s.length<2)return r;
 var st=[[],[],[]];
 for(i=0;i<orte.length&&st[0].length<8;i++){var k=orte[i].k,best=3;
  for(j=0;j<k.length;j++){var p=k[j].indexOf(s);if(p===0)best=Math.min(best,k[j]===s?0:1);else if(p>0)best=Math.min(best,2)}
  if(best<3&&st[best].length<8)st[best].push(orte[i])}
 r=st[0].concat(st[1],st[2]).slice(0,8).map(eintrag);
 if(!r.length&&s.length>3){for(i=0;i<orte.length&&r.length<5;i++)if(orte[i].k.some(function(k){return fast(s,k)})){var e2=eintrag(orte[i]);e2.fast=true;r.push(e2)}}
 var n={};r.forEach(function(e){var k=e.n+"|"+e.z;n[k]=(n[k]||0)+1});
 r.forEach(function(e){if(n[e.n+"|"+e.z]>1&&e.c==="DE"){var p=null,d=1e9;plz.forEach(function(x){var y=km(e.a,e.b,x.a,x.b);if(y<d){d=y;p=x}});if(p){e.z+=", PLZ "+p.z;e.t=p.z+" "+e.n}}});
 return r}
/* Entfernung einer Stellenkarte: nächster Standort, sonst null */
function nahe(card){if(!wahl)return null;var g=card.getAttribute("data-geo");if(!g)return null;var names=(card.getAttribute("data-gn")||"").split(";"),best=null;
 g.split(";").forEach(function(x,i){var f=x.split(","),d=km(wahl.a,wahl.b,+f[0],+f[1]);if(!best||d<best.d)best={d:d,km:Math.round(d),ort:names[i]||""}});return best}
function naechste(alle){var best=null;[].forEach.call(document.querySelectorAll(".jc[data-geo]"),function(c){if(!alle&&window.FJ_PASST&&!window.FJ_PASST(c))return;var n=nahe(c);if(n&&(!best||n.d<best.d))best=n});return best}
function melde(d){document.dispatchEvent(new CustomEvent("ort",{detail:d}))}
function zeile(f,s){f.querySelector(".ortf-m").textContent=s||""}
function status(n){felder.forEach(function(f){var s="",k=f.classList.contains("kompakt");
 if(wahl&&n){if(n.km>100){s=T.fern.replace("{km}",n.km);var o=naechste(true);if(o&&o.km<n.km-20)s+=" "+T.ohnef.replace("{ort}",o.ort).replace("{luft}",o.km<5?T.nah:T.luft.replace("{km}",o.km))}else if(!k)s=n.km<5?n.ort+": "+T.nah:T.treffer.replace("{ort}",n.ort).replace("{km}",n.km)}zeile(f,s)})}
function da(immer){if(!wahl)return;var n=naechste(),k=n?n.km:null;if(!immer&&k===letztKm)return;letztKm=k;status(n);melde({typ:"da",name:wahl.n,land:wahl.c,km:k})}
function fuellen(){felder.forEach(function(f){var i=f.querySelector("input");i.value=wahl?wahl.t:"";f.querySelector(".ortf-x").hidden=!wahl})}
function merke(){try{wahl?sessionStorage.setItem(KEY,JSON.stringify(wahl)):sessionStorage.removeItem(KEY)}catch(e){}}
function setze(e){wahl={n:e.n,c:e.c,a:e.a,b:e.b,t:e.t};window.FJ_ORT=wahl;merke();fuellen();da(true)}
function weg(){var war=wahl;wahl=null;window.FJ_ORT=null;letztKm=undefined;merke();fuellen();status(null);if(war)melde({typ:"weg"})}
felder.forEach(function(f){
 var inp=f.querySelector("input"),ls=f.querySelector(".ortf-ls"),x=f.querySelector(".ortf-x"),go=f.querySelector(".ortf-los"),liste=[],akt=-1,getippt=false;
 function zu(){ls.hidden=true;akt=-1;inp.setAttribute("aria-expanded","false");inp.removeAttribute("aria-activedescendant")}
 function markiere(i){akt=i;[].forEach.call(ls.children,function(li,n){li.setAttribute("aria-selected",n===i)});
  if(i>-1){var li=ls.children[i];inp.setAttribute("aria-activedescendant",li.id);ls.scrollTop=Math.max(0,Math.min(ls.scrollTop,li.offsetTop),li.offsetTop+li.offsetHeight-ls.clientHeight)}else inp.removeAttribute("aria-activedescendant")}
 function platz(){var r=inp.getBoundingClientRect(),h=window.visualViewport?window.visualViewport.height:innerHeight,u=h-r.bottom-12,o=r.top-82,hoch=u<220&&o>u;
  ls.classList.toggle("hoch",hoch);ls.style.maxHeight=Math.max(132,Math.min(hoch?200:360,hoch?o:u))+"px"}
 function zeige(){liste=suche(inp.value);ls.textContent="";
  liste.forEach(function(e,n){var li=document.createElement("li"),b=document.createElement("b"),s=document.createElement("small");li.id=ls.id+"-"+n;li.setAttribute("role","option");li.setAttribute("aria-selected","false");
   b.textContent=/^\d/.test(e.t)?e.t:e.n;s.textContent=e.z;li.appendChild(b);li.appendChild(s);li.addEventListener("click",function(){nimm(e)});ls.appendChild(li)});
  var q=inp.value.trim(),nichts=!liste.length&&q.length>=(/^\d/.test(q)?5:3);zeile(f,nichts?T.kein:liste.length&&liste[0].fast?T.meint+" "+liste.map(function(e){return e.n}).slice(0,3).join(", ")+"?":"");
  if(!liste.length){zu();return}ls.hidden=false;inp.setAttribute("aria-expanded","true");akt=-1;platz();ls.scrollTop=0}
 function nimm(e){getippt=false;zu();setze(e);if(window.matchMedia&&matchMedia("(pointer:coarse)").matches)inp.blur()}
 /* Enter oder Knopf: markierter, sonst bester Treffer */
 function bester(){if(!inp.value.trim()){inp.focus();return}if(!getippt&&wahl){setze(wahl);return}
  hole().then(function(){var i=akt;if(ls.hidden){zeige();i=-1}var e=liste[i>-1?i:0];if(e&&(!/^\s*\d/.test(inp.value)||/^\s*\d{5}/.test(inp.value)||i>-1))nimm(e);else{zu();zeile(f,T.kein)}},function(){})}
 inp.addEventListener("focus",function(){hole().catch(function(){})});
 inp.addEventListener("input",function(){getippt=true;var v=inp.value;x.hidden=!v;if(!v){zu();zeile(f,"");if(wahl){weg();return}}melde({typ:"tippt",text:v});
  if(v)hole().then(function(){if(getippt&&document.activeElement===inp)zeige()},function(){})});
 inp.addEventListener("keydown",function(e){var k=e.key,n=ls.children.length;
  if(k==="ArrowDown"||k==="ArrowUp"){e.preventDefault();if(ls.hidden){if(orte)zeige();return}markiere(k==="ArrowDown"?(akt+1)%n:(akt<=0?n:akt)-1)}
  else if(k==="Enter"){e.preventDefault();bester()}
  else if(k==="Escape"){e.preventDefault();if(!ls.hidden)zu();else if(inp.value){inp.value="";x.hidden=true;zeile(f,"");if(wahl)weg();else melde({typ:"tippt",text:""})}}});
 inp.addEventListener("blur",function(){zu();/* angefangene Änderung verwerfen, gewählter Ort gilt weiter */
  setTimeout(function(){if(wahl&&getippt&&document.activeElement!==inp&&inp.value!==wahl.t&&!f.contains(document.activeElement)){getippt=false;fuellen();da(true)}},150)});
 ls.addEventListener("mousedown",function(e){e.preventDefault()});
 x.addEventListener("click",function(){getippt=false;zu();if(wahl)weg();else{inp.value="";x.hidden=true;zeile(f,"");melde({typ:"tippt",text:""})}inp.focus()});
 if(go){go.addEventListener("mousedown",function(e){e.preventDefault()});go.addEventListener("click",bester)}
});
window.FJ_ORT_T=T;window.FJ_NAH=nahe;window.FJ_ORT_NEU=function(){da(false)};window.FJ_ORT_WEG=weg;window.FJ_ORT_MELDE=function(){da(true)};
try{var s=JSON.parse(sessionStorage.getItem(KEY));if(s&&typeof s.a==="number"&&s.n){wahl=s;window.FJ_ORT=s}}catch(e){}
function start(){if(wahl){fuellen();da(true)}}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else setTimeout(start,0);
})();

