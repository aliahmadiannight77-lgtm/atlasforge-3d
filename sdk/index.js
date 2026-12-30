const catalog = {"version":"0.1.0","categories":[{"id":"aircraft","name":"Aircraft","description":"Fictional jet and aircraft visual props."},{"id":"naval","name":"Naval","description":"Ship and vessel exterior game assets."},{"id":"armor","name":"Armor","description":"Stylized armored vehicle silhouettes."},{"id":"vehicles","name":"Vehicles","description":"Support vehicles and transport props."},{"id":"facilities","name":"Facilities","description":"Scenic buildings and fictional outposts."},{"id":"launch-props","name":"Launcher props","description":"Nonfunctional exterior scenery only."},{"id":"display-props","name":"Rocket display props","description":"Decorative, nonfunctional display meshes."}],"models":[]};
export const version=catalog.version;
export const categories=Object.freeze(catalog.categories.map(Object.freeze));
export const models=Object.freeze(catalog.models.map(Object.freeze));
export function listModels({category,query}={}){const q=(query??'').trim().toLowerCase();return models.filter(m=>(!category||m.category===category)&&(!q||[m.name,m.id,m.description].join(' ').toLowerCase().includes(q)))}
export function getModel(id){return models.find(m=>m.id===id)??null}
export function getModelUrl(id,baseUrl){const model=getModel(id);return model?.file?new URL(model.file,baseUrl).href:null}
export default Object.freeze({version,categories,models,listModels,getModel,getModelUrl});
