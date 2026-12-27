/* Ortsschild-Generator: zeichnet die Anzeige im Browser, nichts wird übertragen */
(function(){var f=document.getElementById("sf"),c=document.getElementById("sc");if(!f||!c)return;
 /* Auf den Sprachseiten entsteht das Bild in der jeweiligen Sprache, z. B. als polnischer Aushang */
 var TXT=window.TXT||{},_t=function(s){return TXT[s]||s},x=c.getContext("2d"),fmt="post",Y="#FFC21A",K="#141A22",G="#4F5B69",FAM='px DINish,"DIN Alternate",Bahnschrift,sans-serif';
 var strasse=new Image();strasse.onload=function(){malen()};strasse.src=(window.FJ_B||"")+"bild/strasse.webp";
 function v(n){return f[n].value.trim()}
 function w(n){var o=f[n].selectedOptions[0];return o?o.textContent.trim():""}
 function eur(n,s){return(+n).toLocaleString("de-DE",s&&n%1?{minimumFractionDigits:2}:{})}
 function daten(){var s=v("einh")==="Stunde",a=v("von"),b=v("bis");return{ort:v("ort")||_t("Ihr Ort"),firma:v("firma")||_t("Ihre Firma"),titel:(v("titel")||_t("Fahrer")).replace(/\s*\([a-zž]\/[a-zž]\/[a-zž]\)/i,"")+" "+_t("(m/w/d)"),
  lohn:+a>0?eur(a,s)+(+b>+a?"–"+eur(b,s):"")+" €":"",einh:s?_t("brutto pro Stunde"):_t("brutto im Monat"),lic:[].slice.call(f.querySelectorAll("[name=lic]:checked")).map(function(i){return i.parentNode.textContent.trim()}).join(" + "),heim:w("heim"),fz:v("fz"),kontakt:v("kontakt")}}
 function sch(g,s){x.font=g+" "+s+FAM}
 function fit(t,g,max,w,min){var s=max;for(;;){sch(g,s);if(x.measureText(t).width<=w||s<=min)break;s-=2}while(x.measureText(t).width>w&&t.length>2)t=t.slice(0,-2).trim()+"…";return{t:t,s:s}}
 function rr(a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
 function tafel(b,h,grund){x.fillStyle=grund;rr(60,b,960,h,38);x.fill();x.strokeStyle=K;x.lineWidth=6;rr(72,b+12,936,h-24,28);x.stroke()}
 function zeilen(t,w){var o=[],l="";t.split(" ").forEach(function(p){var n=l?l+" "+p:p;if(x.measureText(n).width>w&&l){o.push(l);l=p}else l=n});o.push(l);return o}
 function malen(){var a4=fmt==="a4",W=a4?2480:1080,H=a4?3508:1350,u=W/1080,h=H/u,d=daten(),r,i;c.width=W;c.height=H;x.setTransform(u,0,0,u,0,0);x.textBaseline="alphabetic";
  /* Hintergrund: Autobahn im Abendlicht fürs Handy, weißes Papier für den Aushang */
  x.fillStyle=a4?"#fff":"#E9F2FA";x.fillRect(0,0,1080,h);
  if(!a4&&strasse.complete&&strasse.naturalWidth){var k=h/strasse.naturalHeight,bw=strasse.naturalWidth*k;x.drawImage(strasse,430-bw*.46,0,bw,h)}
  [236,822].forEach(function(p){var g=x.createLinearGradient(p,0,p+22,0);g.addColorStop(0,"#79828b");g.addColorStop(.36,"#e3e8ec");g.addColorStop(1,"#727b84");x.fillStyle=g;x.fillRect(p,90,22,h)});
  /* Ortsschild */
  var sh=a4?340:292,sy=a4?64:56;tafel(sy,sh,Y);x.fillStyle=K;x.textAlign="center";r=fit(d.ort,600,a4?164:146,850,60);x.fillText(r.t,540,sy+sh*.5+r.s*.2);r=fit(d.firma,550,a4?54:46,850,26);x.fillText(r.t,540,sy+sh-(a4?62:52));
  /* Zusatzschild mit den Fakten */
  var kh=a4?200:158,ky=h-kh-(a4?64:70),by=sy+sh+14,bh=ky-14-by;tafel(by,bh,"#fff");x.textAlign="left";
  var y=by+(a4?96:80);x.fillStyle=G;sch(600,a4?44:36);x.fillText(_t("Fahrer gesucht"),112,y);y+=a4?78:62;
  x.fillStyle=K;var ts=a4?66:56,z;for(;;){sch(700,ts);z=zeilen(d.titel,856);if(z.length<3||ts<40)break;ts-=4}z.slice(0,2).forEach(function(t){r=fit(t,700,ts,856,28);x.fillText(r.t,112,y);y+=ts*1.16});
  if(d.lohn){y+=a4?74:58;r=fit(d.lohn,800,a4?138:112,856,60);x.fillStyle=K;x.fillText(r.t,112,y);var lw=x.measureText(r.t).width;x.fillStyle=G;if(856-lw-26>220){r=fit(d.einh,550,a4?44:36,856-lw-26,20);x.fillText(r.t,112+lw+26,y)}else{y+=a4?56:44;r=fit(d.einh,550,a4?44:36,856,20);x.fillText(r.t,112,y)}}
  var fs=[[_t("Heimkehr"),d.heim],[_t("Führerschein"),d.lic],[_t("Fahrzeug"),d.fz]].filter(function(q){return q[1]}),ende=by+bh-(a4?98:76),zh=Math.min(a4?128:92,(ende-y-(a4?30:22))/Math.max(fs.length,1));y=ende-zh*fs.length;x.lineWidth=2.5;
  fs.forEach(function(q){x.strokeStyle="#CFDAE5";x.beginPath();x.moveTo(112,y);x.lineTo(968,y);x.stroke();var b=y+zh*.63;x.fillStyle=G;sch(550,a4?46:37);r=fit(q[0],550,a4?46:37,292,20);x.fillText(r.t,112,b);x.fillStyle=K;r=fit(q[1],650,a4?52:42,548,22);x.fillText(r.t,420,b);y+=zh});
  x.strokeStyle="#CFDAE5";x.beginPath();x.moveTo(112,ende);x.lineTo(968,ende);x.stroke();x.fillStyle=G;sch(500,a4?32:26);x.fillText(_t("Kostenlos erstellt auf fahrerjobs-direkt.de"),112,ende+(a4?52:40));
  /* Kontakt */
  tafel(ky,kh,Y);x.fillStyle=K;
  if(d.kontakt){sch(600,a4?40:32);x.fillText(_t("Jetzt bewerben"),112,ky+(a4?74:60));r=fit(d.kontakt,800,a4?88:66,856,30);x.fillText(r.t,112,ky+kh-(a4?46:40))}else{r=fit(_t("Jetzt bewerben"),800,a4?96:74,856,30);x.fillText(r.t,112,ky+kh*.5+r.s*.34)}
  document.getElementById("swa").href=window.FJ_WA+"?text="+encodeURIComponent("Guten Tag, bitte stellen Sie unsere Fahrerstelle "+(window.FJ_GR?"gratis ":"")+"bei Fahrerjobs direkt ein:\nFirma: "+v("firma")+"\nEinsatzort: "+v("ort")+"\nStelle: "+d.titel+"\nFührerschein: "+d.lic+"\nLohn: "+(d.lohn?d.lohn+" brutto pro "+v("einh"):"")+"\nHeimkehr: "+v("heim")+"\nFahrzeug: "+d.fz+"\nBewerbung an: "+d.kontakt+(window.LANG&&window.LANG!=="de"?"\nSprache der Seite: "+window.LANG.toUpperCase():""))}
 function name(){return"Fahrer-gesucht-"+(v("ort")||"Ortsschild").replace(/[^\wäöüÄÖÜß]+/g,"-")+(fmt==="a4"?"-A4":"")+".png"}
 f.addEventListener("input",malen);f.addEventListener("change",malen);f.addEventListener("submit",function(e){e.preventDefault()});
 [].forEach.call(document.querySelectorAll("[data-f]"),function(b){b.addEventListener("click",function(){fmt=b.dataset.f;[].forEach.call(document.querySelectorAll("[data-f]"),function(q){q.setAttribute("aria-pressed",q===b)});malen()})});
 document.getElementById("sdl").addEventListener("click",function(){c.toBlob(function(b){var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=name();document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},9e3)},"image/png")});
 var s=document.getElementById("ssh");try{if(navigator.canShare&&navigator.canShare({files:[new File(["x"],"x.png",{type:"image/png"})]}))s.hidden=false}catch(e){}
 s.addEventListener("click",function(){c.toBlob(function(b){navigator.share({files:[new File([b],name(),{type:"image/png"})]}).catch(function(){})},"image/png")});
 malen();if(document.fonts&&document.fonts.load)Promise.all([500,600,700,800].map(function(g){return document.fonts.load(g+" 60"+FAM)})).then(malen,malen)})();

