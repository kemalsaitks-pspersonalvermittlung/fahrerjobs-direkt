(function(){
var $=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return[].slice.call((r||document).querySelectorAll(s))};
var Q=new URLSearchParams(location.search);
/* Navigation */
var nav=$("#nav");function sc(){nav&&nav.classList.toggle("s",scrollY>30)}addEventListener("scroll",sc,{passive:true});sc();
var bg=$("#burger"),menu=$("#menu");bg&&bg.addEventListener("click",function(){var o=menu.classList.toggle("open");bg.setAttribute("aria-expanded",o)});
$$("#menu a").forEach(function(a){a.addEventListener("click",function(){menu.classList.remove("open");bg&&bg.setAttribute("aria-expanded","false")})});
/* Einblenden beim Scrollen */
if("IntersectionObserver"in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}})},{rootMargin:"0px 0px -8% 0px"});$$(".rv").forEach(function(el){io.observe(el)})}else $$(".rv").forEach(function(el){el.classList.add("in")});

/* Jobs */
var list=$("#joblist");
if(list){
 var jobs=(window.JOBS||[]).filter(function(j){return!j.online_bis||new Date(j.online_bis+"T23:59:59")>=new Date()});
 jobs.sort(function(a,b){return(b.top?1:0)-(a.top?1:0)});
 var st={cat:"",lic:[],home:false,lohn:false,q:""};
 var fok=function(j){return/\d/.test(j.lohn||"")&&!/anfrage|absprache|gespräch/i.test(j.heimkehr||"")&&!!(j.fahrzeug||"").trim()};
 var esc=function(s){return String(s||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
 var licOk=function(j){if(!st.lic.length)return true;var need=j.fuehrerschein.filter(function(x){return x!=="Code 95"&&x!=="ADR"&&x!=="Fahrerkarte"});
  var has=st.lic,imp={"CE":["C","C1","B"],"C":["C1","B"],"C1":["B"],"DE":["D","B"],"D":["B"]};
  var all=has.slice();has.forEach(function(h){(imp[h]||[]).forEach(function(x){if(all.indexOf(x)<0)all.push(x)})});
  return need.every(function(n){return all.indexOf(n)>-1})};
 function render(){
  var r=jobs.filter(function(j){
   if(st.cat&&j.kategorie!==st.cat)return false;
   if(st.home&&!/täglich/i.test(j.heimkehr))return false;
   if(st.lohn&&!/\d/.test(j.lohn||""))return false;
   if(!licOk(j))return false;
   if(st.q){var t=(j.titel+" "+j.ort+" "+j.land+" "+j.tour+" "+j.punkte.join(" ")).toLowerCase();if(t.indexOf(st.q)<0)return false}
   return true});
  list.innerHTML=r.length?r.map(function(j){
   var L=window.LBL||{};var ini=j.paket==="ps"?"PS":(j.arbeitgeber||"").split(/\s+/).map(function(w){return w[0]||""}).join("").slice(0,2).toUpperCase();
   return '<a class="job" href="'+(window.JOBBASE||"")+'stellen/'+esc(j.id)+'.html">'+(j.top?'<span class="badge">'+(L.top||"TOP-JOB")+'</span>':'')+
   '<div class="hd"><div class="lg">'+(j.logo?'<img src="'+esc(/^https?:/.test(j.logo)?j.logo:(window.JOBBASE||"")+j.logo)+'" alt="">':esc(ini))+'</div><div><h3>'+esc(j.titel)+'</h3><div class="who">'+esc(j.ort)+' · '+esc(j.arbeitgeber)+'</div></div></div>'+
   (j.lohn?'<div class="pay">'+esc(j.lohn)+'</div>':'')+(fok(j)||j.antwort48?'<div class="fbs">'+(fok(j)?'<span class="fb">✓ '+(L.fakt||"Fakten komplett")+'</span>':'')+(j.antwort48?'<span class="fb">⏱ '+(L.ans||"Antwort in 48 h")+'</span>':'')+'</div>':'')+'<div class="facts"><div><small>'+(L.lic||"Führerschein")+'</small><b>'+esc(j.fuehrerschein.join(" + "))+'</b></div><div><small>'+(L.tour||"Tour")+'</small><b>'+esc(j.tour)+'</b></div><div><small>'+(L.home||"Heimkehr")+'</small><b>'+esc(j.heimkehr)+'</b></div><div><small>'+(L.veh||"Fahrzeug")+'</small><b>'+esc(j.fahrzeug)+'</b></div></div>'+
   '<div class="meta">'+esc(j.anstellung||"")+(j.online_seit?'<span>'+(L.since||"online seit")+' '+j.online_seit.split("-").reverse().slice(0,2).join(".")+'.</span>':'')+'</div><span class="go">'+(L.go||"Details & bewerben")+' <span aria-hidden="true">→</span></span></a>'}).reduce(function(o,c,i,arr){o.push(c);var A=window.ADS;if(A&&A.length&&i===Math.min(2,arr.length-1))o.push(A[Math.floor(Math.random()*A.length)]);return o},[]).join("")
   :'<div class="empty"><b style="color:#fff;font-size:18px">Gerade keine passende Stelle.</b><br>Bewirb dich trotzdem – wir melden uns, sobald etwas Passendes reinkommt.<br><br><a class="btn y" href="#bewerben">Initiativ bewerben</a></div>';
  var c=$("#cntJobs");c&&(c.textContent=jobs.length)}
 $$("#cat button").forEach(function(b){b.addEventListener("click",function(){$$("#cat button").forEach(function(x){x.setAttribute("aria-pressed",x===b)});st.cat=b.dataset.c;render()})});
 $("#home")&&$("#home").addEventListener("change",function(e){st.home=e.target.checked;render()});
 $("#lohn")&&$("#lohn").addEventListener("change",function(e){st.lohn=e.target.checked;render()});
 $("#q")&&$("#q").addEventListener("input",function(e){st.q=e.target.value.trim().toLowerCase();render()});
 $$("#licChips .chip").forEach(function(b){b.addEventListener("click",function(){var on=b.getAttribute("aria-pressed")!=="true";b.setAttribute("aria-pressed",on);var k=b.dataset.lic;
  if(k==="ADR"||k==="Code 95"){}else if(on)st.lic.push(k);else st.lic=st.lic.filter(function(x){return x!==k});
  $$('#apply input[name="Fuehrerschein"]').forEach(function(i){if(i.value===k)i.checked=on});render()})});
 render();
}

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
  ap._next.value=new URL((window.JOBBASE||"")+"danke-fahrer.html",location.href).href});
}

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
 document.addEventListener("pointermove",function(e){var el=e.target.closest&&e.target.closest(".job,.pk");if(!el)return;var r=el.getBoundingClientRect();el.style.setProperty("--mx",(e.clientX-r.left)+"px");el.style.setProperty("--my",(e.clientY-r.top)+"px")},{passive:true});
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

