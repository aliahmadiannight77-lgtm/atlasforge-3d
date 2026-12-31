import * as T from "./vendor/studio.min.js";
// A bounded ring of paired impressions in one draw call, reset with the scene.
function tireMarks(scene) {
  const geo = new T.BufferGeometry(),
    coords = new T.Float32BufferAttribute(new Float32Array(320 * 12 * 3), 3);
  geo.setAttribute("position", coords);
  const mesh = new T.Mesh(
    geo,
    new T.MeshBasicMaterial({
      color: 0x50351e,
      transparent: true,
      opacity: 0.28,
      depthWrite: false,
      side: T.DoubleSide,
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    }),
  );
  mesh.frustumCulled = false;
  scene.add(mesh);
  let cursor = 0,
    total = 0;
  function reset() {
    cursor = total = 0;
    geo.setDrawRange(0, 0);
  }
  reset();
  function lay(a, d, height) {
    if (!mesh.visible || a.y > 0.04 || a.y < -0.04) return;
    const u = a.scale * a.unit;
    a.travel = (a.travel || 0) + Math.abs(d);
    const n = Math.min(24, Math.floor(a.travel / (0.22 * u)));
    if (!n) return;
    a.travel %= 0.22 * u;
    const c = Math.cos(a.yaw),
      s = Math.sin(a.yaw);
    for (let k = 0; k < n; k++) {
      let index = cursor * 12;
      const offset =
        -Math.sign(d) * (a.groundLength * u + a.travel + k * 0.22 * u);
      for (const side of [-1, 1]) {
        for (const [i, j] of [
          [-1, -1],
          [-1, 1],
          [1, 1],
          [-1, -1],
          [1, 1],
          [1, -1],
        ]) {
          const x = offset + i * 0.082 * u,
            z = (side * a.trackWidth + j * 0.31) * u;
          coords.setXYZ(
            index++,
            a.x + c * x + s * z,
            height(a.x + c * x + s * z, a.z - s * x + c * z) + 0.039,
            a.z - s * x + c * z,
          );
        }
      }
      cursor = (cursor + 1) % 320;
      total = Math.min(320, total + 1);
    }
    coords.needsUpdate = true;
    geo.setDrawRange(0, total * 12);
  }
  return { mesh, lay, reset };
}
const palettes = {
  "Golden hour": [
    "#244a73",
    "#e99269",
    "#ffdab0",
    "#102e42",
    "#296681",
    "#fff2c9",
    0.07,
  ],
  Daylight: [
    "#387dcc",
    "#bcd9e6",
    "#eff9ff",
    "#054369",
    "#137f94",
    "#fff6e6",
    0.52,
  ],
  "Blue hour": [
    "#132147",
    "#6366a0",
    "#f2a58b",
    "#121f40",
    "#214969",
    "#ffdcbe",
    0.04,
  ],
  Night: [
    "#03091e",
    "#12274f",
    "#40668b",
    "#031125",
    "#102644",
    "#e8f5ff",
    0.25,
  ],
};
export const times = Object.keys(palettes);
const common = `
uniform vec3 highSky,midSky,horizon,deep,shallow,disk,sun;
uniform float t,storm,mist;
varying vec3 world;
float hash(vec2 p){
 vec3 v=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
 v+=dot(v,v.yzx+33.33);return fract((v.x+v.y)*v.z);
}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec3 sky(vec3 d){
 float y=max(d.y,0.);
 vec3 col=mix(horizon,midSky,smoothstep(0.,.18,y));
 col=mix(col,highSky,smoothstep(.03,.53,y));
 float u=length(d-sun);
 col+=disk*(.32*exp(-3.7*u)+.7*exp(-16.*u)+2.*(1.-smoothstep(.026,.029,u)));
 return mix(col,vec3(.24,.32,.395),.65*storm);
}
`;
const vertex = `varying vec3 world; uniform float t,storm;
void main(){
 world=(modelMatrix*vec4(position,1.)).xyz;
 #ifdef SURFACE
 world.y+=(.075+.065*storm)*(sin(world.z*.65+t)+sin(world.x*.51+world.z*.31+t*.7)+.4*sin(world.z*1.75-world.x*.7+t*1.4));
 #endif
 gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;
const end = `
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
const atmosphere =
  common +
  `
void main(){
 vec3 d=normalize(world-cameraPosition);vec2 p=d.xz/(abs(d.y)+.045)*.76;p.x+=.009*t;
 float f=noise(p)*.53+noise(p*2.15)*.27+noise(p*4.7)*.14+noise(p*9.51)*.06;
 vec3 col=sky(d);
 float alpha=smoothstep(.44-.17*storm,.83,f)*smoothstep(0.,.09,d.y);
 col=mix(col,mix(midSky,highSky,.53)+horizon*.195,alpha*.84);
 if(disk.r<.84)col+=step(.9989,hash(floor(d.xy*387.)))*smoothstep(.06,.38,d.y)*.38;
 gl_FragColor=vec4(mix(col,horizon,mist*.55),1.);` +
  end;
