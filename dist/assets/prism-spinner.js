/* Original Prism brand symbol: symmetric two-sided visual geometry, automatic rotation. */
const stage=document.getElementById('prismStage'),viewport=document.getElementById('prismViewport'),canvas=document.getElementById('prismCanvas'),fallback=document.getElementById('prismFallback');
const ctx=canvas?.getContext('2d',{alpha:true});
if(ctx&&stage&&viewport){
 const TAU=Math.PI*2,reduced=matchMedia('(prefers-reduced-motion: reduce)'),faces=[];
 const palette=['#b3eeff','#6ab2e7','#416bd1','#3557ac','#55b5dc','#d1f6ff'];
 const ring=(r,z)=>Array.from({length:6},(_,i)=>{const a=-Math.PI/2+i*TAU/6;return [r*Math.cos(a),r*Math.sin(a),z]});
 const quad=(a,b,c,d,color)=>faces.push({v:[a,b,c,d],color});
 // Identical beveled front and rear faces; curved rotation exposes both.
 const aO=ring(1.09,.23),aI=ring(.60,.23),aEdgeO=ring(1.16,.15),aEdgeI=ring(.54,.15);
 const bO=ring(1.09,-.23),bI=ring(.60,-.23),bEdgeO=ring(1.16,-.15),bEdgeI=ring(.54,-.15);
 for(let i=0;i<6;i++){const n=(i+1)%6,col=palette[i],back=palette[(5-i+6)%6];
  quad(aO[i],aO[n],aI[n],aI[i],col);quad(bO[i],bO[n],bI[n],bI[i],back);
  quad(aEdgeO[i],aEdgeO[n],aO[n],aO[i],'#75aed8');quad(bEdgeO[i],bEdgeO[n],bO[n],bO[i],'#75aed8');
  quad(aI[i],aI[n],aEdgeI[n],aEdgeI[i],'#7897c3');quad(bI[i],bI[n],bEdgeI[n],bEdgeI[i],'#7897c3');
  quad(bEdgeO[i],bEdgeO[n],aEdgeO[n],aEdgeO[i],'#4e83d3');
  quad(aEdgeI[i],aEdgeI[n],bEdgeI[n],bEdgeI[i],'#294d83');
 }
 const rotate=(v,x,y)=>{let [a,b,c]=v;const d=b*Math.cos(x)-c*Math.sin(x),e=b*Math.sin(x)+c*Math.cos(x);return [a*Math.cos(y)+e*Math.sin(y),d,-a*Math.sin(y)+e*Math.cos(y)]};
 const cube=[];for(let i=0;i<8;i++)cube.push(rotate([(i&1?1:-1)*.245,(i&2?1:-1)*.245,(i&4?1:-1)*.245],.60,-.68));
 [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]].forEach((f,i)=>faces.push({v:f.map(k=>cube[k]),color:['#b4e5fc','#e7fcff','#a2d9f9','#8bbcec','#5b8fd6','#bddffb'][i]}));
 const rgb=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
 const mix=(color,amount)=>'rgb('+rgb(color).map(v=>Math.max(0,Math.min(255,Math.round(v*amount)))).join(',')+')';
 function shading(v){const [a,b,c]=v,u=b.map((n,i)=>n-a[i]),w=c.map((n,i)=>n-a[i]);const n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],l=Math.hypot(...n)||1;return .78+.32*Math.abs((n[0]*-.44+n[1]*-.6+n[2]*.67)/l)}
 let width=1,height=1,dpr=1,yaw=-.24,frame=0,last=0,visible=true;
 function draw(){ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,width,height);
  const scale=Math.min(width*.33,height*.405),cx=width/2,cy=height/2;
  const project=v=>{const p=rotate(v,.12,yaw),k=5.4/(5.4-p[2]);return {p,x:cx+p[0]*scale*k,y:cy+p[1]*scale*k}};
  const list=faces.map(f=>{let v=f.v.map(project);return {v,color:f.color,z:v.reduce((a,b)=>a+b.p[2],0)/v.length}}).sort((a,b)=>a.z-b.z);
  ctx.lineJoin='round';
  for(const f of list){ctx.beginPath();f.v.forEach((v,i)=>i?ctx.lineTo(v.x,v.y):ctx.moveTo(v.x,v.y));ctx.closePath();
   const intensity=shading(f.v.map(v=>v.p)),g=ctx.createLinearGradient(f.v[0].x,f.v[0].y,f.v[2].x+.001,f.v[2].y+.001);g.addColorStop(0,mix(f.color,intensity*1.07));g.addColorStop(1,mix(f.color,intensity*.90));ctx.fillStyle=g;ctx.fill();ctx.strokeStyle='rgba(135,185,233,.18)';ctx.lineWidth=.65;ctx.stroke()
  }
  stage.dataset.rotation=String(Math.round((yaw%TAU+TAU)%TAU*180/Math.PI));
 }
 function resize(){const r=viewport.getBoundingClientRect();if(!r.width||!r.height)return;width=r.width;height=r.height;dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);draw();wake()}
 function wake(){if(!frame&&visible&&!document.hidden&&!reduced.matches)frame=requestAnimationFrame(loop)}
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0}
 function loop(t){frame=0;if(!visible||document.hidden||reduced.matches){last=0;return}const dt=last?Math.min(.05,(t-last)/1000):0;last=t;yaw=(yaw+dt*TAU/12)%TAU;draw();wake()}
 new ResizeObserver(resize).observe(viewport);
 new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible){resize();wake()}else stop()}).observe(viewport);
 reduced.addEventListener('change',()=>{if(reduced.matches){stop();yaw=-.24;draw()}else wake()});
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else wake()});
 fallback.hidden=true;canvas.hidden=false;resize();wake();
}
