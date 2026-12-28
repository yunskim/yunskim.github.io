// Short, independent demonstrations for the motion chapter. All positions use SVG units.
(() => {
'use strict';
const ink='#203a34', blue='#176687', rust='#a4471c', green='#246454', muted='#87a397', pale='#e1eee6';
const {sin,cos,PI,sqrt,abs,round}=Math, tau=2*PI;
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const sum=(n,f)=>seq(n,f).join('');
const clip=(v,lo=0,hi=1)=>Math.max(lo,Math.min(hi,v));
const fmt=(v,d=2)=>Number(v.toFixed(d)).toString().replace('-','−');
const text=(x,y,t,c=ink,anchor='middle')=>'<text x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+anchor+'">'+t+'</text>';
const rect=(x,y,w,h,c)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>';
const dot=(x,y,c,r=5)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>';
const path=(d,c,w=2,dash='')=>'<path fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-dasharray="'+dash+'" d="'+d+'"/>';
const line=(x,y,u,v,c=muted,w=1,d='')=>path('M'+x+' '+y+'L'+u+' '+v,c,w,d);
const curve=(x,y,w,h,fn,c,n=120,d='')=>path(sum(n+1,i=>(i?'L':'M')+(x+w*i/n)+' '+(y-h*fn(i/n))),c,2,d);
const lessons={};
lessons.tower=({t,s,hit})=>{
 const row=s[0], mode=s[1], names=['밑동','중간','꼭대기'];
 const value=(i,u)=>[0,(mode===1?-1:1)*sin(tau*u)+(mode===2?1-cos(tau*u):0),3*sin(tau*u)][i];
 const X=i=>72+16*value(i,t),Y=i=>169-66*i;
 let g=line(72,26,72,170,muted,1,'4 3')+line(34,170,131,170,green,4);
 g+=rect(42,171,60,5,'#a9beb4');
 g+='<path fill="#97b7aa" stroke="'+green+'" stroke-width="1.6" d="M62 169L'+(X(1)-7)+' 103L'+(X(2)-4)+' 37h8L'+(X(1)+7)+' 103L82 169Z"/>';
 g+=sum(3,i=>'<path transform="translate('+X(2)+' 37) rotate('+(i*120)+')" d="M-2 -5L-3 -13L0 -26L2 -10L2 -5Z" fill="'+green+'"/>');
 g+=dot(X(2),37,green,9);
 g+=sum(3,i=>dot(X(i),Y(i),row===i?rust:blue,row===i?6:4));
 g+=text(256,23,names[row]+' 위치 (화소)')+line(169,98,345,98)+line(169,37,169,159);
 g+=text(158,48,'3')+text(155,159,'−3')+text(175,178,'0')+text(334,178,'1초');
 g+=curve(169,98,176,17,u=>value(row,u),blue)+line(169+t*176,38,169+t*176,158,rust)+dot(169+t*176,98-17*value(row,t),rust);
 g+=rect(1,231+37*row,358,36,'#f9e4cc');
 if(abs(t*4-round(t*4))<.001)g+=rect(69+58*round(t*4),193,56,147,'#bedfce');
 g+=text(32,219,'초')+sum(5,i=>text(97+i*58,219,fmt(i/4)));
 g+=sum(3,i=>text(32,255+37*i,names[i],i===row?rust:ink)+sum(5,j=>text(97+58*j,255+37*i,fmt(value(i,j/4))))+line(1,230+i*37,359,230+i*37));
 hit((x,y)=>{
   if(y>=193)return [x<68?t:clip(Math.floor((x-68)/58)/4),y<230?row:clip(Math.floor((y-230)/37),0,2)];
   return x<145?[t,clip(round((169-y)/66),0,2)]:[clip((x-169)/176),row];
 });
 return [g,t.toFixed(2)+'초 · '+names[row]+'의 변위 '+fmt(value(row,t))+'화소'];
};

const lab='/examples/motion-lab/';
const spectra=[];
if(window.pumpProbes){
 const data=atob(window.pumpProbes);
 for(let i=0;i<576;i++){
   const u=seq(120,j=>data.charCodeAt(120*i+j));
   const mean=u.reduce((a,b)=>a+b)/120;
   const v=u.map(x=>x-mean);
   const amp=seq(31,k=>{
     let x=0,y=0;
     v.forEach((a,j)=>{x+=a*cos(tau*k*j/120);y+=a*sin(tau*k*j/120)});
     return Math.hypot(x,y)/60;
   });
   spectra.push({v,amp});
 }
}
lessons.map=({root,s,hit})=>{
 const [,point]=root.querySelectorAll('select'),[col,row]=root.querySelectorAll('input');
 const video=root.querySelector('video'),btn=root.querySelector('[data-switch]'),label=root.querySelector('[data-video]');
 const hz=[10,20,0][s[0]],preset=[[9,10],[21,3],[13,14]];
 function show(magnify){
   video.pause();
   video.src=lab+'plant-'+(magnify?hz:'input')+'.mp4';
   video.removeAttribute('poster');
   video.preload='metadata';
   video.load();
   label.textContent=(magnify?hz+' Hz · 20배':'원본')+' · 실제 1초를 8초로 재생';
   btn.textContent=magnify?'원본 보기':'모형 정답 20배 보기';
   root.expanded=magnify;
 }
 btn.disabled=!hz;
 btn.onclick=()=>show(!root.expanded);
 video.onerror=()=>{label.textContent='영상을 읽지 못했습니다.';btn.disabled=false;btn.textContent='다시 시도';btn.onclick=()=>show(root.expanded)};
 if(root.band!==s[0]&&root.expanded)show(Boolean(hz));
 root.band=s[0];
 if(!root.ready){
   root.querySelector('[data-reset]').addEventListener('click',()=>show(false));
   point.addEventListener('input',()=>{const p=preset[point.selectedIndex];if(p){col.value=p[0];row.value=p[1]}});
   for(const a of [col,row])a.addEventListener('input',()=>point.selectedIndex=3,true);
   root.ready=true;
 }
 const x=col.value-1,y=row.value-1;
 hit((a,b)=>{
   if(b<204){row.value=clip(Math.floor(b/11.25)+1,1,18);return [clip(Math.floor(a/11.25)+1,1,32),null,3]}
   if(b>309&&a>67&&a<287)return [null,a<177?0:1];
   return [];
 });
 let g='<image width="360" height="202.5" href="'+lab+'plant.jpg"/>';
 if(!spectra.length)return [g,'지도 자료를 불러오지 못했습니다. 페이지를 다시 열어 주세요.'];
 if(hz){
  g+=rect(0,0,360,203,'#09252888');
  g+=sum(576,i=>{
   const a=spectra[i].amp[hz];
   return a<1?'':rect(i%32*11.25,Math.floor(i/32)*11.25,11.3,11.3,'rgba(255,145,37,'+clip(sqrt(a/55))+')');
  });
 }
 const {v,amp}=spectra[32*y+x];
 const peak=amp.indexOf(Math.max(...amp));
 const scale=Math.max(1,...v.map(abs));
 g+=path('M'+(x*11.25)+' '+(y*11.25)+'h11.25v11.25h-11.25Z','white',2);
 g+=text(180,226,'평균을 뺀 밝기 · ±'+fmt(scale,1)+' DN')+line(12,265,348,265);
 g+=curve(12,265,336,29,u=>v[round(119*u)]/scale,blue,119)+text(21,307,'0초')+text(331,307,'1초');
 g+=line(12,362,348,362)+sum(30,j=>{
   const k=j+1;
   return rect(12+k*11-4,362-48*amp[k]/76,8,48*amp[k]/76,hz===k?rust:blue);
 })+sum(3,i=>text(122+i*110,383,(i+1)*10+' Hz',hz===(i+1)*10?rust:ink,i===2?'end':'middle'));
 return [g,(x+1)+'열 '+(y+1)+'행 · 10 Hz '+fmt(amp[10],1)+' DN / 20 Hz '+fmt(amp[20],1)+' DN. '+(amp[peak]<1?'변화가 작다.':'1–30 Hz 중 '+peak+' Hz가 가장 크다.')];
};

lessons.phase=({t,hit})=>{
 const a=t*PI/4, u=cos(a), v=sin(a);
 const wave=(x,linear)=>linear?cos(x)+a*sin(x):cos(x-a);
 let g=text(87,22,'복소 계수')+text(260,22,'한 주기 · 8화소');
 g+=line(15,88,155,88)+line(84,30,84,181)+'<circle cx="84" cy="88" r="51" stroke="#87a397" fill="none"/>';
 g+=line(135,32,135,178,rust,1,'4 3')+line(84,88,135,88,muted,2,'3 3');
 for(const [x,y,c] of [[135,88+51*a,rust],[84+51*u,88+51*v,blue]])g+=line(84,88,x,y,c,2)+dot(x,y,c);
 g+=line(177,103,347,103)+curve(177,103,170,34,x=>wave(x*tau,true),rust,100,'5 3')+curve(177,103,170,34,x=>wave(x*tau,false),blue);
 g+=text(259,191,'회전 '+fmt(-t*45,1)+'°',blue);
 for(const [i,label,c] of [[0,'회전',blue],[1,'접선',rust]]){
   const y=210+63*i;
   g+=text(29,y+26,label,c);
   g+=sum(224,j=>{
     const light=round(128+60*wave(tau*j/112,i));
     return rect(62+j*1.25,y,1.35,39,'rgb('+light+','+light+','+light+')');
   });
   const peak=174+112*(i?Math.atan(a):a)/tau;
   g+=line(174,y-3,174,y+42,'#667973',1.5,'3 3')+line(peak,y-3,peak,y+42,c,3);
 }
 hit((x,y)=>[y<199&&x<165?clip(Math.atan2(y-88,x-84)*4/PI,0,2):clip((x-174)/14,0,2)]);
 return [g,fmt(t)+'화소 이동 · 회전 반지름 1, 접선까지 거리 '+fmt(Math.hypot(1,a),3)+' (원점 기준)'];
};

// Keep the chosen file in this document. Revoke its blob URL after decoding.
function photo(root,file){
 const ticket=root.ticket=(root.ticket||0)+1;
 const url=file?URL.createObjectURL(file):lab+'plant.jpg';
 const img=new Image(), note=root.querySelector('[data-photo]');
 const fail=()=>{if(ticket===root.ticket)note.textContent='사진을 읽지 못했습니다. 다른 사진을 선택해 주세요.'};
 img.onerror=()=>{if(file)URL.revokeObjectURL(url);fail()};
 img.onload=()=>{
   if(file)URL.revokeObjectURL(url);
   if(ticket!==root.ticket)return;
   try{
     const canvas=document.createElement('canvas');
     canvas.width=320;canvas.height=180;
     const c=canvas.getContext('2d'),ratio=Math.min(img.naturalWidth/320,img.naturalHeight/180);
     c.fillStyle='#fff';c.fillRect(0,0,320,180);
     c.drawImage(img,(img.naturalWidth-320*ratio)/2,(img.naturalHeight-180*ratio)/2,320*ratio,180*ratio,0,0,320,180);
     root.picture=canvas;root.level=-1;
     note.textContent=file?'선택한 사진으로 계산했다.':'';
     root.refresh();
   }catch{fail()}
 };
 img.src=url;
}
lessons.pyramid=({t,s,root})=>{
 if(!root.ready){
   root.ready=true;
   const f=root.querySelector('[type=file]');
   f.onchange=()=>{if(f.files.length)photo(root,f.files[0])};
   root.querySelector('[data-reset]').addEventListener('click',()=>{f.value='';photo(root)});
   photo(root);
 }
 if(!root.picture)return [text(180,150,'원본 사진'),'사진을 불러오면 두 층을 비교할 수 있다.'];
 const master=root.picture;
 if(root.level!==s[0]){
   const small=document.createElement('canvas'),canvas=document.createElement('canvas');
   const factor=2**(1+s[0]);
   // Average down, then interpolate at the original resolution.
   small.width=320/factor; small.height=Math.round(180/factor);
   small.getContext('2d').drawImage(master,0,0,small.width,small.height);
   canvas.width=320; canvas.height=180;
   const c=canvas.getContext('2d');
   c.drawImage(small,0,0,320,180);
   const base=c.getImageData(0,0,320,180),orig=master.getContext('2d').getImageData(0,0,320,180);
   const diff=c.createImageData(320,180),urls=[master.toDataURL(),canvas.toDataURL()];
   for(let i=0;i<diff.data.length;i+=4){
     const d=[0,1,2].reduce((a,j)=>a+orig.data[i+j]-base.data[i+j],0)/3;
     diff.data.fill(128+2*d,i,i+3);diff.data[i+3]=255;
   }
   c.putImageData(diff,0,0);urls.push(canvas.toDataURL());
   Object.assign(root,{urls,level:s[0]});
 }
 const urls=root.urls;
 let g=sum(4,i=>{
   const x=5+i%2*179,y=31+Math.floor(i/2)*144;
   const picture=(src,opacity)=>'<image x="'+x+'" y="'+y+'" width="171" height="96" opacity="'+opacity+'" href="'+src+'"/>';
   return text(x+86,y-8,['원본','흐린 근사','밝기 잔차','복원 '+t+'%'][i])+
     (i===3?picture(urls[1],1)+picture(urls[0],t/100):picture(urls[i],1));
 });
 return [g,'복원 = 근사 + 잔차 × '+fmt(t/100)+' · '+(t===100?'원본과 같다.':'잔차를 더해 세부를 복원해 보자.')];
};

lessons.edge=({s,t,hit})=>{
 const x=s[0]===0?0:t*11,y=s[0]===1?0:-t*11;
 let g='';
 for(const [i,title] of ['긴 세로선','모서리'].entries()){
   const a=92+176*i;
   g+=text(a,22,title)+rect(a-77,35,154,132,pale);
   g+=rect(a-77,i?101+y:35,77+x,i?66-y:132,blue);
   g+=line(a,35,a,167,rust,2,'4 3')+(i?line(a-77,101,a,101,rust,2,'4 3'):'');
   g+=sum(7,j=>line(a+11*(j-3),169,a+11*(j-3),176,ink));
 }
 hit((u,v)=>[clip((s[0]===1?u-(u<180?92:268):101-v)/11,-3,3)]);
 return [g,'가로 '+fmt(x/11)+' · 세로 '+fmt(-y/11)+' (위가 양수). '+(y?'세로선만으로는 세로 이동을 읽지 못한다.':'두 창에서 가로 위치를 비교하자.')];
};

// Fixed-position model, runs/p11/training.json. RMSE in pixels.
const historyXY=[[0.090962, 0.09058], [0.013174, 0.049684], [0.008339, 0.050151], [0.007986, 0.047303], [0.007286, 0.044014], [0.007968, 0.040246], [0.006403, 0.035655], [0.005847, 0.02983], [0.005291, 0.02559], [0.00539, 0.023857], [0.004768, 0.024092], [0.004676, 0.02393], [0.004661, 0.024353], [0.004714, 0.024284], [0.004434, 0.024372], [0.004434, 0.024391], [0.004643, 0.024284], [0.004445, 0.02462], [0.004396, 0.024513], [0.004248, 0.02475], [0.004665, 0.02473], [0.004385, 0.024822], [0.004151, 0.024319], [0.004134, 0.024376], [0.004152, 0.024426], [0.004132, 0.0245], [0.00405, 0.024608], [0.004039, 0.024427], [0.003981, 0.024367], [0.003975, 0.024251], [0.003914, 0.024416], [0.00395, 0.02419], [0.003957, 0.024283], [0.003885, 0.024186], [0.003913, 0.024215], [0.003828, 0.024035], [0.003878, 0.023978], [0.003835, 0.024137], [0.003791, 0.024129], [0.003898, 0.024334], [0.003779, 0.024072], [0.003822, 0.024025], [0.00378, 0.024072], [0.003773, 0.024066], [0.003756, 0.024084], [0.003748, 0.024049], [0.003751, 0.024075], [0.003738, 0.024024], [0.003737, 0.024055], [0.003735, 0.024034], [0.003735, 0.024034]];
lessons.learn=({t,hit})=>{
 const y=v=>192-1500*v;
 let g=text(107,22,'학습 · 실선',blue)+text(254,22,'검증 · 점선',rust);
 for(const v of [0,.05,.1])g+=line(54,y(v),344,y(v))+text(48,y(v)+5,fmt(v),ink,'end');
 g+=sum(6,i=>text(54+i*58,218,i*10));
 g+=line(54+5.8*t,40,54+5.8*t,192,green);
 for(const j of [0,1]){
   const c=j?rust:blue;
   g+=curve(54,192,290,1500,u=>historyXY[round(u*50)][j],c,50,j?'4 3':'');
   g+=dot(54+5.8*t,y(historyXY[t][j]),c);
 }
 hit(x=>[clip(round((x-54)/5.8),0,50)]);
 return [g,t+'회 · 학습 '+historyXY[t][0].toFixed(5)+'화소 / 검증 '+historyXY[t][1].toFixed(5)+'화소'];
};

// [three measured gains, independent static noise], translation-benchmark.csv.
const trials=[[5.489518894083313, 5.538860343322416, 5.469302221367946, 1.3032402992248535], [7.723716002322109, 7.800308701564928, 7.7013569059446345, 1.7536922693252563], [6.196100213406865, 6.235281369037113, 6.17444730106518, 1.246599555015564], [6.65292056592058, 6.736528536494773, 6.605526353078208, 2.0303962230682373], [4.0258239822786, 3.8224968978998746, 3.930155430803032, 0.620650589466095], [7.003418070999306, 7.056858677969076, 6.973078431815543, 1.5424460172653198], [5.067185389844238, 5.229709779590048, 5.032035914632392, 0.9470676779747009], [3.9018573909014203, 13.49881515563671, 17.787367926819382, 0.7681818604469299], [0.995317762785628, 1.01277650526376, 0.9931993194660396, 1.064579725265503], [7.823251187316834, 7.709173087935173, 7.807922349102297, 1.1152868042218094], [6.124186205721501, 6.634490683095562, 6.13220876476515, 1.4136806726455688]];
lessons.bench=({s,hit})=>{
 const a=trials[s[0]],g=a[s[1]],f=[3,5,7][s[1]],noise=a[3];
 const wave=u=>sin(tau*f*u);
 let image=text(90,21,'목표 8배 · 실선',blue)+text(265,21,'측정 '+fmt(g)+'배 · 점선',rust);
 image+=line(16,109,344,109)+curve(16,109,328,36,wave,blue,280)+curve(16,109,328,4.5*g,wave,rust,280,'6 3');
 image+=text(24,208,'0초')+text(330,208,'1초');
 image+=text(12,239,'정지 잡음 '+fmt(noise)+' DN',ink,'start')+rect(14,250,332,14,pale)+rect(14,250,332*noise/2.5,14,green)+text(346,239,'최대 눈금 2.5',green,'end');
 hit(x=>[null,null,clip(Math.floor(x/120),0,2)]);
 return [image,f+' Hz · 목표 0.8화소, 측정 '+fmt(.1*g,3)+'화소. 배율 오차 '+fmt(abs(g-8)*12.5,1)+'%.'];
};

lessons.paths=({t,hit})=>{
 const L=80,R=250,H=172,Y=207;
 const y=Y-H*t, x=L+(R-L)*t;
 const light=d=>round(38+202*Math.exp(-((d/48)**2)));
 const fill=d=>'rgb('+[light(d),light(d),light(d)].join(',')+')';
 let g='<defs><linearGradient id="flow-ramp">'+sum(41,i=>'<stop offset="'+i/40+'" stop-color="'+fill(i*10-200)+'"/>')+'</linearGradient><clipPath id="flow-box"><rect x="39" y="35" width="310" height="172"/></clipPath></defs>';
 g+=text(50,21,'시간 ↑')+text(320,21,'위치 →');
 g+='<g clip-path="url(#flow-box)">'+rect(39,35,310,172,fill(300))+sum(172,i=>rect(R-200-(R-L)*i/H,35+i,400,1.4,'url(#flow-ramp)'))+'</g>';
 g+=line(L,Y,L,35,'#56cffe',3)+line(L,Y,R,35,rust,3)+line(39,y,349,y,'white',2,'4 4');
 g+=dot(L,y,'white',8)+dot(L,y,blue)+dot(x,y,'white',8)+dot(x,y,rust);
 g+=text(17,48,'1초')+text(17,206,'0초')+text(87,241,'고정 위치',blue)+text(262,241,'움직이는 점',rust)+text(87,265,'밝기 '+light(x-L),blue)+text(262,265,'밝기 240',rust);
 hit((a,b)=>[clip((Y-b)/H)]);
 return [g,t.toFixed(2)+'초 · 고정 위치의 밝기 '+light(x-L)+', 표식의 밝기 240.'];
};

lessons.quarter=()=>{
 let g=line(25,80,335,80)+curve(25,80,310,41,u=>cos(tau*u),blue)+curve(25,80,310,41,u=>sin(tau*u),rust,120,'4 3');
 g+=line(25,23,102.5,23,green,2)+line(25,19,25,39)+line(102.5,19,102.5,39);
 return [g+text(64,16,'¼주기')+text(255,23,'실선 cos · 점선 sin')+text(179,141,'한 주기'),''];
};
lessons.readback=()=>[
 text(180,21,'출력 16열  −  3.8  =  입력 12.2열')+line(45,76,315,76,green,2)
 +line(99,42,99,76,rust,2)+dot(99,76,rust)+dot(45,76,blue)+dot(315,76,blue)
 +text(99,36,'12.2',rust)+text(45,104,'12열')+text(315,104,'13열')
 +text(72,65,'0.2')+text(216,65,'0.8')+text(180,133,'100 × 0.8 + 150 × 0.2 = 110',blue),''];
lessons.blur=({t})=>{
 let a=seq(19,i=>Number(i===9));
 const strip=y=>sum(19,i=>{
   const c=round(30+220*a[i]);
   return rect(10+18*i,y,17.8,35,'rgb('+c+','+c+','+c+')');
 });
 let g=text(180,20,'원본에서 다시 읽기')+strip(29);
 for(let i=0;i<t;i++)a=a.map((v,j)=>(2*v+(a[j-1]||0)+(a[j+1]||0))/4);
 g+=text(180,95,'직전 결과에서 다시 읽기')+strip(105);
 return [g,t+'회 왕복 · 가운데 남은 밝기 '+fmt(100*a[9],1)+'%'];
};

lessons.route=({s})=>{
 const steps=[
  [2,'원래 좌표','공간 피라미드','밝기 변화에 이득 적용','변화량을 원본에 더하기'],
  [2,'원래 좌표','방향별 복소 계수','국소 위상 바꾸기','복소 대역을 다시 합성'],
  [1,'원래 좌표','두 방향의 Riesz 성분','주된 방향과 위상 조절','실수 대역을 다시 합성'],
  [0,'큰 움직임부터 정렬','정렬한 영역에서 분해','작은 변화만 키우기','원래 좌표로 복귀'],
  [1,'두 프레임','모양과 외관 특징 학습','모양의 차이를 조절','디코더가 영상 생성']
 ][s[0]];
 return [sum(4,i=>{
   const y=6+58*i,chosen=i===steps[0];
   return rect(8,y,344,47,chosen?'#fbe4cd':pale)+text(49,y+29,['입력','분해','변경','합성'][i],chosen?rust:green)+text(217,y+29,steps[i+1],chosen?rust:ink)+(i<3?line(180,y+47,180,y+58):'');
 }),'주목할 계산 · '+steps[steps[0]+1]];
};
lessons.pipe=()=>{
 const marks=[28,82,136];
 let g=rect(14,60,175,44,'#abc7c4')+rect(14,65,175,7,pale)+rect(113,51,21,62,green);
 for(const [i,y] of marks.entries())g+=line(12,y,222,y,i===1?blue:rust,2,'5 3')+dot(123,y,i===1?blue:rust)+text(235,y+6,['위 9.6화소','정지 중심','아래 9.6화소'][i],i===1?blue:rust,'start');
 return [g+line(210,28,210,136,green,2),''];
};

// Show synchronized frames from a 4 by 3 sheet without a video seek.
function still(key,t,y=28){
 return '<svg x="0" y="'+y+'" width="360" height="202.5" overflow="hidden" viewBox="'+(400*(t%4))+' '+(225*Math.floor(t/4))+' 400 225"><image width="1600" height="675" href="'+lab+'lab-'+key+'.jpg"/></svg>';
}
function pair(a,b,t,title,other){
 return text(180,20,title)+still(a,t)+text(180,254,other)+still(b,t,260);
}
lessons.field=({s,t,root})=>{
 const d=window.motionField,k=s[0],h=s[1]?20:10;
 if(!d)return ['', '자료를 불러오지 못했습니다. 새로고침해 주세요.'];
 if(k===7){
  const values=h===10?'A 가로 14.029 · 정답 11.983':'B 세로 10.879 · 정답 9.265';
  return [pair('out'+h,'target'+h,t,'⑧ 재구성 · '+h+' Hz','합성 정답 · 20배'),t+'번 화면 · 120장에서 다시 잰 진폭 · '+values+'화소'];
 }
 const key=['input','diff','gx','gy','input','input','input'][k];
 let g=pair(key,'input',t,root.querySelector('select').selectedOptions[0].text,'같은 시각의 원본');
 const grid=d['grid'+(k===4?'raw':h)][t];
 if(k>=4&&k<=6)g+=sum(grid.length/2,i=>{
   const x=9+i%20*18,y=37+Math.floor(i/20)*18,m=k===6?19*.45:22;
   const u=grid[2*i]*m/100,v=grid[2*i+1]*m/100;
   if(Math.hypot(u,v)<1)return '';
   return '<g transform="translate('+x+' '+y+') rotate('+Math.atan2(v,u)*180/PI+')">'+line(0,0,Math.hypot(u,v),0,'#ffcf64',2)+path('M-3 -3L0 0L-3 3','#ffcf64',1.6).replace('<path','<path transform="translate('+Math.hypot(u,v)+' 0)"')+'</g>';
 });
 const [x,y]=d[k===4?'raw':h][t],m=k===6?19:1;
 return [g,t+'번 · '+(k<4?['첫 장과 비교','밝기 차이 ×6','오른쪽 기울기','아래쪽 기울기'][k]:(k===4?'전체':h+' Hz')+(k===6?' 추가 이동':' 추정')+' · 영역 중앙값 A 가로 '+fmt(x*m,3)+' / B 세로 '+fmt(y*m,3)+'화소'+(k===4||k===5?' (화살표 길이 약 49배)':''))];
};

lessons.spill=({t,hit})=>{
 const d=.4+.2*t,v=round(102+51*t);
 hit(x=>[clip(((x-130)/100-.4)*5,1,5)]);
 const g=sum(3,i=>{
   const y=i*92;
   const vals=[255,i===0?153:Math.min(v,255),i===2?Math.max(0,v-255):0];
   return text(180,y+18,['입력 · 1배','밝기 덧셈 · '+fmt(t)+'배','실제 이동 · '+fmt(t)+'배'][i])
    +sum(3,j=>rect(30+100*j,y+26,99,36,'rgb('+Array(3).fill(vals[j]).join(',')+')')+text(80+j*100,y+81,vals[j]))
    +line(30,y+63,330,y+63)+line(30,y+25,330,y+25)
    +(i===1?'':line(i?130+d*100:190,y+22,i?130+d*100:190,y+66,rust,3));
 });
 return [g,'가운데 계산값 '+v+' · '+(v>255?'255에서 잘림 · 오른쪽 정답 '+(v-255):'두 결과가 같다.')];
};

lessons.spectrum=({s,t})=>{
 const j=s[0];
 return [text(180,20,'선택한 무늬')+still('part'+j,t)+text(180,254,s[1]?'원본':'원본 − 이전 무늬 + 옮긴 무늬')+still(s[1]?'input':'mix'+j,s[1]?0:t,260),
 (j%2?'아래':'오른쪽')+' '+t+'화소 · '+(s[1]?'아래는 원본':t?'선택한 무늬만 이동':'원본과 일치')];
};

lessons.temporal=({t,s})=>{
 const h=s[0]?20:10;
 const g=sum(3,i=>text(180,i*90+17,['원본','큰 무늬','가는 무늬'][i])+sum(3,j=>'<g transform="translate('+j*121+' '+(23+i*90)+') scale(.323)">'+still(['input','low','high'][i],(t+11+j)%12,0)+'</g>'));
 return [g+text(180,288,t+'번 · '+h+' Hz')+still(s[1]===3?'input':['coarse','fine','all'][s[1]]+h,t,293),
 t+'번 · '+['큰 무늬만','가는 무늬만','두 층 모두','원래대로'][s[1]]+(s[1]===3?' 합성':' · 선택한 변화량 ×5')];
};

lessons.predict=({t,s})=>{
 const data=window.pumpEpochs;
 if(!data)return ['', '학습 기록을 읽지 못했습니다. 새로고침해 주세요.'];
 const i=s[0],a=data.xy[i][t],b=data.xy[3][t];
 function arrow([u,v],y){
   const n=Math.hypot(u,v)*108;
   return '<g transform="translate(180 '+y+') rotate('+Math.atan2(v,u)*180/PI+')">'+dot(0,0,'white',3)+line(0,0,n,0,'#ffcf64',3)+(n>4?path('M'+(n-6)+' -5L'+n+' 0L'+(n-6)+' 5','#ffcf64',3):'')+'</g>';
 }
 return [pair('predict'+i,'predict3',t,'예측 · '+data.epochs[i]+'회 학습','정답 · 같은 시각')+arrow(a,194)+arrow(b,426),
 t+'번 · 가로·세로 예측 '+a.map(v=>fmt(v,3)).join(', ')+'화소 · 정답 '+fmt(b[0],3)+', 0화소'];
};

lessons.methods=({s,t})=>{
 const files=['source','coord','brightness','angle'],names=['원본','좌표','밝기','위상'];
 const a=s[0]+1,b=s[1];
 return [pair(files[a],files[b],t,names[a],names[b])+line(155,28,155,230,'#ffcf64',1,'4 4')+line(155,260,155,462,'#ffcf64',1,'4 4'),t+'번 · '+names[a]+' / '+names[b]+' · 10 Hz 목표 5배'];
};

lessons.gaussian=({s,t,hit})=>{
 const hz=s[0]?20:10;
 const values=s[0]?'9.265 / 10.879 / 9.401':'11.983 / 14.029 / 12.054';
 hit(x=>[round(11*clip(x/432))]);
 const frame='<image x="'+(-432*(t%4))+'" y="'+(-540*Math.floor(t/4))+'" width="1728" height="1620" href="'+lab+'lab-three'+hz+'.jpg"/>';
 return ['<svg width="432" height="540" overflow="hidden">'+frame+'</svg>',t+'번 · '+hz+' Hz · 진폭(화소) '+values];
};

const pump = window.pumpTrace;
const noPump = ['', '펌프 자료를 읽지 못했습니다. 연결을 확인하고 새로고침해 주세요.'];
function vector(x,y,u,v,c=rust){
 const r=Math.hypot(u,v);
 if(r<.5)return dot(x,y,c,2);
 const a=Math.min(r*.5,5);
 return '<g transform="translate('+x+' '+y+') rotate('+Math.atan2(v,u)*180/PI+')">'+line(0,0,r,0,c,2)+path('M'+(r-a)+' -'+a+'L'+r+' 0L'+(r-a)+' '+a,c,2)+'</g>';
}
lessons.trace=({t,hit})=>{
 if(!pump)return noPump;
 hit(x=>[round(11*clip(x/360))]);
 const [u,v]=pump.raw[t],a=pump.patch[0][2][2],b=pump.patch[t][2][2];
 const g=sum(2,j=>text(90+j*180,19,j?t+'번':'첫 장')+sum(25,i=>{
  const x=5+180*j+i%5*34,y=30+Math.floor(i/5)*34,n=pump.patch[j?t:0][Math.floor(i/5)][i%5];
  return rect(x,y,34,34,'rgb('+[n,n,n]+')')+text(x+17,y+22,n,n<125?'white':'black');
 })+'<rect x="'+(73+j*180)+'" y="98" width="34" height="34" fill="none" stroke="#ed802a" stroke-width="3"/>');
 return [g+text(180,226,'가로 기울기 '+pump.gx+' · 세로 기울기 '+pump.gy)+line(94,261,266,261,muted,1,'4 3')+dot(180,261,blue,3)+vector(180,261,80*u,80*v),
 t+'번 · 밝기 '+a+' → '+b+' · 한 칸만 보면 가로 '+fmt((a-b)/pump.gx,3)+'화소 · 이웃을 모으면 가로 '+fmt(u,3)+', 세로 '+fmt(v,3)+'화소'];
};

lessons.atlas=({s,t,hit})=>{
 if(!pump)return noPump;
 hit(x=>[round(11*clip(x/360))]);
 const h=s[0]?20:10,d=pump[h],grid=d.grid[t];
 const titles=['밝기 진폭 · DN','순간 변위 · 방향과 거리','순간 변위 · 길이만'];
 let peak=0;
 const g=sum(3,j=>{
  const top=j*170+23;
  return text(180,top-5,titles[j])+'<image x="52" y="'+top+'" width="256" height="144" opacity=".55" href="'+lab+'plant.jpg"/>'+
  sum(220,i=>{
   const a=i%20,b=Math.floor(i/20),x=52+(a+.5)*12.8,y=top+(b+.5)*12.8;
   const [u,v]=grid[b][a],m=Math.hypot(u,v);
   peak=Math.max(peak,m);
   if(j===1)return m<.045?'':vector(x,y,12.8*u,12.8*v,'#602400');
   const radius=clip(j?m:d.light[b][a]/25)*6;
   return radius<.38?'':dot(x,y,j?blue:rust,radius);
  });
 });
 return [g,h+' Hz · '+t+'번 · 격자에서 가장 긴 변위 '+fmt(peak,3)+'화소'];
};

lessons.signals=({s,t,hit})=>{
 if(!pump)return noPump;
 const j=s[0],h=s[1]?20:10,a=pump.records[j],b=pump[h].signal[j],z=pump.spectrum[j];
 hit(x=>[round(11*clip((x-26)/308))]);
 function wave(series,y,title,c){
  return text(180,y-37,title,c)+line(26,y,334,y)+line(26+28*t,y-30,26+28*t,y+30,muted)+
   path(sum(12,i=>(i?'L':'M')+(26+28*i)+' '+(y-series[i]*40)),c)+dot(26+28*t,y-series[t]*40,c,4)+
   text(26,y+38,'0')+text(330,y+38,'11');
 }
 const u=b[t];
 const g=wave(a,56,'검출한 변위 · 화소',blue)+text(180,119,'주파수별 진폭 · 화소')+
 sum(30,i=>rect(28+i*10,173-68*z[i],8,68*z[i],i+1===h?rust:blue))+
 line(26,173,330,173)+sum(3,i=>text(122+i*100,193,(i+1)*10+' Hz'))+
 wave(b,260,h+' Hz만 남긴 변위 · 화소',rust)+text(90,349,j?'B 세로':'A 가로')+
 line(190,346,300,346,muted)+line(245,308,245,398,muted)+vector(245,346,j?0:u*68,j?u*68:0);
 return [g,t+'번 · 검출 '+fmt(a[t],3)+' → '+h+' Hz 선택 '+fmt(u,3)+'화소 · 이 주파수의 진폭 '+fmt(z[h-1],3)+'화소'];
};

lessons.paint=({s,t,hit})=>{
 if(!pump)return noPump;
 hit(x=>[round(11*clip(x/360))]);
 const {rows,delta,pos,base,window:patch,rgb}=pump.render[t],k=s[0]-1;
 const color=v=>'rgb('+v.join(',')+')';
 const x=26+(pos[0]-200)*7;
 let g=text(180,19,'원본 · 228행')+sum(2,j=>sum(45,i=>rect(22.5+i*7,29+j*64,7.1,24,color(rows[j][i]))));
 g+=vector(180,92,x-180,-38)+text(180,137,'출력 · 222열 228행')+text(180,164,'원본 '+fmt(pos[0],3)+'열 '+fmt(pos[1],3)+'행');
 const X=31+42*(pos[0]-base[0]),Y=199+42*(pos[1]-base[1]);
 g+=sum(16,i=>{
   const a=i%4,b=Math.floor(i/4),v=patch[b][a],n=v[k];
   return rect(10+42*a,178+42*b,42,42,k<0?color(v):'rgb('+[n,n,n]+')')+
    (k<0?'':text(31+42*a,205+42*b,n,n<125?'white':'black'));
 });
 g+=line(X-10,Y,X+10,Y,'#ff8020',3)+line(X,Y-10,X,Y+10,'#ff8020',3)+
 text(268,211,'보간한 한 칸')+rect(236,229,64,64,color(rgb))+text(268,320,k<0?rgb.join(' · '):['빨강 ','초록 ','파랑 '][k]+rgb[k]);
 return [g,t+'번 · 추가 이동 가로 '+fmt(delta[0],3)+', 세로 '+fmt(delta[1],3)+'화소 · 출력 RGB '+rgb.join(', ')];
};

lessons.audit=({s,hit})=>{
 const k=s[0],v=[k ? .595 : .735, k ? 12.054 : 14.029],ref=[.6,11.983];
 hit(()=>[null,1-k]);
 const g=sum(2,i=>{
   const y=12+i*158,w=245/(i?15:.85),end=86+w*ref[i];
   return text(180,y+12,i?'⑨ 출력 · 정답 영상과 비교':'③ 검출 · 모형과 비교')+
    sum(2,j=>{
      const n=j?v[i]:ref[i],top=y+30+j*43;
      return text(42,top+19,j?'측정':'기준')+rect(86,top,n*w,26,j?rust:green)+text(94,top+19,n.toFixed(3),'white','start');
    })+line(end,y+25,end,y+106,ink,2,'4 3')+text(180,y+132,'절대 오차 '+abs(v[i]-ref[i]).toFixed(3)+'화소');
 });
 return [g,(k?'적용 후':'적용 전')+' · 검출 '+v[0]+' / 기준 0.600 · 출력 '+v[1]+' / 기준 11.983화소'];
};

for(const root of document.querySelectorAll('[data-lesson]')){
 const q=tag=>root.querySelector(tag),svg=q('svg'),range=q('input'),selects=[...root.querySelectorAll('select')];
  root.refresh=draw; const play=q('[data-play]'),reset=q('[data-reset]'),status=q('.animation-status');
 const initial=selects.map(s=>s.selectedIndex);
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let pick,frame=0,last=0;
 function stop(){
   cancelAnimationFrame(frame);frame=0;
   if(play){play.textContent='재생';play.setAttribute('aria-pressed','false')}
   status.setAttribute('aria-live','polite');
 }
 function draw(){
   const [image,msg]=lessons[root.dataset.motion]({root,t:range?Number(range.value):0,s:selects.map(s=>s.selectedIndex),hit:f=>{pick=f}});
   svg.innerHTML=image;status.textContent=msg;
   for(const picture of svg.querySelectorAll('image[href*="lab-"]')){
     picture.onerror=()=>{
       if(!picture.isConnected)return;
       stop();status.textContent='그림을 불러오지 못했습니다. 연결을 확인하고 처음으로를 눌러 주세요.';
     };
   }
   if(pick){svg.style.touchAction='pan-y';svg.style.cursor='pointer'}
 }
 function change(){stop();draw()}
 function tick(now){
   if(now-last>=(reduce.matches?260:range.max==="11"?145:50)){
     range.value=+range.value>=+range.max?range.min:Math.min(+range.max,+range.value+Math.max(+range.step||0,(+range.max- +range.min)/(reduce.matches?12:80)));
     draw();last=now;
   }
   frame=requestAnimationFrame(tick);
 }
 if(play)play.onclick=()=>{
   if(frame)return stop();
   status.setAttribute('aria-live','off');play.textContent='정지';play.setAttribute('aria-pressed','true');
   last=performance.now();frame=requestAnimationFrame(tick);
 };
 if(reset)reset.onclick=()=>{
   selects.forEach((s,i)=>s.selectedIndex=initial[i]);
   for(const r of root.querySelectorAll('input[type=range]'))r.value=r.defaultValue;
   change();
 };
 function point(e){
   if(!pick)return;
   const {x,y}=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
   const [v,...indices]=pick(x,y);
   if(range&&v!=null)range.value=v;
   indices.forEach((i,j)=>{if(i!=null)selects[j].selectedIndex=i});
   change();
 }
 svg.onpointerdown=e=>{if(pick){svg.setPointerCapture(e.pointerId);point(e)}};
 svg.onpointermove=e=>{if(root.dataset.motion!=='audit'&&svg.hasPointerCapture(e.pointerId))point(e)};
 for(const s of selects)s.onchange=change;
 if(root.dataset.motion==='field'){
   range.defaultValue='3';range.value=3;
   const labels=['① 원본','② 밝기 차이','③ 가로 기울기','③ 세로 기울기','③ 두 방향 추정','④·⑤ 주파수 선택','⑥ 추가 이동','⑦·⑧ 재구성·정답'];
   labels.forEach((v,i)=>selects[0].options[i].text=v);
   selects[1].onchange=()=>{range.value=selects[1].selectedIndex?2:3;change()};
 }
 for(const r of root.querySelectorAll('input[type=range]'))r.oninput=change;
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
 if(play)new IntersectionObserver(entries=>{if(!entries[0].isIntersecting)stop()}).observe(root);
 change();
}
})();