/* Hero: Nachtautobahn in Perspektive (Canvas, ohne Video) */
(function(){var c=document.getElementById("hcv");if(!c||!c.getContext)return;var x=c.getContext("2d"),D=Math.min(window.devicePixelRatio||1,2),red=matchMedia("(prefers-reduced-motion: reduce)").matches,W,H,hy,vx,f,L=3.7,cam=5.2,zn=2.2,zf=300,cars=[],vis=true,t0=performance.now(),raf=0;
function rs(){W=c.clientWidth;H=c.clientHeight;c.width=Math.round(W*D);c.height=Math.round(H*D);x.setTransform(D,0,0,D,0,0);var m=W<900;hy=H*(m?.34:.44);vx=W*(m?.5:.7);f=(H-hy)*zn/cam*(m?.75:1.05)}
function sp(c2){var g=document.createElement("canvas");g.width=g.height=64;var q=g.getContext("2d"),r=q.createRadialGradient(32,32,0,32,32,32);r.addColorStop(0,c2[0]);r.addColorStop(.18,c2[1]);r.addColorStop(1,"rgba(0,0,0,0)");q.fillStyle=r;q.fillRect(0,0,64,64);return g}
var S1=sp(["#fffdf2","rgba(255,236,180,.55)"]),S2=sp(["#ffd86b","rgba(255,170,20,.5)"]);
function px(X,z,h){var s=f/z;return[vx+X*s,hy+(cam-(h||0))*s,s]}
function quad(X,w,z1,z2,col){var a=px(X-w,z1),b=px(X+w,z1),cc=px(X+w,z2),d=px(X-w,z2);x.fillStyle=col;x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.lineTo(cc[0],cc[1]);x.lineTo(d[0],d[1]);x.fill()}
function car(i){var on=i%3===0;return{X:on?-L:(i%3===1?0:L),z:zn+Math.random()*zf,on:on,v:on?38+Math.random()*10:6+Math.random()*8}}
for(var i=0;i<12;i++)cars.push(car(i));var HL=[];for(var i2=0;i2<70;i2++)HL.push([Math.random(),Math.random(),Math.random()]);
function draw(t,dt){var sky=x.createLinearGradient(0,0,0,hy);sky.addColorStop(0,"#06080b");sky.addColorStop(1,"#14110a");x.fillStyle=sky;x.fillRect(0,0,W,hy+1);
 var gl=x.createRadialGradient(vx,hy,0,vx,hy,Math.max(W,H)*.55);gl.addColorStop(0,"rgba(255,194,26,.28)");gl.addColorStop(.25,"rgba(255,150,20,.08)");gl.addColorStop(1,"rgba(255,150,20,0)");
 var gr=x.createLinearGradient(0,hy,0,H);gr.addColorStop(0,"#0c0d0f");gr.addColorStop(1,"#17191d");x.fillStyle=gr;x.fillRect(0,hy,W,H-hy);
 var e=1.5*L+.6,a=px(-e,zn),b=px(e,zn),cc=px(e,zf),d=px(-e,zf);var rd=x.createLinearGradient(0,hy,0,H);rd.addColorStop(0,"#121418");rd.addColorStop(1,"#22252b");x.fillStyle=rd;x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.lineTo(cc[0],cc[1]);x.lineTo(d[0],d[1]);x.fill();
 var o=(t*.018)%12;
 for(var z=zn-o;z<zf;z+=12){if(z+3<zn)continue;var al=Math.min(.85,26/z);quad(-.5*L,.07,Math.max(z,zn),z+3,"rgba(235,238,242,"+al+")");quad(.5*L,.07,Math.max(z,zn),z+3,"rgba(235,238,242,"+al+")")}
 for(var k=0;k<40;k++){var z1=zn+k*k*.17,z2=zn+(k+1)*(k+1)*.17;if(z1>zf)break;var al2=Math.min(.95,30/z1);quad(-1.5*L,.09,z1,z2,"rgba(255,194,26,"+al2+")");quad(1.5*L,.09,z1,z2,"rgba(255,194,26,"+al2+")")}
 var hz=x.createLinearGradient(0,hy-2,0,hy+3);hz.addColorStop(0,"rgba(255,194,26,0)");hz.addColorStop(.5,"rgba(255,194,26,.22)");hz.addColorStop(1,"rgba(255,194,26,0)");x.fillStyle=hz;x.fillRect(0,hy-2,W,5);
 for(var q=0;q<HL.length;q++){var h=HL[q];x.fillStyle="rgba(255,"+(200+h[2]*40|0)+",140,"+(.25+.35*h[2]*(.6+.4*Math.sin(t*.002+q)))+")";x.fillRect(h[0]*W,hy-1-h[1]*H*.012,1.4,1.4)}
 x.globalCompositeOperation="lighter";x.fillStyle=gl;x.fillRect(0,0,W,H);
 cars.sort(function(p,q){return q.z-p.z});
 cars.forEach(function(k2,j){k2.z+=(k2.on?-k2.v:k2.v)*dt;if(k2.z<zn*.9||k2.z>zf){var n=car(k2.on?0:(j%2?1:2));n.z=k2.on?zf-Math.random()*20:zn+4+Math.random()*10;cars[j]=Object.assign(k2,n)}
  var fade=Math.min(1,(zf-k2.z)/60);[-.75,.75].forEach(function(dx){var p=px(k2.X+dx,k2.z,.7),r=Math.max(.9,(k2.on?.42:.3)*p[2]);x.globalAlpha=fade;x.drawImage(k2.on?S1:S2,p[0]-r*4,p[1]-r*4,r*8,r*8)});x.globalAlpha=1});
 x.globalCompositeOperation="source-over"}
var last=t0;function loop(n){var dt=Math.min(.05,(n-last)/1000);last=n;draw(n-t0,dt);if(vis&&!red)raf=requestAnimationFrame(loop)}
rs();draw(0,0);if(!red){raf=requestAnimationFrame(loop)}
addEventListener("resize",function(){rs();draw(performance.now()-t0,0)});
if("IntersectionObserver"in window)new IntersectionObserver(function(es){vis=es[0].isIntersecting&&!document.hidden;cancelAnimationFrame(raf);if(vis&&!red){last=performance.now();raf=requestAnimationFrame(loop)}}).observe(c);
document.addEventListener("visibilitychange",function(){vis=!document.hidden;cancelAnimationFrame(raf);if(vis&&!red){last=performance.now();raf=requestAnimationFrame(loop)}});
})();
})();
