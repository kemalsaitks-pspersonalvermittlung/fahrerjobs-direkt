/* Ortsschild-Generator: zeichnet die Anzeige im Browser, nichts wird übertragen */
(function(){var f=document.getElementById("sf"),c=document.getElementById("sc");if(!f||!c)return;var x=c.getContext("2d"),fmt="post",Y="#FFC21A",K="#050506";
 function v(n){return f[n].value.trim()}
 function eur(n,s){return(+n).toLocaleString("de-DE",s&&n%1?{minimumFractionDigits:2}:{})}
 function daten(){var s=v("einh")==="Stunde",a=v("von"),b=v("bis");return{ort:v("ort")||"Ihr Ort",firma:v("firma")||"Ihre Firma",titel:(v("titel")||"Fahrer").replace(/\s*\(m\/w\/d\)/i,"")+" (m/w/d)",
  lohn:+a>0?eur(a,s)+(+b>+a?"–"+eur(b,s):"")+" €":"",einh:"brutto pro "+v("einh"),lic:[].slice.call(f.querySelectorAll("[name=lic]:checked")).map(function(i){return i.value}).join(" + "),heim:v("heim"),fz:v("fz"),kontakt:v("kontakt")}}
 function fit(t,fam,max,w,min){var s=max;do{x.font=fam.replace("$",s);if(x.measureText(t).width<=w)break;s-=2}while(s>min);while(x.measureText(t).width>w&&t.length>2)t=t.slice(0,-2).trim()+"…";return{t:t,s:s}}
 function rr(a,b,w,h,r){x.beginPath();x.moveTo(a+r,b);x.arcTo(a+w,b,a+w,b+h,r);x.arcTo(a+w,b+h,a,b+h,r);x.arcTo(a,b+h,a,b,r);x.arcTo(a,b,a+w,b,r);x.closePath()}
 function zeilen(t,w){var o=[],l="";t.split(" ").forEach(function(p){var n=l?l+" "+p:p;if(x.measureText(n).width>w&&l){o.push(l);l=p}else l=n});o.push(l);return o}
 function malen(){var a4=fmt==="a4",W=a4?2480:1080,H=a4?3508:1350,u=W/1080,h=H/u;c.width=W;c.height=H;x.setTransform(u,0,0,u,0,0);var d=daten(),A='400 $px Anton, Impact, sans-serif',D='700 $px "DM Sans", sans-serif',r;
  x.fillStyle=K;x.fillRect(0,0,1080,h);x.textAlign="left";x.textBaseline="alphabetic";
  var sx=60,sh=380,sy=60;x.fillStyle=Y;rr(sx,sy,960,sh,34);x.fill();x.strokeStyle=K;x.lineWidth=9;rr(sx+15,sy+15,930,sh-30,23);x.stroke();
  x.fillStyle=K;x.textAlign="center";r=fit(d.ort,A,190,840,60);x.fillText(r.t,540,sy+sh/2+r.s*.28);r=fit(d.firma,D,44,840,24);x.fillText(r.t,540,sy+sh-58);
  x.textAlign="left";var y=sy+sh+(a4?100:88);x.fillStyle=Y;x.font=D.replace("$",a4?40:34);x.fillText("Fahrer gesucht",60,y);y+=a4?80:68;
  x.fillStyle="#fff";x.font=D.replace("$",a4?62:54);var z=zeilen(d.titel,960).slice(0,2);z.forEach(function(t){r=fit(t,D,a4?62:54,960,28);x.fillText(r.t,60,y);y+=a4?76:64});
  y+=a4?100:80;if(d.lohn){r=fit(d.lohn,A,a4?160:132,690,60);x.fillStyle="#fff";x.fillText(r.t,60,y);var lw=x.measureText(r.t).width;x.fillStyle="#C9D0DA";r=fit(d.einh,D,36,960-lw-28,20);x.fillText(r.t,60+lw+28,y);y+=a4?64:52}
  var fs=[["Heimkehr",d.heim],["Führerschein",d.lic],["Fahrzeug",d.fz]].filter(function(q){return q[1]}),fh=a4?260:190,fy=h-fh,zh=Math.min(a4?118:84,(fy-y-24)/Math.max(fs.length,1));x.strokeStyle="rgba(255,255,255,.2)";x.lineWidth=2;
  fs.forEach(function(q){x.beginPath();x.moveTo(60,y);x.lineTo(1020,y);x.stroke();var b=y+zh*.64;x.fillStyle="#A3ACBA";x.font=D.replace("$",a4?40:32);x.fillText(q[0],60,b);x.fillStyle="#fff";r=fit(q[1],D,a4?46:38,620,22);x.fillText(r.t,380,b);y+=zh});
  x.fillStyle=Y;x.fillRect(0,fy,1080,fh);x.fillStyle=K;
  if(d.kontakt){x.font=D.replace("$",a4?38:30);x.fillText("Jetzt bewerben",60,fy+(a4?72:58));r=fit(d.kontakt,A,a4?96:68,960,30);x.fillText(r.t,60,fy+(a4?172:128))}else{r=fit("Jetzt bewerben",A,a4?96:68,960,30);x.fillText(r.t,60,fy+(a4?142:104))}
  x.font=D.replace("$",a4?28:23);x.fillText("Kostenlos erstellt auf fahrerjobs-direkt.de",60,h-(a4?42:24));
  document.getElementById("swa").href=window.FJ_WA+"?text="+encodeURIComponent("Guten Tag, bitte stellen Sie unsere Fahrerstelle "+(window.FJ_GR?"gratis ":"")+"bei Fahrerjobs direkt ein:\nFirma: "+v("firma")+"\nEinsatzort: "+v("ort")+"\nStelle: "+d.titel+"\nFührerschein: "+d.lic+"\nLohn: "+(d.lohn?d.lohn+" "+d.einh:"")+"\nHeimkehr: "+d.heim+"\nFahrzeug: "+d.fz+"\nBewerbung an: "+d.kontakt)}
 function name(){return"Fahrer-gesucht-"+(v("ort")||"Ortsschild").replace(/[^\wäöüÄÖÜß]+/g,"-")+(fmt==="a4"?"-A4":"")+".png"}
 f.addEventListener("input",malen);f.addEventListener("change",malen);f.addEventListener("submit",function(e){e.preventDefault()});
 [].forEach.call(document.querySelectorAll("[data-f]"),function(b){b.addEventListener("click",function(){fmt=b.dataset.f;[].forEach.call(document.querySelectorAll("[data-f]"),function(q){q.setAttribute("aria-pressed",q===b)});malen()})});
 document.getElementById("sdl").addEventListener("click",function(){c.toBlob(function(b){var a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=name();document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},9e3)},"image/png")});
 var s=document.getElementById("ssh");try{if(navigator.canShare&&navigator.canShare({files:[new File(["x"],"x.png",{type:"image/png"})]}))s.hidden=false}catch(e){}
 s.addEventListener("click",function(){c.toBlob(function(b){navigator.share({files:[new File([b],name(),{type:"image/png"})]}).catch(function(){})},"image/png")});
 malen();if(document.fonts&&document.fonts.load)Promise.all([document.fonts.load("400 60px Anton"),document.fonts.load('700 40px "DM Sans"')]).then(malen,malen)})();
