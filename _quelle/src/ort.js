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