// Use the published plot itself, including its ticks, for a closer reading.
for(const [file,labels,bounds] of [
 ['motion.svg',['원본','밝기 확대','정답'],[0,248,484,720]],
 ['motion-compare.svg',['입력','밝기','위상','정답'],[0,214,381,549,720]]
]){
 const img=document.querySelector('img[src$="/'+file+'"]');
 if(!img)continue;
 const group=document.createElement('details');
 group.className='book-animation';group.dataset.motion='detail';
 group.innerHTML='<summary>그래프 하나씩 크게 보기</summary><div class="animation-controls"><label>그래프 <select>'+labels.map(x=>'<option>'+x+'</option>').join('')+'</select></label></div><div class="motion-detail"></div><p class="animation-status">가로는 위치(화소), 아래로 갈수록 나중 시각(초)이다.</p>';
 const select=group.querySelector('select'),large=img.cloneNode();
 large.removeAttribute('id');large.removeAttribute('width');large.removeAttribute('height');
 group.querySelector('.motion-detail').append(large);
 function show(){
  const i=select.selectedIndex,w=bounds[i+1]-bounds[i];
  large.style.width=72000/w+'%';large.style.marginLeft=-100*bounds[i]/w+'%';
  large.alt=labels[i]+' 시간과 위치 단면';
 }
 select.onchange=show;show();
 (img.closest('figure')||img.parentElement).after(group);
}
