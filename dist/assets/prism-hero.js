/* Original, visual-only abstract brand mesh. Dependency-free canvas projection. */
const stage=document.getElementById('prismStage'), viewport=document.getElementById('prismViewport');
const canvas=document.getElementById('prismCanvas'), fallback=document.getElementById('prismFallback');
const controls=document.getElementById('prismControls');
const ctx=canvas?.getContext('2d',{alpha:true});
if(ctx&&stage&&viewport){
 const TAU=Math.PI*2, reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const faceColors=['#a3dbfb','#6ab2e7','#5286d8','#3556aa','#4a97c4','#d1f6ff'];
 const faces=[];
 const hex=(radius,z)=>Array.from({length:6},(_,i)=>{const a=-Math.PI/2+i*TAU/6;return [radius*Math.cos(a),radius*Math.sin(a),z]});
 function quad(a,b,c,d,color,edge=true){faces.push({v:[a,b,c,d],color,edge})}
 // Beveled hollow hexagonal prism, not an actual catalog model.
 const fO=hex(1.09,.21),fI=hex(.61,.21),mO=hex(1.16,.13),mI=hex(.55,.13), bO=hex(1.16,-.21),bI=hex(.55,-.21);
 for(let i=0;i<6;i++){
  const n=(i+1)%6,col=faceColors[i];
  quad(fO[i],fO[n],fI[n],fI[i],col);
  quad(mO[i],mO[n],fO[n],fO[i],'#75a9d8');
  quad(fI[i],fI[n],mI[n],mI[i],'#6785b3');
  quad(bO[i],bO[n],mO[n],mO[i],'#42679e');
  quad(mI[i],mI[n],bI[n],bI[i],'#1f4875');
  quad(bI[i],bI[n],bO[n],bO[i],'#315583');
 }
 const rotate=(v,x,y,z=0)=>{let [a,b,c]=v;let d=b*Math.cos(x)-c*Math.sin(x),e=b*Math.sin(x)+c*Math.cos(x);b=d;c=e;d=a*Math.cos(y)+c*Math.sin(y);e=-a*Math.sin(y)+c*Math.cos(y);a=d;c=e;return [a*Math.cos(z)-b*Math.sin(z),a*Math.sin(z)+b*Math.cos(z),c]};
 const cube=[];for(let i=0;i<8;i++){const u=[(i&1?1:-1)*.233,(i&2?1:-1)*.233,(i&4?1:-1)*.233];cube.push(rotate(u,.56,-.68,0).map((v,j)=>v+(j===2?.18:0)))}
 const cf=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]];
 cf.forEach((f,i)=>faces.push({v:f.map(k=>cube[k]),color:['#91d5f8','#e7fcff','#a2d9f9','#6ba5e3','#4c7fc9','#bddffb'][i],edge:true}));
 const rgb=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
 const mix=(color,amount)=>'rgb('+rgb(color).map(v=>Math.max(0,Math.min(255,Math.round(v*amount)))).join(',')+')';
 function shading(v){const [a,b,c]=v,u=b.map((n,i)=>n-a[i]),w=c.map((n,i)=>n-a[i]);const normal=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const length=Math.hypot(...normal)||1;return .72+.34*Math.abs((normal[0]*-.45+normal[1]*-.65+normal[2]*.61)/length)}
 let mode='solid',w=1,h=1,dpr=1,rx=.12,ry=-.28,goalX=rx,goalY=ry,baseX=rx,baseY=ry,drag=null,hovering=false,visible=true,frame=0,last=0;
 const clamp=(n,min,max)=>Math.max(min,Math.min(max,n));
 function resize(){const r=viewport.getBoundingClientRect();if(!r.width||!r.height)return;w=r.width;h=r.height;dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);draw(performance.now());wake()}
 function draw(now){
  const light=document.body.classList.contains('light');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);
  const scale=Math.min(w*.33,h*.375), center=[w/2,h/2+2], bob=reduced.matches?0:Math.sin(now*.0012)*3;
  const project=v=>{const p=rotate(v,rx,ry);const k=4.8/(4.8-p[2]);return {p,x:center[0]+p[0]*scale*k,y:center[1]+p[1]*scale*k+bob}};
  const shadow=ctx.createRadialGradient(center[0],center[1]+scale*.98,0,center[0],center[1]+scale*.98,scale*.88);
  shadow.addColorStop(0,light?'rgba(26,67,125,.18)':'rgba(72,155,242,.21)');shadow.addColorStop(1,'rgba(40,100,170,0)');ctx.save();ctx.translate(center[0],center[1]+scale*.98);ctx.scale(1,.29);ctx.translate(-center[0],-(center[1]+scale*.98));ctx.fillStyle=shadow;ctx.fillRect(center[0]-scale,center[1],scale*2,scale*2);ctx.restore();
  const rendered=faces.map(f=>{let v=f.v.map(project);return {v,color:f.color,z:v.reduce((a,b)=>a+b.p[2],0)/v.length}}).sort((a,b)=>a.z-b.z);
  ctx.lineJoin='round';
  for(let f of rendered){
   ctx.beginPath();f.v.forEach((v,i)=>i?ctx.lineTo(v.x,v.y):ctx.moveTo(v.x,v.y));ctx.closePath();
   if(mode==='solid'){
    let intensity=shading(f.v.map(v=>v.p));let grad=ctx.createLinearGradient(f.v[0].x,f.v[0].y,f.v[2].x+.001,f.v[2].y+.001);
    grad.addColorStop(0,mix(f.color,intensity*1.08));grad.addColorStop(1,mix(f.color,intensity*.89));ctx.fillStyle=grad;ctx.fill();ctx.strokeStyle=light?'rgba(48,83,140,.18)':'rgba(207,239,255,.17)';ctx.lineWidth=.85;ctx.stroke()
   }else{ctx.fillStyle=light?'rgba(42,112,175,.028)':'rgba(125,201,255,.022)';ctx.fill();ctx.strokeStyle=light?'rgba(30,104,181,.60)':'rgba(153,221,255,.70)';ctx.lineWidth=1.15;ctx.stroke()}
  }
  if(mode==='wireframe'){const keys=new Set();for(let {v} of rendered)for(const p of v){const k=p.x.toFixed(1)+','+p.y.toFixed(1);if(keys.has(k))continue;keys.add(k);ctx.beginPath();ctx.arc(p.x,p.y,1.7,0,TAU);ctx.fillStyle=light?'#2b73a9':'#b7e7ff';ctx.fill()}}
 }
 function wake(){if(!frame&&visible&&!document.hidden)frame=requestAnimationFrame(loop)}
 function loop(now){frame=0;if(!visible||document.hidden)return;
  const dt=Math.min(.05,(now-last)/1000||.016);last=now;
  let idle=!drag&&!hovering&&!reduced.matches, tx=goalX+(idle?Math.sin(now*.0008)*.055:0),ty=goalY+(idle?Math.cos(now*.00065)*.10:0);
  const ease=reduced.matches?1:1-Math.exp(-dt*10);rx+=(tx-rx)*ease;ry+=(ty-ry)*ease;draw(now);
  if(!reduced.matches||drag||Math.abs(tx-rx)+Math.abs(ty-ry)>.001)wake()
 }
 function pointerPos(e){const r=canvas.getBoundingClientRect();return [(e.clientX-r.left)/Math.max(1,r.width)-.5,(e.clientY-r.top)/Math.max(1,r.height)-.5]}
 canvas.addEventListener('pointerenter',e=>{hovering=e.pointerType==='mouse';wake()});
 canvas.addEventListener('pointermove',e=>{if(drag){goalY=drag.ry+(e.clientX-drag.x)*.008;goalX=clamp(drag.rx+(e.clientY-drag.y)*.008,-1.05,1.05);baseX=goalX;baseY=goalY}else if(e.pointerType==='mouse'&&!reduced.matches){const [x,y]=pointerPos(e);goalX=clamp(baseX+y*.38,-1.05,1.05);goalY=baseY+x*.46}wake()});
 canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={x:e.clientX,y:e.clientY,rx:goalX,ry:goalY};canvas.setPointerCapture(e.pointerId);stage.classList.add('dragging');wake()});
 function stopDrag(){if(!drag)return;drag=null;stage.classList.remove('dragging');wake()}
 canvas.addEventListener('pointerup',stopDrag);canvas.addEventListener('pointercancel',stopDrag);canvas.addEventListener('lostpointercapture',stopDrag);
 canvas.addEventListener('pointerleave',()=>{hovering=false;if(!drag){goalX=baseX;goalY=baseY}wake()});
 canvas.addEventListener('keydown',e=>{const shifts={ArrowLeft:[0,-.12],ArrowRight:[0,.12],ArrowUp:[-.12,0],ArrowDown:[.12,0]};if(!shifts[e.key])return;e.preventDefault();goalX=baseX=clamp(baseX+shifts[e.key][0],-1.05,1.05);goalY=baseY+=shifts[e.key][1];wake()});
 document.querySelectorAll('[data-prism-mode]').forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.prismMode;stage.dataset.mode=mode;document.querySelectorAll('[data-prism-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.prismMode===mode)));wake()}));
 document.getElementById('prismReset').onclick=()=>{baseX=goalX=.12;baseY=goalY=-.28;wake()};
 new ResizeObserver(resize).observe(viewport);
 new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible){resize();wake()}else if(frame){cancelAnimationFrame(frame);frame=0}}).observe(viewport);
 new MutationObserver(()=>{draw(performance.now());wake()}).observe(document.body,{attributes:true,attributeFilter:['class']});
 reduced.addEventListener('change',()=>{draw(performance.now());wake()});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)wake()});
 fallback.hidden=true;canvas.hidden=false;controls.hidden=false;stage.dataset.mode='solid';stage.classList.add('prism-ready');resize();wake();
}
