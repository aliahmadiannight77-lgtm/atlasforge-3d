const $=id=>document.getElementById(id);
const packageUrl='https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.1.0.tgz';
const command='npm install '+packageUrl;
$('installCommand').textContent=command;
let data={categories:[],models:[]},active='home',category='all',search='',viewerModule,layout='grid';
const names={'aircraft':'Aircraft exterior study','naval':'Naval vessel exterior study','armor':'Armored vehicle visual study','vehicles':'Support vehicle visual study','facilities':'Facility environment study','launch-props':'Decorative launcher visual study','display-props':'Decorative rocket display study'};
function el(tag,cls,text){let e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
function pathFor(cat){return cat==='all'?'#library':'#models/'+encodeURIComponent(cat)}
function route(){let hash=location.hash.slice(1)||'home';try{category=hash.startsWith('models/')?decodeURIComponent(hash.split('/')[1]):'all'}catch{category='all'};active=(hash==='library'||hash.startsWith('models/'))?'library':(hash==='docs'||hash==='api')?'docs':hash==='changelog'?'changelog':'home';document.querySelectorAll('.view').forEach(v=>v.hidden=v.id!==active+'View');document.querySelectorAll('[data-nav]').forEach(a=>{let on=a.dataset.nav===active;a.classList.toggle('active',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});document.querySelectorAll('[data-side]').forEach(a=>a.classList.toggle('active',a.dataset.side===hash||(hash==='api'&&a.dataset.side==='api')));closeSidebar();if(active==='library')renderLibrary();if(hash==='api')$('api').scrollIntoView();else window.scrollTo({top:0,behavior:'instant'})}
window.addEventListener('hashchange',route);
function closeSidebar(){$('sidebar').classList.remove('open');$('menu').setAttribute('aria-expanded','false');$('mobileScrim').hidden=true}
$('menu').onclick=()=>{let open=$('sidebar').classList.toggle('open');$('menu').setAttribute('aria-expanded',String(open));$('mobileScrim').hidden=!open};
$('mobileScrim').onclick=closeSidebar;
function categoryCount(id){return data.models.filter(m=>m.category===id).length}
const categoryIcons={all:'box',aircraft:'plane',naval:'ship',armor:'shield',vehicles:'truck',facilities:'building','launch-props':'layers','display-props':'rocket'};
function categories(){
 let nav=$('categoryNav');nav.replaceChildren();
 [{id:'all',name:'All models'},...data.categories].forEach(c=>{
  let a=el('a');a.href=pathFor(c.id);a.dataset.side=c.id==='all'?'library':'models/'+c.id;
  a.append(icon(categoryIcons[c.id]||'box'),el('span','',c.name),el('small','',c.id==='all'?data.models.length:categoryCount(c.id)));nav.append(a)
 });
 ['homeCollections','libraryCollections'].forEach(id=>{
  let host=$(id);host.replaceChildren();
  data.categories.forEach(c=>{let a=el('a','collection'),t=el('div','collection-text'),i=el('div','collection-icon'),arrow=el('span','collection-arrow');
    i.append(icon(categoryIcons[c.id]||'box'));arrow.append(icon('arrow'));a.href=pathFor(c.id);
    t.append(el('b','',c.name),el('p','',c.description));a.append(i,arrow,t,el('span','count',categoryCount(c.id)+' released'));host.append(a)
  })
 });
 const covered=data.categories.filter(c=>categoryCount(c.id)>0).length,total=data.categories.length,percent=total?Math.round(100*covered/total):0;
 $('metricCategories').textContent=total;$('metricModels').textContent=data.models.length;$('metricVersion').textContent=data.version;
 $('metricCoverage').textContent=covered+' / '+total;$('coverageText').textContent=percent+'%';$('coverageArc').setAttribute('stroke-dasharray',percent+' 100');
 $('registryStatus').textContent='Registry online';$('registryMeta').textContent=data.models.length+' released models · '+total+' collections';
}
function resultModels(){let q=search.trim().toLowerCase(),arr=data.models.filter(m=>(category==='all'||m.category===category)&&(!q||[m.name,m.id,m.description,m.category].join(' ').toLowerCase().includes(q)));if($('sort').value==='name')arr.sort((a,b)=>a.name.localeCompare(b.name));return arr}
function renderLibrary(){let cat=data.categories.find(c=>c.id===category),q=search.trim().toLowerCase();$('catalogTitle').textContent=cat?cat.name:'All models';$('catalogDesc').textContent=cat?cat.description:'Browse original exterior visual assets for games and digital scenes.';$('crumb').textContent=cat?cat.name:'Models';let arr=resultModels();$('assetCount').textContent=arr.length+' released';let grid=$('modelGrid');grid.replaceChildren();grid.className=arr.length?'model-grid '+(layout==='list'?'list-view':''):'';$('libraryCollections').classList.toggle('collections-list-mode',layout==='list');$('preRelease').hidden=arr.length>0;$('plannedTitle').textContent=q?'No matching released assets':cat?(names[cat.id]||cat.name):'No released models yet';
 arr.forEach(m=>{let b=el('button','model-card');if(m.thumbnail){let im=el('img');im.src=m.thumbnail;im.alt=m.name+' render';im.loading='lazy';b.append(im)}let meta=el('div','meta');meta.append(el('h3','',m.name),el('p','',m.description||m.category));b.append(meta);b.onclick=()=>showModel(m);grid.append(b)});
 let visible=0;document.querySelectorAll('#libraryCollections .collection').forEach((card,i)=>{let c=data.categories[i],match=!q||[c.name,c.description].join(' ').toLowerCase().includes(q);card.hidden=!match;if(match)visible++});if(q&&visible===0&&arr.length===0){$('plannedTitle').textContent='No matching assets or collections'}
}
$('query').oninput=e=>{search=e.target.value;$('catalogSearch').value=search;if(active!=='library')location.hash='library';else renderLibrary()};$('catalogSearch').oninput=e=>{search=e.target.value;$('query').value=search;renderLibrary()};$('sort').onchange=renderLibrary;
if($('closeModel'))$('closeModel').onclick=()=>$('modelDialog').close();
async function showModel(m){
 $('modelName').textContent=m.name;$('modelSubtitle').textContent=m.description||'Released visual model';let body=$('modelBody');body.replaceChildren();
 let stage=el('div','asset-stage'),status=el('p','',m.thumbnail?'Rendered model preview.':'No render image supplied.');body.append(stage,status);
 function imageFallback(){stage.replaceChildren();if(m.thumbnail){let im=el('img','render-image');im.src=m.thumbnail;im.alt=m.name+' exterior render';stage.append(im)}else stage.append(el('div','empty','Preview image unavailable.'))}
 imageFallback();
 if(m.file){
  let view=el('button','button secondary','Open interactive 3D'),download=el('a','button primary','Download GLB');download.href=m.file;download.download='';let bar=el('div','asset-actions');bar.append(view,download);body.append(bar);
  const openInteractive=async()=>{try{const canvas=document.createElement('canvas');const gl=canvas.getContext('webgl2');if(!gl)throw Error('WebGL unavailable');gl.getExtension('WEBGL_lose_context')?.loseContext();status.textContent='Loading GLB…';viewerModule??=import('./vendor/model-viewer.min.js');await viewerModule;let v=el('model-viewer');v.setAttribute('src',m.file);v.setAttribute('alt',m.name+' interactive exterior preview');v.setAttribute('camera-controls','');v.setAttribute('auto-rotate','');v.setAttribute('shadow-intensity','1');v.setAttribute('environment-image','neutral');v.addEventListener('load',()=>status.textContent='Rotate and zoom to inspect the model.');v.addEventListener('error',()=>{imageFallback();status.textContent='Renderer unavailable; showing the original render.'});stage.replaceChildren(v);view.textContent='Show render';view.onclick=()=>{imageFallback();status.textContent='Rendered model preview.';view.textContent='Open interactive 3D';view.onclick=openInteractive}}catch{imageFallback();status.textContent='WebGL is unavailable on this device; showing the model render. The GLB can still be downloaded.'}};view.onclick=openInteractive;
 }
 let details=el('p','','License: '+(m.license||'Not specified')+' · Format: GLB'+(m.sizeBytes?' · '+Math.round(m.sizeBytes/1024)+' KiB':''));body.append(details);
 let codeblock=el('div','codeblock'),head=el('div','code-header'),copy=el('button','','Copy code'),pre=el('pre','',"import { getModel, getModelUrl } from 'atlasforge-3d';\nconst asset = getModel("+JSON.stringify(m.id)+");\nconst file = getModelUrl(asset.id, new URL('.', location.href));");
 head.append(el('span','','JavaScript usage'),copy);codeblock.append(head,pre);copy.onclick=()=>copyText(pre.textContent,copy);body.append(codeblock);$('modelDialog').showModal()
}
const glyphs={
 search:'<circle cx="11" cy="11" r="7"/><path d="m16 16 4 4"/>',
 github:'<path d="M9 19c-4.3 1.3-4.3-2.2-6-2.6M15 22v-3.3c0-1 .1-1.6-.5-2.3 3.2-.4 6.5-1.5 6.5-7.1 0-1.6-.6-2.8-1.5-3.9.2-.4.7-1.9-.2-3.8 0 0-1.2-.4-4 1.5a14.6 14.6 0 0 0-7.2 0c-2.8-1.9-4-1.5-4-1.5-.9 1.9-.4 3.4-.2 3.8A5.7 5.7 0 0 0 2.4 9.3c0 5.6 3.3 6.7 6.5 7.1-.6.7-.7 1.5-.7 2.3V22"/>',
 sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>',
 moon:'<path d="M20.9 13.3A9 9 0 0 1 10.7 3.1a9 9 0 1 0 10.2 10.2Z"/>',
 monitor:'<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M12 17v4M8 21h8"/>',
 menu:'<path d="M4 6h16M4 12h16M4 18h16"/>',
 layers:'<path d="m12 3 10 5-10 5L2 8l10-5Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
 home:'<path d="m3 10 9-7 9 7v10H3zM9 20v-6h6v6"/>',
 terminal:'<rect x="2.5" y="4" width="19" height="16" rx="3"/><path d="m6 9 4 3-4 3m7 0h5"/>',
 code:'<path d="m7 6-5 6 5 6m10-12 5 6-5 6M14 4l-4 16"/>',
 history:'<path d="M3 11a9 9 0 1 1 2.6 6.5M3 4v7h7m2-4v5l3 2"/>',
 download:'<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
 box:'<path d="m12 3 9 5v8l-9 5-9-5V8l9-5Zm-9 5 9 5 9-5M12 13v8"/>',
 arrow:'<path d="M4 12h15m-6-6 6 6-6 6"/>',
 book:'<path d="M12 5c-3-2-6-2-10-1v15c4-1 7-1 10 1 3-2 6-2 10-1V4c-4-1-7-1-10 1v15"/>',
 eye:'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
 check:'<path d="m5 12 4 4 10-10"/>',
 sort:'<path d="M7 4v16m-4-4 4 4 4-4M14 5h7m-7 5h5m-5 5h3"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 list:'<path d="M4 6h2m4 0h10M4 12h2m4 0h10M4 18h2m4 0h10"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
 plane:'<path d="M12 3v18m-7-5 7-5 7 5M3 10l9-6 9 6m-13 9 4-2 4 2"/>',
 ship:'<path d="M4 14h16l-3 6H7l-3-6Zm3 0V8h10v6m-5-6V3m-6 19h12"/>',
 shield:'<path d="m12 3 8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6l8-3Z"/><path d="M8 12h8"/>',
 truck:'<path d="M2 5h12v12H2zM14 10h4l4 4v3h-8"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="19" r="2"/>',
 building:'<path d="M5 21V3h14v18M2 21h20M9 7h1m4 0h1m-6 4h1m4 0h1m-6 4h1m4 0h1M11 21v-3h2v3"/>',
 rocket:'<path d="M12 2c5 4 6 8 4 13H8c-2-5-1-9 4-13Zm-4 9-4 5 4-1m8-4 4 5-4-1m-6 3-1 3m5-3 1 3"/><circle cx="12" cy="9" r="1.5"/>'
};
function icon(name){const node=el('span');node.dataset.icon=name;paintIcon(node);return node}
function paintIcon(node){node.setAttribute('aria-hidden','true');node.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+(glyphs[node.dataset.icon]||glyphs.box)+'</svg>'}
document.querySelectorAll('[data-icon]').forEach(paintIcon);
const themeMedia=matchMedia('(prefers-color-scheme: light)');
let theme='dark';try{const stored=localStorage.getItem('atlas-theme');if(['light','dark','system'].includes(stored))theme=stored}catch{}
function applyTheme(){document.body.classList.toggle('light',theme==='light'||theme==='system'&&themeMedia.matches);document.querySelectorAll('[data-theme]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.theme===theme)))}
document.querySelectorAll('[data-theme]').forEach(b=>b.onclick=()=>{theme=b.dataset.theme;try{localStorage.setItem('atlas-theme',theme)}catch{}applyTheme()});themeMedia.addEventListener('change',()=>{if(theme==='system')applyTheme()});applyTheme();
const managers={npm:'npm install',pnpm:'pnpm add',yarn:'yarn add',bun:'bun add'};
function setManager(manager){document.querySelectorAll('[data-manager]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.manager===manager)));$('heroCommand').textContent=$('installCommand').textContent=managers[manager]+' '+packageUrl;$('localCommand').textContent=managers[manager]+' ./atlasforge-3d-0.1.0.tgz'}
document.querySelectorAll('[data-manager]').forEach(b=>b.onclick=()=>setManager(b.dataset.manager));setManager('npm');
document.querySelectorAll('[data-layout]').forEach(b=>b.onclick=()=>{layout=b.dataset.layout;document.querySelectorAll('[data-layout]').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.layout===layout)));renderLibrary()});
let toastTimer;
async function copyText(value,button){let succeeded=false;try{await navigator.clipboard.writeText(value);succeeded=true}catch{const t=el('textarea');t.value=value;t.style.position='fixed';t.style.opacity='0';document.body.append(t);t.select();try{succeeded=document.execCommand('copy')}catch{}t.remove()}
const toast=$('toast');toast.replaceChildren(icon(succeeded?'check':'copy'),document.createTextNode(succeeded?'Copied to clipboard':'Could not copy — select the text manually'));toast.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>toast.hidden=true,2300);
if(button&&succeeded){const previous=button.dataset.copyLabel||(button.dataset.copyLabel=button.textContent.trim());button.replaceChildren(icon('check'),document.createTextNode('Copied'));setTimeout(()=>button.replaceChildren(icon('copy'),document.createTextNode(previous.trim()||'Copy')),1300)}}
document.querySelectorAll('[data-copy]').forEach(b=>{b.prepend(icon('copy'));b.onclick=()=>copyText($(b.dataset.copy).dataset.raw||$(b.dataset.copy).textContent,b)});
function highlight(id){const pre=$(id),raw=pre.textContent;pre.dataset.raw=raw;pre.replaceChildren();let lines=raw.split('\n');for(let i=0;i<lines.length;i++){const line=el('span','code-line');const matches=lines[i].matchAll(/(\/\/.*$|'[^']*'|"[^"]*"|\b(?:import|from|const|let|export|return|null|function)\b)/g);let pos=0;for(const m of matches){line.append(document.createTextNode(lines[i].slice(pos,m.index)));line.append(el('span',m[0].startsWith('//')?'tok-comment':/^['"]/.test(m[0])?'tok-str':'tok-key',m[0]));pos=m.index+m[0].length}line.append(document.createTextNode(lines[i].slice(pos)||' '));pre.append(line)}}
highlight('importCode');
let paletteRows=[],paletteIndex=0,previousFocus;
function paletteData(){return [{title:'Overview',hint:'Page',icon:'home',hash:'#home'},{title:'All models',hint:'Registry',icon:'box',hash:'#library'},{title:'Installation',hint:'Docs',icon:'terminal',hash:'#docs'},{title:'JavaScript API',hint:'Docs',icon:'code',hash:'#api'},{title:'Changelog',hint:'Page',icon:'history',hash:'#changelog'},...data.categories.map(c=>({title:c.name,hint:'Collection',icon:categoryIcons[c.id]||'box',hash:pathFor(c.id)})),...data.models.map(m=>({title:m.name,hint:'Model',icon:'box',model:m}))]}
function updateSelection(){const rows=$('paletteResults').querySelectorAll('button');rows.forEach((b,i)=>b.setAttribute('aria-selected',String(i===paletteIndex)));rows[paletteIndex]?.scrollIntoView({block:'nearest'})}
function renderPalette(){const q=$('paletteInput').value.toLowerCase().trim();paletteRows=paletteData().filter(r=>r.title.toLowerCase().includes(q)||r.hint.toLowerCase().includes(q));paletteIndex=0;const host=$('paletteResults');host.replaceChildren();host.append(el('div','command-group',q?'Search results':'Quick navigation'));if(!paletteRows.length)host.append(el('p','command-group','No matching results'));paletteRows.forEach((r,i)=>{const b=el('button','command-item');b.setAttribute('aria-selected','false');b.append(icon(r.icon),el('span','',r.title),el('small','',r.hint));b.onclick=()=>choosePalette(i);b.onpointermove=()=>{if(paletteIndex!==i){paletteIndex=i;updateSelection()}};host.append(b)});updateSelection()}
function choosePalette(i){const r=paletteRows[i];if(!r)return;$('searchDialog').close();if(r.model){location.hash='library';showModel(r.model)}else{location.hash=r.hash;if(location.hash===r.hash)route()}}
function beginSearch(){if($('searchDialog').open)return;previousFocus=document.activeElement;closeSidebar();$('paletteInput').value='';$('searchDialog').showModal();renderPalette();$('paletteInput').focus()}
$('openSearch').onclick=beginSearch;$('closeSearch').onclick=()=>$('searchDialog').close();$('searchDialog').addEventListener('close',()=>previousFocus?.focus());
$('searchDialog').addEventListener('click',e=>{if(e.target===$('searchDialog')){const b=e.target.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)e.target.close()}});
$('paletteInput').oninput=renderPalette;$('searchDialog').addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(paletteRows.length)paletteIndex=(paletteIndex+(e.key==='ArrowDown'?1:-1)+paletteRows.length)%paletteRows.length;updateSelection()}else if(e.key==='Enter'&&document.activeElement===$('paletteInput')){e.preventDefault();choosePalette(paletteIndex)}});
document.addEventListener('keydown',e=>{const ctrl=(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k';if(ctrl||e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)){e.preventDefault();beginSearch()}if(e.key==='Escape'&&!$('searchDialog').open)closeSidebar()});
try{let r=await fetch('catalog.json');if(!r.ok)throw Error();data=await r.json();categories();route()}catch{$('homeCollections').textContent='Catalog unavailable; refresh to try again.';$('registryStatus').textContent='Registry unavailable';$('registryMeta').textContent='Please refresh to retry.';route()}
