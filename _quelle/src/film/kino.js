/* Scroll-Film der Startseite. Wer scrollt, fährt die Kamera; die Bilder laufen dabei weiter.
   Schriftzug mit Rad als O -> Flug durch das Rad -> Lkw im Nebel -> das F an der Wand wird zum F auf dem Dach -> Autobahn von oben ->
   unter der Brücke durch in den Tunnel -> Licht am Ende -> Sonnenuntergang mit dem Schild, auf dem der eingetippte Ort steht
   (Ereignis „ort“ aus ort.js). Filmzeit s läuft von 0 bis XE.
   Wie der Film gemacht ist: _quelle/film/LIESMICH.md */
(function(){
 var K=document.getElementById("start");if(!K||!K.classList.contains("film"))return;
 var D=document,B=K.dataset.base||"";
 function $(q,e){return(e||K).querySelector(q)}function $$(q,e){return[].slice.call((e||K).querySelectorAll(q))}
 function cl(x){return x<0?0:x>1?1:x}function ss(a,b,x){x=cl((x-a)/(b-a));return x*x*(3-2*x)}function mix(a,b,x){return a+(b-a)*x}
 function zeig(e,v){v=v<.002?0:v>.998?1:v;if(e._v===v)return;e._v=v;e.style.opacity=v;e.style.visibility=v?"visible":"hidden"}
 var kb=$(".kb"),ti=$(".ktitel"),tx=$(".tx"),kt=$(".kt"),g=kt.getContext("2d"),k3=$(".k3"),c=k3.getContext("2d"),f1=$(".fz1"),t1=$(".tf",f1),f2=$(".fz2"),t2=$(".tf",f2),f3=$(".fz3"),t3=$(".tf",f3),li=$(".licht"),as=$(".as"),at=$(".at"),pf=$(".pf"),
  sk=$(".kskip"),pk=$("#hzp"),hu=$("#hupe"),kz=$$(".kz"),zb=$("[data-zahl]"),wb=D.getElementById("weiss"),zl=D.getElementById("jobs"),body=D.body,html=D.documentElement;
 /* Maße im Film: Reifen (Mitte, halbe Breite, Schräge, halbe Höhe), Bildmitte, das F der Wandschrift (Ecken oben links, oben rechts, unten links) */
 var FM={hoch:{v:"film/nebel-m",a:"bild/abend-m",w:1080,h:1888,rad:[834,1488,109,42,191.5],m:[540,944],f:[620.3,402.8,661.6,378.3,620,613],aw:1080,ah:1920},
         quer:{v:"film/nebel",a:"bild/abend",w:1920,h:1080,rad:[918.6,878.7,70.4,27.1,123.7],m:[960,540],f:[780.6,177.8,807.2,162,780.4,313.5],aw:1920,ah:1080}},
  XE=1.07,HZ=.487,KM=1,VY=0,F=null,W=0,H=0,d=1,L=null,S=-1,sz=0,T=0,alt=0,wy=0,raf=0,sicht=true,ruht=false,unterwegs=false,zz=0,dz=0,blick=[0,0],bz=[0,0],stoss=0,gezeigt=false,neu=true;
 function hoch(){return W<H}
 function vid(ort,name){var v=D.createElement("video");v.muted=true;v.defaultMuted=true;v.loop=true;v.playsInline=true;v.setAttribute("playsinline","");v.setAttribute("muted","");v.disablePictureInPicture=true;v.tabIndex=-1;v.preload="auto";v.src=B+name+".mp4";
  v.addEventListener("playing",function(){v.classList.add("da")});ort.appendChild(v);return v}
 var v1=null,v2=null,v3=null;
 function still(){lauf(v1,false);lauf(v2,false);lauf(v3,false)}
 function lauf(v,an){if(!v)return;an=an&&!ruht&&sicht&&!D.hidden;if(an&&v.paused&&!v._nein){var p=v.play();p&&p.then(function(){if(gesperrt){gesperrt=false;knopf()}},function(e){if(e&&e.name==="NotAllowedError"){v._nein=true;gesperrt=true;knopf()}})}else if(!an){v._nein=false;if(!v.paused)v.pause()}}
 /* iPhone im Stromsparmodus: Videos starten nur direkt aus einer Berührung. Dann bei jedem Antippen neu versuchen, der Knopf zeigt solange „Abspielen“. */
 var gesperrt=false;
 function knopf(){var x=ruht||gesperrt;pk.classList.toggle("an",x);pk.title=x?pk.dataset.an:pk.dataset.aus;pk.setAttribute("aria-label",pk.title)}
 function laeufe(){lauf(v1,sz<.475);lauf(v2,sz>.690&&sz<.855);lauf(v3,sz>.80)}
 function tipp(){[v1,v2,v3].forEach(function(v){if(!v)return;v._nein=false;/* alle drei Videos freischalten; wer nicht dran ist, wird im nächsten Bild wieder angehalten */if(v.paused&&!ruht){var p=v.play();p&&p.then(function(){if(gesperrt){gesperrt=false;knopf()}},function(){})}});laeufe();an()}
 ["touchend","click"].forEach(function(e){addEventListener(e,function(ev){if(gesperrt&&!(ev.target.closest&&ev.target.closest("#hzp")))tipp()},{passive:true})});
 /* Bilder für die Autobahn von oben */
 var P={},NAMEN=["strasse","bruecke","schatten","auto","camper","lkw-oben","staub"],offen=NAMEN.length,geholt=false;
 function holen(){if(geholt)return;geholt=true;v1=vid(t1,F.v);NAMEN.forEach(function(n){var i=new Image();i.onload=function(){offen--;neu=true;an()};i.decoding="async";i.src=B+"film/"+n+".webp";P[n]=i})}
 function mehr(){if(v3)return;v2=vid(t2,"film/tunnel");v2.defaultPlaybackRate=v2.playbackRate=1.6;v3=vid(t3,F.a)}
 /* ---------- Titel: gelbe Fläche, Buchstaben, Rad als O ---------- */
 var Pb=null,RING="FAHRERJOBS DIREKT  •  FAHRERJOBS DIREKT  •  ";
 function mass(){W=kb.offsetWidth;H=kb.offsetHeight;d=Math.min(window.devicePixelRatio||1,2);if(W*H*d*d>5e6)d=Math.sqrt(5e6/(W*H));var n=hoch()?"hoch":"quer";if(!F||F.n!==n){F=FM[n];F.n=n;medien()}
  [kt,k3].forEach(function(e){var a=Math.round(W*d),b=Math.round(H*d);if(e.width!==a||e.height!==b){e.width=a;e.height=b}});
  var v=$$(".lk svg").filter(function(e){return e.getBoundingClientRect().width>0})[0];if(v){var r=v.getBoundingClientRect(),o=kb.getBoundingClientRect(),q=v.dataset.o.split(" ").map(Number),k=r.width/1000;L={x:r.left-o.left,y:r.top-o.top,k:k,ox:q[0],oy:q[1],r:q[2]};L.e=Math.hypot(W,H)*.56/(q[2]*k);Pb=new Path2D($(".s",v).getAttribute("d"))}
  schildmass();fmass();neu=true}
 /* Übergang Wand -> Dach: beide Male steht dasselbe F gleich groß mitten im Bild. M bildet das schräge F der Wand gerade auf den Schirm ab. */
 function fmass(){KM=(hoch()?.60:.50)*H/41;var f=F.f,ax=f[2]-f[0],ay=f[3]-f[1],bx=f[4]-f[0],by=f[5]-f[1],D=ax*by-ay*bx,w=15.6*KM,h=41*KM;F.M=[w*by/D,-h*ay/D,-w*bx/D,h*ax/D];F.k=Math.sqrt(w*h/D);F.E=[f[0]+(ax+bx)/2,f[1]+(ay+by)/2]}
 function medien(){[t1,t3].forEach(function(t,i){t.style.width=(i?F.aw:F.w)+"px";t.style.height=(i?F.ah:F.h)+"px"});if(v1){v1.remove();v1=vid(t1,F.v)}if(v3){v3.remove();v3=vid(t3,F.a)}}
 function flug(s){return cl((s-.028)/.122)}
 function titel(s){var u=flug(s);if(u>=1||!L){if(kt._a!==0){kt._a=0;kt.style.visibility="hidden"}return}if(kt._a!==1){kt._a=1;kt.style.visibility="visible"}
  var q=Math.exp(Math.log(L.e)*Math.pow(u,1.55))*(1+.035*cl(s/.028)),m=ss(0,.55,u),X0=L.x+L.ox*L.k,Y0=L.y+L.oy*L.k,X=mix(X0,W/2,m)+bz[0]*4,Y=mix(Y0,H/2,m)+bz[1]*4,R=L.r*L.k*q,k=L.k*q;
  g.setTransform(d,0,0,d,0,0);g.clearRect(0,0,W,H);
  /* Schrift auf der Reifenflanke, dreht sich mit */
  var re=R*(1-.0),ra=cl(1-(u-.40)/.32);if(ra>0){g.save();g.beginPath();g.arc(X,Y,R,0,7);g.clip();var h=re*.150;g.font="800 "+h.toFixed(1)+"px DINish,Arial Narrow,sans-serif";g.textAlign="center";g.textBaseline="middle";g.fillStyle="rgba(238,241,244,"+(.80*ra).toFixed(3)+")";var n=RING.length,w0=T*1.55,i;
   for(i=0;i<n;i++){if(RING[i]===" ")continue;var a=w0+i/n*Math.PI*2;g.save();g.translate(X+Math.cos(a)*re*.835,Y+Math.sin(a)*re*.835);g.rotate(a+Math.PI/2);g.fillText(RING[i],0,0);g.restore()}
   /* Schatten der gelben Fläche auf dem Rad */
   var sh=1-u*.7;for(i=0;i<9;i++){g.lineWidth=(i*i*.55+1.5)*Math.min(q,3);g.strokeStyle="rgba(4,6,14,"+(.105*sh).toFixed(3)+")";g.beginPath();g.arc(X,Y+3*Math.min(q,3),R,0,7);g.stroke()}g.restore()}
  g.fillStyle="#FFC21A";g.beginPath();g.rect(0,0,W,H);g.arc(X,Y,R,0,Math.PI*2,true);g.fill("evenodd");
  g.save();g.translate(X-L.ox*k,Y-L.oy*k);g.scale(k,k);g.fillStyle="#141A22";g.fill(Pb);g.restore();
  L.X=X;L.Y=Y;L.R=R}
 /* ---------- Szene 1: Nebel ---------- */
 function setze(t,a,b,cc,dd,sx,sy,X,Y){t.style.transform="matrix("+a.toFixed(5)+","+b.toFixed(5)+","+cc.toFixed(5)+","+dd.toFixed(5)+","+(X-a*sx-cc*sy).toFixed(2)+","+(Y-b*sx-dd*sy).toFixed(2)+")"}
 /* Der Auflieger schwankt im Bild ein wenig: Lage des F alle 4 Bilder, in Zehntel Bildpunkten (gemessen mit _quelle/film/wandspur.py) */
 var WX=[46,46,37,23,13,10,18,38,55,54,35,23,13,10,12,17,9,18,27,23,21,21,29,12,2,0,1,9,24,31,34,30,25,23,27,31,32,30,27,22,25,32,40,31,24,23,34,30,29,29,31,32,32,27,28,41,54,45,37,38,24,11,14,36,51,60,57,38,16,8,12,34],
  WY=[0,3,2,-5,-7,-7,-5,-5,-6,3,15,4,4,3,4,2,14,7,0,4,8,11,4,0,-1,1,2,0,-4,1,3,-2,-2,-4,-10,-12,-11,-11,-12,-7,-6,-8,-5,1,-1,-4,-18,-20,-19,-12,-8,-7,-9,-9,-5,-2,-8,-6,-5,-8,-11,-12,-13,-8,2,7,1,0,-7,-15,-11,-5];
 function wank(a){var x=v1&&v1.classList.contains("da")?v1.currentTime*7.5%72:0,i=x|0;return mix(a[i],a[(i+1)%72],x-i)/10*(hoch()?1:.6457)}
 function nebel(s){var an=s<.470;zeig(f1,an?1:0);if(!an)return;var r=F.rad,kc=Math.max(W/F.w,H/F.h)*1.035,k1=H*.62/(r[4]*2),u=flug(s),wo=bz[0]*7+Math.sin(T*1.1)*W*.0016,wy_=bz[1]*6+Math.sin(T*1.7+1)*H*.0011+stoss*Math.sin(T*70)*5,dr=Math.sin(T*.8)*.0011;
  if(u<1){var R=L.R*1.012,det=Math.sqrt(R*R/(r[2]*r[4])),k=Math.exp(mix(Math.log(det),Math.log(k1),Math.pow(u,1.25))),w=ss(.08,.92,u),a=mix(R/r[2]/det,1,w),b=mix(-r[3]*R/(r[2]*r[4])/det,0,w),e=mix(R/r[4]/det,1,w);setze(t1,k*a,k*b,0,k*e,r[0],r[1],L.X+wo*u,L.Y+wy_*u);return}
  var z,kk,sx,sy,q;if(s<.335){q=ss(.150,.325,s);kk=Math.exp(mix(Math.log(k1),Math.log(kc),q));z=(1/kk-1/k1)/(1/kc-1/k1);sx=mix(r[0],F.m[0],z);sy=mix(r[1],F.m[1],z)}
  else{q=cl((s-.335)/.122);q=q*q*(3-2*q);kk=Math.exp(mix(Math.log(kc),Math.log(F.k),q));z=(1/kk-1/kc)/(1/F.k-1/kc);var g1=ss(.12,1,q),N=F.M,kn=F.k;
   setze(t1,kk*mix(1,N[0]/kn,g1),kk*mix(dr,N[1]/kn,g1),kk*mix(-dr,N[2]/kn,g1),kk*mix(1,N[3]/kn,g1),mix(F.m[0],F.E[0]+wank(WX),z),mix(F.m[1],F.E[1]+wank(WY),z),W/2+wo*(1-q),H/2+wy_*(1-q));return}
  setze(t1,kk,kk*dr,-kk*dr,kk,sx,sy,W/2+wo,H/2+wy_)}
 /* Dachschrift als Umriss (DINish 800): bleibt auch ganz nah gestochen scharf */
 var DS=new Path2D("M0 232V4H156V47H50V96H142V139H50V232ZM169 232 249 4H290L371 232H318L306 191H233L221 232ZM246 150H293L269 73ZM389 232V4H439V95H504V4H554V232H504V138H439V232ZM588 232V4H675Q698 4 715 12Q732 20 741 36Q750 52 750 73Q750 94 740 110Q730 126 712 134L761 232H703L663 142H638V232ZM638 101H673Q686 101 693 93Q700 86 700 73Q700 61 693 54Q686 47 673 47H638ZM787 232V4H943V47H837V95H928V139H837V189H943V232ZM972 232V4H1059Q1082 4 1099 12Q1116 20 1125 36Q1134 52 1134 73Q1134 94 1124 110Q1114 126 1096 134L1145 232H1087L1047 142H1022V232ZM1022 101H1057Q1070 101 1077 93Q1084 86 1084 73Q1084 61 1077 54Q1070 47 1057 47H1022ZM1161 232V189H1178Q1188 189 1192 184Q1196 180 1196 168V4H1246V177Q1246 203 1231 218Q1217 232 1190 232ZM1362 235Q1334 235 1316 224Q1297 214 1288 194Q1279 173 1279 143V92Q1279 62 1289 42Q1298 21 1316 11Q1335 0 1364 0Q1390 0 1408 9Q1427 19 1437 39Q1447 59 1447 92V143Q1447 176 1437 196Q1426 216 1407 226Q1388 235 1362 235ZM1330 141Q1330 168 1337 179Q1345 190 1364 190Q1381 190 1390 179Q1398 167 1398 141V95Q1398 68 1390 56Q1381 44 1364 44Q1345 44 1337 55Q1330 67 1330 95ZM1479 232V4H1569Q1603 4 1622 20Q1641 37 1641 68Q1641 82 1634 95Q1627 107 1614 114Q1629 122 1636 135Q1644 148 1644 166Q1644 187 1635 201Q1627 216 1611 224Q1595 232 1573 232ZM1529 189H1569Q1581 189 1588 182Q1594 175 1594 162Q1594 151 1588 144Q1581 138 1569 138H1529ZM1529 94H1566Q1579 94 1585 88Q1591 82 1591 71Q1591 59 1585 53Q1578 47 1566 47H1529ZM1747 234Q1710 234 1689 215Q1668 196 1666 164V160H1713V164Q1715 178 1724 185Q1732 191 1750 191Q1765 191 1773 185Q1781 178 1781 166Q1781 158 1778 152Q1775 147 1770 144Q1764 140 1754 139L1734 136Q1713 132 1699 124Q1685 115 1678 102Q1671 89 1671 70Q1671 49 1681 33Q1690 17 1708 9Q1725 0 1749 0Q1784 0 1804 19Q1824 38 1826 70V76H1778V70Q1777 55 1770 49Q1762 42 1748 42Q1733 42 1726 49Q1719 55 1719 67Q1719 77 1726 83Q1733 90 1747 92L1771 96Q1801 102 1815 118Q1830 135 1830 161Q1830 197 1807 216Q1785 234 1747 234ZM1929 232V4H2010Q2036 4 2055 13Q2074 22 2084 42Q2094 62 2094 95V140Q2094 173 2083 193Q2073 213 2054 223Q2034 232 2009 232ZM1979 189H2010Q2027 189 2035 177Q2044 165 2044 139V98Q2044 71 2036 59Q2028 47 2010 47H1979ZM2124 232V4H2174V232ZM2207 232V4H2295Q2318 4 2335 12Q2351 20 2361 36Q2370 52 2370 73Q2370 94 2360 110Q2350 126 2332 134L2380 232H2323L2282 142H2258V232ZM2258 101H2293Q2305 101 2313 93Q2320 86 2320 73Q2320 61 2313 54Q2305 47 2293 47H2258ZM2406 232V4H2562V47H2456V95H2548V139H2456V189H2562V232ZM2591 232V4H2641V101L2712 4H2771L2698 96L2776 232H2718L2666 137L2641 168V232ZM2838 232V47H2782V4H2945V47H2889V232Z"),DH=234.7;
 /* ---------- Szene 2: von oben. Koordinaten = Bildpunkte der Drohnenaufnahme, der Lkw steht, die Straße läuft ---------- */
 var LX=596,LY=288,LB=176,LH=456,KA=854;
 function oben(s){var an=s>.4485&&s<.740;zeig(k3,an?ss(.4485,.4590,s):0);if(!an||offen)return;
  if(s>.7225){c.setTransform(1,0,0,1,0,0);c.fillStyle="#06080c";c.fillRect(0,0,k3.width,k3.height);return}
  var q=cl((s-.458)/.150),e=q*q*(3-2*q),k0=KM,k1=hoch()?H*.45/430:Math.max(W*.33/430,H/1010),k=Math.exp(mix(Math.log(k0),Math.log(k1),Math.pow(e,.80))),dreh=-Math.PI/2*(hoch()?1-ss(.46,1,q):1),z=cl((1/k-1/k0)/(1/k1-1/k0)),fx=mix(662.9,hoch()?684:650,z),fy=mix(333,516,Math.pow(z,.62))-(hoch()?H*.05/k1*z:0),ru=ss(0,.2,q);
  var weg=ss(0,1,(s-.640)/.085)*2300,ty=wy+weg,ho=1420-weg;k*=1+.10*ss(.655,.715,s);
  c.setTransform(d,0,0,d,0,0);c.fillStyle="#23262a";c.fillRect(0,0,W,H);c.translate(W/2+bz[0]*8*ru,H/2+bz[1]*8*ru);c.rotate(dreh+Math.sin(T*.6)*.004*ru);c.scale(k,k);c.translate(-fx-Math.sin(T*.9)*1.2*ru,-fy);
  c.imageSmoothingQuality="high";
  var ra=Math.hypot(W,H)/2/k+20,y0=fy-ra,y1=fy+ra,o=-(ty%KA),n=Math.floor((y0-o)/KA),y;
  for(y=o+n*KA;y<y1;y+=KA)c.drawImage(P.strasse,0,y,1080,KA+.6);
  var vk=ss(.26,.42,z);if(vk>0){c.globalAlpha=vk;/* übriger Verkehr auf der linken Spur, etwas schneller */
   var a=((T*46+520)%2300)-900,b=((T*34+1500)%2700)-1100;c.drawImage(P.auto,748,a+LY,56,112);c.drawImage(P.camper,720,b+LY,92,304);c.globalAlpha=1}
  c.drawImage(P.schatten,LX-60,LY-60,296,576);var lx=Math.sin(T*1.3)*.5*ru;c.drawImage(P["lkw-oben"],LX+lx,LY,LB,LH);c.save();c.transform(0,.1,-42.2/DH,0,684.1+lx,325.2);c.fillStyle="#1c1d21";c.fill(DS);c.restore();c.globalAlpha=.55;c.drawImage(P.staub,LX+lx,LY,LB,LH);c.globalAlpha=1;
  /* Wolkenschatten ziehen mit dem Boden durch */
  c.globalAlpha=ss(.35,.8,z);for(var wi=0;wi<2;wi++){var wx=250+wi*640,wz=LY+((wi*1750+600-ty)%3500+3500)%3500-1100,ws=c.createRadialGradient(wx,wz,60,wx,wz,640);ws.addColorStop(0,"rgba(6,10,20,.30)");ws.addColorStop(.55,"rgba(6,10,20,.20)");ws.addColorStop(1,"rgba(6,10,20,0)");c.fillStyle=ws;c.fillRect(wx-640,wz-640,1280,1280)}c.globalAlpha=1;
  if(weg>0){var by=LY+ho;var gr=c.createLinearGradient(0,by-20,0,by+260);gr.addColorStop(0,"rgba(8,10,14,0)");gr.addColorStop(1,"rgba(8,10,14,.62)");c.fillStyle=gr;c.beginPath();c.moveTo(0,by+300);c.lineTo(0,by+470);c.lineTo(1080,by+40);c.lineTo(1080,by-130);c.fill();c.drawImage(P.bruecke,0,by,1080,1120);
   /* dahinter wird es dunkel: der Schatten der Brücke nimmt das Bild mit */
   gr=c.createLinearGradient(540+.368*150,by+288+.93*150,540+.368*560,by+288+.93*560);gr.addColorStop(0,"rgba(6,8,12,0)");gr.addColorStop(1,"rgba(6,8,12,1)");c.fillStyle=gr;c.fillRect(0,by,1080,1120);c.fillStyle="#06080c";c.fillRect(0,by+1100,1080,3000)}
  c.setTransform(d,0,0,d,0,0);var du=ss(.672,.722,s);if(du>0){c.fillStyle="rgba(6,8,12,"+du+")";c.fillRect(0,0,W,H)}
  /* leichte Tiefe: Rand dunkler */
  var v=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.35,W/2,H/2,Math.hypot(W,H)*.56);v.addColorStop(0,"rgba(10,14,20,0)");v.addColorStop(1,"rgba(10,14,20,"+(.38*z).toFixed(3)+")");c.fillStyle=v;c.fillRect(0,0,W,H);
  /* Restnebel, durch den die Kamera steigt */
  var ne=.30*ss(.01,.20,z)*(1-ss(.30,.80,z));if(ne>.01){var i;for(i=0;i<3;i++){var nx=W*(.2+.32*i)+Math.sin(T*.25+i*2)*W*.12,ny=H*(.25+.27*i)+Math.cos(T*.2+i)*H*.08,nr=Math.max(W,H)*(.42+.1*i),h=c.createRadialGradient(nx,ny,0,nx,ny,nr);h.addColorStop(0,"rgba(236,241,244,"+(.40*ne).toFixed(3)+")");h.addColorStop(1,"rgba(236,241,244,0)");c.fillStyle=h;c.fillRect(0,0,W,H)}}}
 /* ---------- Szene 3: Tunnelfahrt, am Ende wird es hell ---------- */
 function tunnel(s){var an=s>.700&&s<.850;zeig(f2,an?ss(.702,.730,s):0);if(!an)return;var q=cl((s-.702)/.145),k=Math.max(W/838,H/1536)*1.02*Math.exp(.50*q*q*(.5+.5*q)),y=mix(H*(hoch()?.625:.56),H*HZ,ss(0,1,q))+bz[1]*5+Math.sin(T*9)*.6;
  VY=Math.min(991*k,Math.max(H-545*k,y));setze(t2,k,0,0,k,445,991,W/2+bz[0]*6+Math.sin(T*1.3)*W*.002,VY)}
 function licht(s){var an=s>.770&&s<.900;zeig(li,an?(s<.842?ss(.770,.796,s):1-ss(.848,.898,s)):0);if(!an)return;var u=cl((s-.770)/.072),ke=Math.hypot(W,H)*.5/44*1.12,k=s<.842?Math.exp(mix(Math.log(.12),Math.log(ke),Math.pow(u,1.25))):ke*mix(1,.42,ss(.842,.898,s));
  li.style.transform="translate3d("+(W/2-200).toFixed(1)+"px,"+(mix(VY||H*HZ,H*HZ,u)-200).toFixed(1)+"px,0) scale("+k.toFixed(4)+")"}
 /* ---------- Szene 4: Sonnenuntergang, Schild ---------- */
 var SG=null;
 function schildmass(){var b=hoch()?Math.min(W*.90,H*.62):Math.min(W*.42,H*.86);SG={b:b,x:hoch()?W/2:W*.735,y:hoch()?Math.max(70,H*.105):H*.15};as.style.width=b+"px";passe()}
 function abend(s){var an=s>.8415;zeig(f3,an?1:0);if(!an)return;var kc=Math.max(W/F.aw,H/F.ah),z=ss(.842,XE,s),kk=kc*(1.02+.10*z),hl=1+.75*(1-ss(.846,.905,s)),fi=hl>1.004?"brightness("+hl.toFixed(3)+")":"";if(f3._f!==fi){f3._f=fi;f3.style.filter=fi}
  setze(t3,kk,0,0,kk,F.aw*.5,F.ah*.47,W/2+bz[0]*4,H*.47+bz[1]*4);
  var p=ss(.878,1.012,s),en=mix(9,1,Math.pow(p,.55)),m=1/en,hx=hoch()?W*.60:W*.56,hy=H*.46,sc=m*(1+.004*Math.sin(T*.7));zeig(as,ss(.878,.900,s));pf.style.transform="scaleY("+ss(.28,.70,m).toFixed(3)+")";
  as.style.transform="translate3d("+(mix(hx,SG.x,(m-1/9)/(1-1/9))-SG.b/2+bz[0]*10).toFixed(2)+"px,"+(mix(hy,SG.y,(m-1/9)/(1-1/9))+bz[1]*8).toFixed(2)+"px,0) scale("+sc.toFixed(4)+")"}
 /* Text auf dem Schild */
 var TXT=(K.dataset.schild||"Dein Ort|nächster Job|unter 5 km").split("|"),ab=$("b",at),al=$(".l",at),ar=$(".r",at);
 function passe(){if(!SG)return;var s=SG.b/1032;at.style.fontSize=(s*100).toFixed(2)+"px";ab.style.transform="none";at.style.setProperty("--k",1);var w=ab.scrollWidth,m=at.clientWidth,w2=al.scrollWidth+ar.scrollWidth+s*46;if(w2>m)at.style.setProperty("--k",(m/w2).toFixed(3));ab.style.transform=w>m?"scale("+Math.max(.45,m/w).toFixed(3)+")":"none"}
 function schildtext(x){at.classList.remove("leer","ruf","tippt");if(x&&x.typ==="tippt"&&x.text){ab.textContent=x.text.slice(0,34);at.classList.add("tippt");al.textContent=ar.textContent=""}
  else if(x&&x.typ==="da"){ab.textContent=x.name;if(x.km===null||x.km===undefined){al.textContent=ar.textContent=""}else{al.textContent=TXT[1];ar.textContent=x.km<5?TXT[2]:((window.FJ_ORT_T||{}).luft||"{km} km").split("{km} km")[0]+x.km+" km"}as.classList.remove("blitz");void as.offsetWidth;as.classList.add("blitz")}
  else{ab.textContent=TXT[0];at.classList.add("leer");al.textContent=TXT[1];ar.textContent="? km"}passe()}
 D.addEventListener("ort",function(e){schildtext(e.detail)});schildtext(null);/* Ort noch vom letzten Aufruf bekannt */window.FJ_ORT&&window.FJ_ORT_MELDE&&window.FJ_ORT_MELDE();
 /* ---------- Ablauf ---------- */
 function bild(s){nebelReihenfolge(s);
  kz.forEach(function(e){var a=+e.dataset.a,b=+e.dataset.e,v=ss(a,a+.020,s)*(1-ss(b-.020,b,s));zeig(e,v);if(v)e.style.transform="translate3d(0,"+((1-ss(a,a+.034,s))*26).toFixed(1)+"px,0)"});
  /* Zähler: läuft nach der Uhr hoch, nicht nach dem Scrollen, damit beim Anhalten immer die richtige Zahl steht */
  if(zb){zz=s>.268&&s<.376?(ruht?1:Math.min(1,zz+dz/.75)):0;var n=Math.max(1,Math.round(zb.dataset.zahl*(1-Math.pow(1-zz,3))));if(zb._n!==n){zb._n=n;zb.textContent=n}}
  zeig(ti,1-ss(.004,.022,s));var v=ss(1.018,1.052,s);if(!unterwegs){/* bleibt für Tastatur und Vorleseprogramm erreichbar, daher nicht visibility */if(tx._v!==v){tx._v=v;tx.style.visibility="visible";tx.style.opacity=v;tx.style.pointerEvents=v>.6?"auto":"none"}tx.style.transform=v<1?"translate3d(0,"+((1-v)*30).toFixed(1)+"px,0)":"none"}
  var w=ss(.150,.185,s)*(1-ss(.990,1.014,s));zeig(sk,w);sk.style.setProperty("--s",(s/XE).toFixed(4));zeig(pk,hoch()?w:ss(.150,.185,s));zeig(hu,ss(.150,.185,s)*(1-ss(.440,.455,s)));
  if(s>.24&&!gezeigt){gezeigt=true;hu.classList.add("ruf")}
  body.classList.toggle("imfilm",s>=.60);body.classList.toggle("mitten",s>.12&&s<.60)}
 function nebelReihenfolge(s){titel(s);nebel(s);oben(s);tunnel(s);licht(s);abend(s)}
 function ziel(){return XE*cl((scrollY-K.offsetTop)/(K.offsetHeight-kb.offsetHeight))}
 function takt(t){raf=0;var dt=Math.min(.05,(t-alt)/1000||.016);alt=t;dz=dt;var z=ziel(),f=1-Math.exp(-dt*11);sz+=(z-sz)*f;if(Math.abs(z-sz)<.00015)sz=z;
  if(!ruht){T+=dt;if(sz>.44&&sz<.74)wy+=dt*557*(1-ss(.636,.650,sz))}
  bz[0]+=(blick[0]-bz[0])*f*.5;bz[1]+=(blick[1]-bz[1])*f*.5;stoss*=Math.exp(-dt*3.2);if(stoss<.01)stoss=0;
  /* ganz nah an der Schrift: kurz vor der Schleifennaht (Bild 276 bis 288 überblendet) anhalten, sonst steht das F doppelt da */
  var naht=sz>.365&&v1&&v1.currentTime>9.02&&v1.currentTime<9.2;lauf(v1,sz<.475&&!naht);lauf(v2,sz>.690&&sz<.855);lauf(v3,sz>.80);
  if(!geholt&&sz>.001)holen();
  if(!v3&&(sz>.05&&v1&&v1.readyState>3||sz>.30))mehr();
  bild(sz);neu=false;an()}
 function an(){if(!raf&&sicht&&!D.hidden&&(!ruht||neu||sz!==ziel()))raf=requestAnimationFrame(takt)}
 function fokus(){var h=$("h2",zl);if(h){h.tabIndex=-1;h.focus({preventScroll:true})}}
 /* Schild gewählt: Lichthupe, dann stehen die Stellen da */
 function ankunft(){unterwegs=false;K.classList.remove("los");zl.scrollIntoView({behavior:"instant"});sz=ziel();neu=true;an();fokus();requestAnimationFrame(function(){requestAnimationFrame(function(){wb.classList.add("weg");wb.style.opacity=0})})}
 $$("[data-los]").forEach(function(b){b.addEventListener("click",function(e){e.preventDefault();if(unterwegs)return;unterwegs=true;K.classList.add("los");as.classList.remove("blitz");void as.offsetWidth;as.classList.add("blitz");setTimeout(function(){wb.classList.remove("weg");wb.classList.add("hin");wb.style.opacity=1},140);setTimeout(function(){wb.classList.remove("hin");ankunft()},520)})});
 /* Sprung aus dem Film heraus: ohne Umweg durch alle Szenen */
 D.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href*='#']");if(!a||a.hasAttribute("data-los")||scrollY>K.offsetHeight||a.pathname!==location.pathname||!a.hash||!D.querySelector(a.hash))return;html.style.scrollBehavior="auto";setTimeout(function(){html.style.scrollBehavior=""},400);if(a.hash==="#jobs")setTimeout(fokus,0)});
 /* Hupe: Druckluft-Horn mit drei Trichtern, direkt im Browser erzeugt (keine Tondatei). Ton gibt es nur nach dem Antippen. */
 var ac=null,hall=null;
 function horn(){var A=window.AudioContext||window.webkitAudioContext;if(!A)return;ac=ac||new A();if(ac.state==="suspended")ac.resume();hornBau(ac,ac.currentTime+.03)}
 function hornBau(c,t){var r=c.sampleRate,i,k;if(!hall){hall=c.createBuffer(2,r*1.5|0,r);for(k=0;k<2;k++){var h=hall.getChannelData(k),y=0;for(i=0;i<h.length;i++){var u=i/r;y+=((Math.random()*2-1)-y)*.34;h[i]=u<.035?0:y*Math.exp(-u*4.6)*(1+(Math.abs(u-.12)<.004?5:0)+(Math.abs(u-.21)<.005?3:0))}}}
  var ein=c.createGain(),hp=c.createBiquadFilter(),fo=c.createBiquadFilter(),tp=c.createBiquadFilter(),ws=c.createWaveShaper(),zu=c.createGain(),kl=c.createConvolver(),nass=c.createGain(),K=new Float32Array(1025);
  for(i=0;i<1025;i++)K[i]=Math.tanh((i/512-1)*2.1);ws.curve=K;hp.type="highpass";hp.frequency.value=130;fo.type="peaking";fo.frequency.value=1150;fo.Q.value=.9;fo.gain.value=6;tp.type="lowpass";tp.Q.value=.6;tp.frequency.value=700;kl.buffer=hall;nass.gain.value=.55;zu.gain.value=.30;
  ein.connect(ws);ws.connect(hp);hp.connect(fo);fo.connect(tp);tp.connect(zu);zu.connect(c.destination);tp.connect(kl);kl.connect(nass);nass.connect(zu);
  [[0,.20],[.36,.98]].forEach(function(q){var a=t+q[0],b=t+q[1];tp.frequency.setValueAtTime(700,a);tp.frequency.linearRampToValueAtTime(3600,a+.055);tp.frequency.setValueAtTime(3600,b);tp.frequency.linearRampToValueAtTime(900,b+.10);
   [185,233.1,277.2].forEach(function(f,n){[-3,4].forEach(function(d){var o=c.createOscillator(),g=c.createGain();o.type="sawtooth";o.detune.value=d+n*1.5;o.frequency.setValueAtTime(f*.95,a);o.frequency.linearRampToValueAtTime(f,a+.06);o.frequency.setValueAtTime(f,b);o.frequency.linearRampToValueAtTime(f*.965,b+.09);
    g.gain.setValueAtTime(0,a);g.gain.linearRampToValueAtTime(.19-.02*n,a+.028+.008*n);g.gain.setValueAtTime(.19-.02*n,b);g.gain.linearRampToValueAtTime(0,b+.09);o.connect(g);g.connect(ein);o.start(a);o.stop(b+.12)})})})}
 hu.hidden=!(window.AudioContext||window.webkitAudioContext);hu.addEventListener("click",function(){hu.classList.remove("ruf");horn();stoss=1;f1.classList.remove("hupt");void f1.offsetWidth;f1.classList.add("hupt");navigator.vibrate&&navigator.vibrate([170,140,620]);an()});
 pk.hidden=false;pk.addEventListener("click",function(){if(gesperrt&&!ruht&&(sz<.475||sz>.690))tipp();else{ruht=!ruht;knopf();if(!ruht)tipp();else laeufe()}alt=performance.now();an()});
 /* PC: Maus schaut sich um. Handy: Neigen, wo der Browser nicht erst fragen muss */
 if(matchMedia("(hover:hover)").matches)K.addEventListener("pointermove",function(e){blick=[-(e.clientX/innerWidth*2-1),-(e.clientY/innerHeight*2-1)]},{passive:true});
 else if(window.DeviceOrientationEvent&&!DeviceOrientationEvent.requestPermission){var n0=null,gz=function(x){return Math.max(-1.4,Math.min(1.4,x))};addEventListener("deviceorientation",function(e){if(e.beta===null||e.gamma===null||!sicht)return;var b=hoch()?e.beta:e.gamma,q=hoch()?e.gamma:e.beta;if(!n0||Math.abs(b-n0[0])>50||Math.abs(q-n0[1])>50)n0=[b,q];n0[0]+=(b-n0[0])*.008;n0[1]+=(q-n0[1])*.008;blick=[-gz((q-n0[1])/11),-gz((b-n0[0])/13)]})}
 addEventListener("scroll",an,{passive:true});D.addEventListener("visibilitychange",function(){alt=performance.now();if(D.hidden)still();else an()});
 new IntersectionObserver(function(e){sicht=e[e.length-1].isIntersecting;alt=performance.now();if(sicht)an();else still()}).observe(K);
 var bw=0,bh=0;function gr(){var w=kb.offsetWidth,h=kb.offsetHeight;if(w===bw&&h===bh)return;bw=w;bh=h;mass();an()}addEventListener("resize",gr);
 gr();sz=ziel();/* erst die Seite, dann der Film: laden beim ersten Scrollen oder Antippen, sonst kurz nach dem Aufbau */
 ["scroll","wheel","touchstart","pointerdown","keydown"].forEach(function(e){addEventListener(e,holen,{passive:true,once:true})});function gleich(){setTimeout(holen,1500)}D.readyState==="complete"?gleich():addEventListener("load",gleich);
 tx.addEventListener("focusin",function(){if(sz<1&&!unterwegs){scrollTo({top:K.offsetTop+K.offsetHeight-kb.offsetHeight,behavior:"instant"});sz=ziel();neu=true;an()}});
 K.classList.add("live");an();D.fonts&&D.fonts.ready.then(function(){mass();an()});
 window.FJKino={stand:function(s,t){ruht=true;if(t!==undefined)T=t;sz=s;bild(s)},los:function(){ruht=false;an()},s:function(){return sz}};
})();

