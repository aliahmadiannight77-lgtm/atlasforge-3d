/* Basic software GLB art viewer for browsers without WebGL. Renders the actual triangle mesh,
 * not a placeholder; does not implement textures, animation, physics or full PBR.
 */
export async function createSoftwarePreview(url,stage,onStatus,valid){
 const r=await fetch(url);if(!r.ok)throw Error('GLB could not be downloaded');let b=await r.arrayBuffer();
 const dv=new DataView(b);if(dv.getUint32(0,true)!==0x46546c67||dv.getUint32(4,true)!==2)throw Error('Unsupported model file');
 const jsonBytes=dv.getUint32(12,true),g=JSON.parse(new TextDecoder().decode(new Uint8Array(b,20,jsonBytes))),bin=20+jsonBytes+8;
 const comps={SCALAR:1,VEC2:2,VEC3:3,VEC4:4},types={5121:['getUint8',1],5123:['getUint16',2],5125:['getUint32',4],5126:['getFloat32',4]};
 function read(i){const a=g.accessors[i],v=g.bufferViews[a.bufferView],t=types[a.componentType],n=comps[a.type];if(!t||!n||!v||v.buffer!==0||a.sparse)throw Error('Unsupported accessor');const o=bin+(v.byteOffset||0)+(a.byteOffset||0),stride=v.byteStride||t[1]*n;
 return Array.from({length:a.count},(_,j)=>n===1?dv[t[0]](o+j*stride,true):Array.from({length:n},(_,k)=>dv[t[0]](o+j*stride+k*t[1],true)))}
 // This fallback intentionally accepts self-contained static, untransformed art meshes only.
 if(g.nodes.some(n=>n.matrix||n.translation||n.rotation||n.scale))throw Error('Unsupported transform');
 const triangles=[];let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 for(const n of g.nodes){if(n.mesh==null)continue;for(const p of g.meshes[n.mesh].primitives){
 if(p.mode!==undefined&&p.mode!==4)continue;const pos=read(p.attributes.POSITION),idx=p.indices!=null?read(p.indices):pos.map((_,i)=>i);
 const material=g.materials?.[p.material]?.pbrMetallicRoughness?.baseColorFactor||[.5,.5,.5,1];const color=material.slice(0,3).map(v=>Math.round(255*Math.pow(Math.max(0,v),1/2.2)));
 for(const v of pos)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],v[k]);hi[k]=Math.max(hi[k],v[k])}
 for(let j=0;j<idx.length;j+=3){let v=[pos[idx[j]],pos[idx[j+1]],pos[idx[j+2]]];if(v.some(x=>!x))throw Error('Invalid face');triangles.push({v,color});if(triangles.length>40000)throw Error('Software viewer limit')}
 }}
 if(!triangles.length||!valid())throw Error('No triangles');
 const center=lo.map((v,i)=>(v+hi[i])/2),radius=Math.max(...hi.map((v,i)=>v-lo[i]))/2||1;
 const canvas=document.createElement('canvas');canvas.className='software-model-canvas';canvas.tabIndex=0;canvas.setAttribute('aria-label','3D mesh preview. Drag or use arrows to rotate; scroll or plus/minus to zoom.');canvas.setAttribute('role','img');
 const tools=document.createElement('div');tools.className='software-view-controls';for(const [txt,label,action] of [['−','Zoom out',()=>{zoom=Math.max(.5,zoom*.87);draw()}],['+','Zoom in',()=>{zoom=Math.min(2.8,zoom*1.15);draw()}],['Reset','Reset view',()=>{yaw=.75;pitch=.40;zoom=1;draw()}]]){const b=document.createElement('button');b.textContent=txt;b.title=label;b.setAttribute('aria-label',label);b.onclick=action;tools.append(b)}
 const c=canvas.getContext('2d');if(!c)throw Error('Canvas unavailable');
 let yaw=.75,pitch=.40,zoom=1,drag=null,width=1,height=1,ratio=Math.min(devicePixelRatio,2);
 function turn(v){let [x,y,z]=v.map((n,i)=>(n-center[i])/radius);let xx=x*Math.cos(yaw)+z*Math.sin(yaw),zz=-x*Math.sin(yaw)+z*Math.cos(yaw);return [xx,y*Math.cos(pitch)-zz*Math.sin(pitch),y*Math.sin(pitch)+zz*Math.cos(pitch)]}
 function project(v){const p=turn(v),k=4/(4-p[2]),scale=Math.min(width*.48,height*.56)*zoom;return {p,x:width/2+p[0]*scale*k,y:height/2-p[1]*scale*k}}
 function draw(){if(!canvas.isConnected)return;const r=stage.getBoundingClientRect();if(!r.width||!r.height)return;width=r.width;height=r.height;let w=Math.round(width*ratio),h=Math.round(height*ratio);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}c.setTransform(ratio,0,0,ratio,0,0);
 const bg=c.createRadialGradient(width/2,height/2,0,width/2,height/2,Math.max(width,height)*.7);bg.addColorStop(0,'#526b83');bg.addColorStop(1,'#192b3c');c.fillStyle=bg;c.fillRect(0,0,width,height);
 const faces=triangles.map(f=>{const v=f.v.map(project);return {v,color:f.color,z:(v[0].p[2]+v[1].p[2]+v[2].p[2])/3}}).sort((a,b)=>a.z-b.z);c.lineJoin='round';
 for(const f of faces){let [a,b,d]=f.v.map(v=>v.p),u=b.map((n,i)=>n-a[i]),w=d.map((n,i)=>n-a[i]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],len=Math.hypot(...n)||1,light=.72+.44*Math.abs((-.4*n[0]+.6*n[1]+.7*n[2])/len);
 const col='rgb('+f.color.map(v=>Math.min(255,Math.round(v*light+22))).join(',')+')';c.beginPath();f.v.forEach((v,i)=>i?c.lineTo(v.x,v.y):c.moveTo(v.x,v.y));c.closePath();c.fillStyle=col;c.fill();c.strokeStyle=col;c.lineWidth=.65;c.stroke()
 }}
 function clamp(v,a,b){return Math.min(b,Math.max(a,v))}
 canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;canvas.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,yaw,pitch};canvas.classList.add('dragging')});
 canvas.addEventListener('pointermove',e=>{if(!drag)return;yaw=drag.yaw+(e.clientX-drag.x)*.008;pitch=clamp(drag.pitch+(e.clientY-drag.y)*.008,-1.45,1.45);draw()});
 function end(){drag=null;canvas.classList.remove('dragging')}canvas.addEventListener('pointerup',end);canvas.addEventListener('pointercancel',end);canvas.addEventListener('lostpointercapture',end);
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoom=clamp(zoom*Math.exp(-e.deltaY*.001),.5,2.8);draw()},{passive:false});
 canvas.addEventListener('keydown',e=>{let key=e.key;if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','-','='].includes(key))return;e.preventDefault();if(key==='ArrowLeft')yaw-=.12;if(key==='ArrowRight')yaw+=.12;if(key==='ArrowUp')pitch=clamp(pitch-.12,-1.45,1.45);if(key==='ArrowDown')pitch=clamp(pitch+.12,-1.45,1.45);if(key==='+'||key==='=')zoom=clamp(zoom*1.15,.5,2.8);if(key==='-')zoom=clamp(zoom*.87,.5,2.8);draw()});
 if(!valid())return;stage.replaceChildren(canvas,tools);draw();const ro=new ResizeObserver(()=>{if(!canvas.isConnected)ro.disconnect();else draw()});ro.observe(stage);const mo=new MutationObserver(()=>{if(!canvas.isConnected){ro.disconnect();mo.disconnect()}});mo.observe(stage,{childList:true});onStatus('Software 3D preview · basic untextured shading of actual GLB · Drag to rotate · Zoom controls');
}