const ocean =
  common +
  `
uniform vec3 wake;
uniform vec2 axis;
float waves(vec2 p){
 return noise(p*vec2(.63,1.8)+vec2(t*.27,t*.51))*.46+
 noise(p*vec2(1.51,4.05)-t*.46)*.27+
 noise(p*vec2(3.29,9.17)+t*.71)*.17+
 noise(p*vec2(7.01,18.4)-t*.84)*.10;
}
void main(){
 vec3 d=normalize(world-cameraPosition);vec2 p=world.xz;
 float r=length(world-cameraPosition);
 float h=waves(p);
 vec2 grad=vec2(waves(p+vec2(.085,0.)),waves(p+vec2(0.,.085)))-h;
 vec3 n=normalize(vec3(-grad.x, .57+.004*r,-grad.y)+vec3(.04*sin(p.x*.48+t),0.,.04*cos(p.y*1.07+t)));
 vec3 refl=reflect(d,n);
 float f=pow(1.-clamp(-dot(n,d),0.,1.),4.);
 vec3 col=mix(deep,shallow,clamp(.24+.49*h+.9*grad.y,0.,1.));
 col=mix(col,sky(refl),.12+.64*f);
 float spec=max(0.,dot(refl,sun));
 col+=disk*(1.45*pow(spec,420.)+.11*pow(spec,46.));
 vec2 a=(p-wake.xy)/max(.001,wake.z);
 float l=.47-dot(a,axis),x=abs(dot(a,vec2(axis.y,-axis.x)))+.046*(h-.5);
 float foam=exp(-abs(x-min(.23*l,.067)-.036*max(l-.85,0.))*58.)*smoothstep(0.,.09,l);
 foam+=smoothstep(.9,1.06,l)*exp(-x*7.);
 col=mix(col,vec3(.74,.89,.96),clamp(foam*(1.-smoothstep(.9,2.5,l))*h*1.51,0.,.91));
 gl_FragColor=vec4(mix(col,sky(vec3(d.x,0.,d.z)),smoothstep(250.,1380.,r)),1.);` +
  end;
export function environment(scene) {
  const u = {};
  for (const k of ["t", "mist", "storm"]) u[k] = { value: 0 };
  const colors = ["highSky", "midSky", "horizon", "deep", "shallow", "disk"];
  for (const k of colors) u[k] = { value: new T.Color() };
  for (const k of ["sun", "wake", "axis"]) u[k] = { value: new T.Vector3() };
  u.axis.value = new T.Vector2();
  function mesh(geometry, fragmentShader, defines = {}) {
    const m = new T.Mesh(
      geometry,
      new T.ShaderMaterial({
        uniforms: u,
        fragmentShader,
        vertexShader: vertex,
        defines,
        side: T.DoubleSide,
      }),
    );
    scene.add(m);
    return m;
  }
  const sky = mesh(new T.SphereGeometry(3900, 32, 16), atmosphere);
  const sea = mesh(new T.PlaneGeometry(4600, 4600, 200, 200), ocean, {
    SURFACE: 1,
  });
  sea.rotation.x = -Math.PI / 2;
  const rainGeo = new T.BufferGeometry(),
    points = [];
  for (let j = 0; j < 2200; j++) {
    const x = 90 * Math.random() - 45,
      y = 44 * Math.random(),
      z = 90 * Math.random() - 45;
    points.push(x, y, z, x + 0.12, y - 0.65, z);
  }
  rainGeo.setAttribute("position", new T.Float32BufferAttribute(points, 3));
  const rain = new T.LineSegments(
    rainGeo,
    new T.LineBasicMaterial({
      color: 0xd7ebff,
      transparent: true,
      opacity: 0.36,
    }),
  );
  const sun = new T.DirectionalLight(),
    fill = new T.HemisphereLight(0xe3efff, 0x536173, 1.86);
  sun.castShadow = true;
  Object.assign(sun.shadow.camera, {
    left: -44,
    right: 44,
    top: 44,
    bottom: -44,
    near: 1,
    far: 170,
  });
  const resolution = innerWidth > 960 ? 2048 : 1024;
  sun.shadow.mapSize.set(resolution, resolution);
  sun.shadow.normalBias = 0.023;
  scene.add(rain, sun, sun.target, fill);
  const tracks = tireMarks(scene);

  function set({ time, weather }) {
    const p = palettes[time];
    colors.forEach((key, i) => u[key].value.set(p[i]));
    u.sun.value.set(-0.245, p[6], -0.96).normalize();
    const night = time === "Night",
      storm = weather === "Storm";
    u.mist.value = weather === "Fog" ? 1 : storm ? 0.4 : 0;
    u.storm.value = storm ? 1 : 0;
    rain.visible = storm || weather === "Rain";
    sun.color.set(p[5]);
    sun.intensity = night ? 0.68 : storm ? 0.85 : 2.76;
    fill.intensity = night ? 0.46 : 1.95;
    sun.position.set(45, 59, 32);
    scene.fog = new T.FogExp2(
      storm ? 0x8fa6b7 : p[2],
      u.mist.value * 0.016 + 0.00128,
    );
  }
  function tick(t, vessel, subject, camera, target) {
    sky.position.copy(camera.position);
    rain.position.set(
      camera.position.x,
      camera.position.y - 10,
      camera.position.z,
    );
    const { x, y, z } = target;
    sun.position.set(x + 45, y + 59, z + 32);
    sun.target.position.copy(target);
    const size = Math.max(
      22,
      Math.min(126, camera.position.distanceTo(target) * 0.68),
    );
    if (sun.shadow.camera.right !== size) {
      Object.assign(sun.shadow.camera, {
        left: -size,
        right: size,
        top: size,
        bottom: -size,
      });
      sun.shadow.camera.updateProjectionMatrix();
    }
    u.t.value = t;
    u.wake.value.z = 0;
    if (vessel) {
      const p = vessel.group.position;
      u.wake.value.set(p.x, p.z, vessel.size * vessel.scale);
      u.axis.value.set(-Math.sin(vessel.yaw), -Math.cos(vessel.yaw));
    }
    if (rain.visible) {
      const a = rainGeo.attributes.position;
      for (let j = 0; j < a.count; j += 2) {
        const y = (points[j * 3 + 1] - ((t * 22) % 44) + 44) % 44;
        a.setY(j, y);
        a.setY(j + 1, y - 0.65);
      }
      a.needsUpdate = true;
    }
  }
  return { set, tick, tracks };
}
