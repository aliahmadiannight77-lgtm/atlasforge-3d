const $=id=>document.getElementById(id);
const packageUrl='https://raw.githubusercontent.com/aliahmadiannight77-lgtm/atlasforge-3d/main/dist/downloads/atlasforge-3d-0.1.1.tgz';
const command='npm install '+packageUrl;
$('installCommand').textContent=command;
let data={categories:[],models:[]},active='home',category='all',search='',viewerModule,layout='grid';
const names={'aircraft':'Aircraft exterior study','naval':'Naval vessel exterior study','armor':'Armored vehicle visual study','vehicles':'Support vehicle visual study','facilities':'Facility environment study','launch-props':'Decorative launcher visual study','display-props':'Decorative rocket display study'};
function el(tag,cls,text){let e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
function pathFor(cat){return cat==='all'?'#library':'#models/'+encodeURIComponent(cat)}
function route(){
 let hash=location.hash.slice(1)||'home',selected;
 try{category=hash.startsWith('models/')?decodeURIComponent(hash.split('/')[1]):'all';if(hash.startsWith('asset/'))selected=data.models.find(m=>m.id===decodeURIComponent(hash.slice(6)))}catch{category='all'}
 active=hash.startsWith('asset/')?'asset':(hash==='library'||hash.startsWith('models/'))?'library':(hash==='docs'||hash==='api')?'docs':hash==='changelog'?'changelog':'home';
 if(selected)category=selected.category;document.querySelectorAll('.view').forEach(v=>v.hidden=v.id!==active+'View');
 document.querySelectorAll('[data-nav]').forEach(a=>{let on=a.dataset.nav===(active==='asset'?'library':active);a.classList.toggle('active',on);if(on)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 document.querySelectorAll('[data-side]').forEach(a=>a.classList.toggle('active',a.dataset.side===hash||(active==='asset'&&a.dataset.side==='models/'+category)));
 closeSidebar();if(active==='library')renderLibrary();if(active==='asset')renderAsset(selected);else $('assetContent').replaceChildren();
 if(hash==='api')$('api').scrollIntoView();else window.scrollTo({top:0,behavior:'instant'})
}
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
 renderFeatured();$('registryStatus').textContent='Registry online';$('registryMeta').textContent=data.models.length+' released models · '+total+' collections';
}
function resultModels(){let q=search.trim().toLowerCase(),arr=data.models.filter(m=>(category==='all'||m.category===category)&&(!q||[m.name,m.id,m.description,m.category].join(' ').toLowerCase().includes(q)));if($('sort').value==='name')arr.sort((a,b)=>a.name.localeCompare(b.name));return arr}
function renderLibrary(){let cat=data.categories.find(c=>c.id===category),q=search.trim().toLowerCase();$('catalogTitle').textContent=cat?cat.name:'All models';$('catalogDesc').textContent=cat?cat.description:'Browse original exterior visual assets for games and digital scenes.';$('crumb').textContent=cat?cat.name:'Models';let arr=resultModels();$('assetCount').textContent=arr.length+' released';let grid=$('modelGrid');grid.replaceChildren();grid.className=arr.length?'model-grid '+(layout==='list'?'list-view':''):'';$('libraryCollections').classList.toggle('collections-list-mode',layout==='list');$('preRelease').hidden=arr.length>0;$('plannedTitle').textContent=q?'No matching released assets':cat?(names[cat.id]||cat.name):'No released models yet';
 arr.forEach(m=>{let b=el('button','model-card');if(m.thumbnail){let im=el('img');im.src=m.thumbnail;im.alt=m.name+' render';im.loading='lazy';b.append(im)}let meta=el('div','meta');meta.append(el('h3','',m.name),el('p','',m.description||m.category));b.append(meta);b.onclick=()=>showModel(m);grid.append(b)});
 let visible=0;document.querySelectorAll('#libraryCollections .collection').forEach((card,i)=>{let c=data.categories[i],match=!q||[c.name,c.description].join(' ').toLowerCase().includes(q);card.hidden=!match;if(match)visible++});if(q&&visible===0&&arr.length===0){$('plannedTitle').textContent='No matching assets or collections'}
}
$('query').oninput=e=>{search=e.target.value;$('catalogSearch').value=search;if(active!=='library')location.hash='library';else renderLibrary()};$('catalogSearch').oninput=e=>{search=e.target.value;$('query').value=search;renderLibrary()};$('sort').onchange=renderLibrary;
function showModel(m){location.hash='asset/'+encodeURIComponent(m.id)}
function renderFeatured(){
 const host=$('featuredAssets');host.replaceChildren();host.hidden=!data.models.length;if(!data.models.length)return;
 const h=el('div','section-heading'),title=el('div');title.append(el('h2','','Latest release'),el('p','','Original visual art, ready to inspect and download.'));h.append(title);host.append(h);
 const m=data.models[0],a=el('a','featured-asset');a.href='#asset/'+encodeURIComponent(m.id);
 const img=el('img');img.src=m.thumbnail;img.alt=m.name+' actual render';img.loading='lazy';
 const content=el('div','featured-asset-copy');content.append(el('span','pill',m.category.toUpperCase()+' · NEW'),el('h2','',m.name),el('p','',m.description),el('span','button primary','Inspect asset'));a.append(img,content);host.append(a)
}
function renderAsset(m){
 const host=$('assetContent');host.replaceChildren();
 if(!m){$('assetCrumb').textContent='Unavailable';host.append(el('h1','page-title','Model unavailable'));return}
 $('assetCategory').href=pathFor(m.category);$('assetCategory').textContent=data.categories.find(c=>c.id===m.category)?.name||m.category;$('assetCrumb').textContent=m.name;
 const heading=el('header','asset-detail-heading'),text=el('div');text.append(el('span','hero-label','ATLASFORGE ORIGINAL · EXTERIOR ART'),el('h1','page-title',m.name),el('p','',m.description));
 const download=el('a','button primary');download.href=m.file;download.download='';download.append(icon('download'),document.createTextNode('Download GLB'));heading.append(text,download);host.append(heading);
 const shell=el('div','asset-detail-shell'),left=el('div','asset-detail-main'),right=el('aside','asset-detail-inspector');
 const viewer=el('div','asset-preview'),bar=el('div','asset-preview-bar'),stage=el('div','asset-stage'),footer=el('div','asset-preview-footer');
 const label=el('span','','ASSET VIEWPORT'),tabs=el('div','asset-preview-tabs'),renderBtn=el('button','','Render gallery'),viewBtn=el('button','','3D viewer');
 tabs.append(renderBtn,viewBtn);bar.append(label,tabs);viewer.append(bar,stage,footer);
 const status=el('span','','Actual model render'),gallery=el('div','asset-thumbs');footer.append(status);left.append(viewer,gallery);
 const renders=m.renders?.length?m.renders:[{label:'Studio render',file:m.thumbnail}];let selected=0,epoch=0;
 function showRender(index=selected){
  epoch++;selected=index;stage.replaceChildren();if(renders[index]?.file){let im=el('img','render-image');im.src=renders[index].file;im.alt=m.name+' — '+renders[index].label;stage.append(im)}else stage.append(el('p','','No image available'));
  renderBtn.setAttribute('aria-pressed','true');viewBtn.setAttribute('aria-pressed','false');status.textContent='Actual model render · '+(renders[index]?.label||'Preview');gallery.hidden=false;
  gallery.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===selected)))
 }
 renders.forEach((r,i)=>{let b=el('button','asset-thumb');let im=el('img');im.src=r.file;im.alt='';b.append(im,el('span','',r.label));b.onclick=()=>showRender(i);gallery.append(b)});
 renderBtn.onclick=()=>showRender();
 viewBtn.onclick=async()=>{
  if(viewBtn.getAttribute('aria-pressed')==='true')return;
  const token=++epoch;status.textContent='Checking 3D renderer…';viewBtn.setAttribute('aria-pressed','true');renderBtn.setAttribute('aria-pressed','false');
  try{
    const check=document.createElement('canvas'),gl=check.getContext('webgl2');if(!gl)throw Error('WebGL unavailable');
    gl.getExtension('WEBGL_lose_context')?.loseContext();viewerModule??=import('./vendor/model-viewer.min.js');await viewerModule;
    if(token!==epoch||!stage.isConnected)return;
    let mv=el('model-viewer');mv.setAttribute('src',m.file);mv.setAttribute('alt',m.name+' interactive exterior art');mv.setAttribute('camera-controls','');mv.setAttribute('interaction-prompt','none');mv.setAttribute('environment-image','neutral');mv.setAttribute('shadow-intensity','0.65');mv.setAttribute('poster',m.thumbnail);mv.setAttribute('reveal','auto');mv.setAttribute('touch-action','pan-y');mv.addEventListener('load',()=>{if(token===epoch)status.textContent='Drag to rotate · scroll/pinch to zoom'});mv.addEventListener('error',()=>{if(token===epoch){showRender();status.textContent='3D rendering unavailable. Original render and download remain available.'}});
    gallery.hidden=true;status.textContent='Loading GLB…';stage.replaceChildren(mv);
  }catch{if(token===epoch){
  status.textContent='Loading software 3D preview…';
  try{const {createSoftwarePreview}=await import('./software-preview.js');await createSoftwarePreview(m.file,stage,t=>{status.textContent=t;gallery.hidden=true},()=>token===epoch&&stage.isConnected)}
  catch{if(token===epoch){showRender();status.textContent='3D rendering unavailable. Original render and GLB download remain available.'}}
 }}
 };
 showRender();
 const specs=el('dl','asset-facts');const fact=(k,v)=>{let row=el('div','asset-fact');row.append(el('dt','',k),el('dd','',String(v)));specs.append(row)};
 fact('Format','GLB / glTF 2.0');fact('Download size',Math.round(m.sizeBytes/1024)+' KiB');fact('Triangles',Number(m.triangles).toLocaleString('en-US'));fact('Meshes',m.meshCount);fact('Materials',m.materialCount);fact('Embedded textures',m.textureCount||0);fact('UV mapping',m.uvMapped?'Included':'Not included');fact('Geometry','Exterior art');fact('Rig / animation','Not included');fact('Collision / physics','Not included');
 const badge=el('div','asset-verified');badge.append(icon('check'),el('span','','GLB re-import verified'));right.append(el('h2','','Asset information'),badge,specs);
 const license=el('a','text-link',m.license||'License');license.href=m.licenseUrl;license.target='_blank';license.rel='noopener';const attribution=el('p','',m.attribution||'AtlasForge');right.append(el('h3','','License'),license,attribution,el('p','asset-note','Preview release · Original stylized exterior art. Not an official model, engineering drawing, or functional simulation.'));
 const hash=el('code','asset-sha',m.sha256||'');right.append(el('h3','','SHA-256'),hash);
 if(m.sha256){const copy=el('button','button secondary','Copy checksum');copy.onclick=()=>copyText(m.sha256,copy);right.append(copy)}
 shell.append(left,right);host.append(shell);
 const codeBlock=el('div','doc-block');codeBlock.append(el('h2','','Use in your project'),el('p','','Install the SDK, then resolve this asset directly from the registry. The URL points to the downloadable GLB.'));
 const cb=el('div','codeblock'),ch=el('div','code-header'),copy=el('button','','Copy code'),source=el('pre','');source.id='assetUsageCode';
 source.textContent="import { getModel, getModelUrl } from 'atlasforge-3d';\nconst asset = getModel("+JSON.stringify(m.id)+");\nconst url = getModelUrl(asset.id, 'https://atlasforge-3d.codebox-lab.workers.dev/');";
 ch.append(el('span','','JavaScript · SDK 0.1.1'),copy);cb.append(ch,source);codeBlock.append(cb);host.append(codeBlock);highlight(source.id);copy.onclick=()=>copyText(source.dataset.raw,copy)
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
function setManager(manager){document.querySelectorAll('[data-manager]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.manager===manager)));$('heroCommand').textContent=$('installCommand').textContent=managers[manager]+' '+packageUrl;$('localCommand').textContent=managers[manager]+' ./atlasforge-3d-0.1.1.tgz'}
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
function choosePalette(i){const r=paletteRows[i];if(!r)return;$('searchDialog').close();if(r.model){showModel(r.model)}else{location.hash=r.hash;if(location.hash===r.hash)route()}}
function beginSearch(){if($('searchDialog').open)return;previousFocus=document.activeElement;closeSidebar();$('paletteInput').value='';$('searchDialog').showModal();renderPalette();$('paletteInput').focus()}
$('openSearch').onclick=beginSearch;$('closeSearch').onclick=()=>$('searchDialog').close();$('searchDialog').addEventListener('close',()=>previousFocus?.focus());
$('searchDialog').addEventListener('click',e=>{if(e.target===$('searchDialog')){const b=e.target.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)e.target.close()}});
$('paletteInput').oninput=renderPalette;$('searchDialog').addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();if(paletteRows.length)paletteIndex=(paletteIndex+(e.key==='ArrowDown'?1:-1)+paletteRows.length)%paletteRows.length;updateSelection()}else if(e.key==='Enter'&&document.activeElement===$('paletteInput')){e.preventDefault();choosePalette(paletteIndex)}});
document.addEventListener('keydown',e=>{const ctrl=(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k';if(ctrl||e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)){e.preventDefault();beginSearch()}if(e.key==='Escape'&&!$('searchDialog').open)closeSidebar()});
try{let r=await fetch('catalog.json');if(!r.ok)throw Error();data=await r.json();categories();route()}catch{$('homeCollections').textContent='Catalog unavailable; refresh to try again.';$('registryStatus').textContent='Registry unavailable';$('registryMeta').textContent='Please refresh to retry.';route()}
