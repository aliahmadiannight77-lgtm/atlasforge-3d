import * as T from "./vendor/studio.min.js";
export const extent = 1728;
export const stops = [
  ["Airfield", 0, 0, 158],
  ["Port Azure", -122, -288, 105],
  ["Old city", 280, -288, 260],
  ["Fort Cedar", 332, 96, 124],
  ["North peaks", 913, -900, 467],
  ["South camp", 648, 576, 142],
  ["West isles", -886, 128, 695],
  ["Strait", -529, -384, 258],
];
const { sin, cos, abs, min, max, hypot } = Math;
const clamp = (t) => max(0, min(1, t));
function noise(x, z) {
  return (
    0.42 * sin(x * 0.023 + cos(z * 0.018)) +
    0.29 * cos(z * 0.047 + x * 0.018) +
    0.19 * sin(x * 0.104 + z * 0.073) +
    0.1 * cos(z * 0.21 - x * 0.12)
  );
}
function coast(z) {
  return -94 + 51 * sin(z * 0.014) + 21 * cos(z * 0.028) + 14 * sin(z * 0.091);
}
export function relief(x, z) {
  const island =
    355 -
    hypot((x + 944) * 1.13, z - 123) +
    59 * sin(z * 0.024) +
    32 * cos(x * 0.038);
  const north = 246 - hypot(x + 580, z + 880) + 36 * sin(x * 0.053);
  const d = min(
    max(x - coast(z), island, north),
    extent - max(abs(x), abs(z)) - 41,
  );
  if (d < 0) return 0;
  const ramp = clamp(min(d - 12, max(abs(x), abs(z)) - 192) / 96);
  const ridge = clamp((max(abs(z) - 675, x - 710, -x - 495) - 50) / 223);
  const n = noise(x, z);
  const hills =
    ridge *
      (64 +
        42 * sin(0.012 * x + 0.009 * z) +
        36 * cos(0.019 * z) +
        35 * n +
        29 * abs(noise(z, x))) +
    max(0, 7 * n + 2);
  const flat = clamp(
    (min(
      max(abs(x - 84), abs(z) - 624),
      max(abs(x - 332), abs(z - 48) - 672),
      max(abs(x - 648), abs(z - 48) - 672),
      max(abs(z + 288), abs(x - 320) - 420),
      max(abs(z - 96), abs(x - 512) - 320),
      max(abs(z - 576), abs(x - 408) - 324),
      max(abs(x - 300) - 140, abs(z + 288) - 106),
      max(abs(x - 332) - 74, abs(z - 96) - 72),
      max(abs(x - 648) - 77, abs(z - 576) - 73),
      max(abs(x + 95) - 120, abs(z + 288) - 84),
    ) -
      20) /
      78,
  );
  return 0.68 * clamp(d / 10) + max(0, hills) * ramp * flat;
}
// Batched colored faces for scenery, grouped by district for frustum culling.
function batch(scene) {
  const vertices = [],
    colors = [],
    palette = new Map();
  function face(points, color) {
    if (!palette.has(color)) palette.set(color, new T.Color(color));
    const { r, g, b } = palette.get(color);
    for (let j = 2; j < points.length; j++)
      for (const p of [points[0], points[j - 1], points[j]]) {
        vertices.push(...p);
        colors.push(r, g, b);
      }
  }
  function box(x, y, z, w, h, d, c) {
    const ring = (k) =>
      [
        [-1, -1],
        [-1, 1],
        [1, 1],
        [1, -1],
      ].map(([a, b]) => [x + (a * w) / 2, y + k * h, z + (b * d) / 2]);
    const a = ring(0),
      b = ring(1);
    face(b, c);
    for (let j = 0; j < 4; j++) {
      let i = (j + 1) % 4;
      face([a[j], a[i], b[i], b[j]], c);
    }
  }
  function finish() {
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
    geo.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
    geo.computeVertexNormals();
    const mesh = new T.Mesh(
      geo,
      new T.MeshStandardMaterial({
        vertexColors: true,
        side: T.DoubleSide,
        roughness: 0.83,
      }),
    );
    mesh.castShadow = mesh.receiveShadow = true;
    scene.add(mesh);
    return mesh;
  }
  return { box, face, finish };
}
function boat(scene, x, z, i) {
  const { face, box, finish } = batch(scene);
  const color = [0x16627a, 0x9c4330, 0x275378, 0x318479][i % 4],
    wood = 0x9a603b,
    ivory = 0xffecc7;
  function ring(w, y, l) {
    return [
      [0, y + 0.87, -l],
      [-w * 0.78, y + 0.3, -l * 0.66],
      [-w, y, 0],
      [-w * 0.85, y, l * 0.76],
      [w * 0.85, y, l * 0.76],
      [w, y, 0],
      [w * 0.78, y + 0.3, -l * 0.66],
    ];
  }
  const rings = [
    ring(1.59, -1, 7),
    ring(2.42, 0.51, 8.52),
    ring(2.51, 1.52, 9),
    ring(2.57, 1.73, 9.12),
  ];
  for (let k = 0; k < 3; k++)
    for (let j = 0; j < 7; j++) {
      const h = (j + 1) % 7;
      face(
        [rings[k][j], rings[k][h], rings[k + 1][h], rings[k + 1][j]],
        [0x843726, color, ivory][k],
      );
    }
  face(rings[3], wood);
  box(0, 1.74, 3, 3.98, 2.1, 4.76, ivory);
  box(0, 3.85, 3, 4.4, 0.24, 5.25, color);
  box(0, 4.09, 3, 3.26, 1.4, 3.37, ivory);
  box(0, 5.5, 3, 3.87, 0.22, 4, color);
  for (let j = -1; j < 2; j++) {
    box(j, 4.5, 1.3, 0.77, 0.71, 0.12, 0x203949);
    box(j, 2.51, 0.59, 0.79, 0.78, 0.13, 0x173040);
  }
  for (const s of [-1, 1])
    for (let j = 0; j < 4; j++) {
      box(2 * s, 2.41, 1.5 + j, 0.12, 0.87, 0.61, 0x254655);
      box(1.65 * s, 4.45, 1.89 + j * 0.72, 0.11, 0.73, 0.47, 0x274551);
    }
  box(0, 1.85, -2, 0.19, 7.83, 0.19, wood);
  box(0, 8, -2, 4.1, 0.15, 0.15, wood);
  box(0.76, 9, -2, 1.59, 0.63, 0.036, color);
  for (let j = 0; j < 5; j++)
    box(
      0.83 * (j % 2 ? 1 : -1),
      1.87,
      -3 - j * 0.62,
      1.2,
      0.83,
      0.88,
      j % 2 ? 0xa36942 : 0xd9a05f,
    );
  const m = finish();
  m.position.set(x, 0, z);
  m.rotation.y = 0.07 * ((i % 3) - 1);
  return m;
}
export function region(scene, blocks) {
  function solid(x, z, w, d) {
    blocks.push([x, z, w / 2 + 0.6, d / 2 + 0.6]);
  }
  const boats = [];
  let seed = 427;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let gx = -4; gx <= 4; gx++)
    for (let gz = -4; gz <= 4; gz++) {
      if (!gx && !gz) continue;
      const geo = new T.PlaneGeometry(384, 384, 48, 48);
      geo.rotateX(-Math.PI / 2);
      const p = geo.attributes.position,
        cols = [],
        c = new T.Color(),
        trees = batch(scene);
      let land = false,
        count = 0;
      for (let j = 0; j < p.count; j++) {
        let x = gx * 384 + p.getX(j),
          z = gz * 384 + p.getZ(j),
          y = relief(x, z);

        p.setY(j, y || -1.6);
        if (y) land = true;
        let n = noise(x, z);
        c.set(
          y > 145 + 24 * n
            ? 0xe5e6db
            : y > 48
              ? 0x746e64
              : y < 0.6 || z > 440
                ? 0xcba676
                : y > 14
                  ? 0x51653e
                  : 0x798750,
        );
        c.multiplyScalar(0.84 + 0.28 * n + rand() * 0.16);
        cols.push(c.r, c.g, c.b);
        if (y > 3 && y < 42 && rand() < 0.11 && z < 440) {
          count++;
          let h = 3 + rand() * 8;
          for (let i = 0; i < 5; i++) {
            let b = (k) => [
              x + cos(k * 1.257) * h * 0.29,
              y - 1.5,
              z + sin(k * 1.257) * h * 0.29,
            ];
            trees.face([b(i + 1), b(i), [x, y + h, z]], 0x235038);
          }
        }
      }
      if (!land) {
        geo.dispose();
        continue;
      }
      geo.setAttribute("color", new T.Float32BufferAttribute(cols, 3));
      geo.computeVertexNormals();
      const terrain = new T.Mesh(
        geo,
        new T.MeshStandardMaterial({ vertexColors: true, roughness: 1 }),
      );
      terrain.position.set(gx * 384, 0, gz * 384);
      terrain.receiveShadow = true;
      scene.add(terrain);
      if (count) trees.finish();
    }
  const road = batch(scene);
  function avenue(x, z, l, vertical) {
    const strip = (u, v, w, d, y, c) =>
      road.box(
        x + (vertical ? u : v),
        y,
        z + (vertical ? v : u),
        vertical ? w : d,
        0.026,
        vertical ? d : w,
        c,
      );
    strip(0, 0, 13, l, 0.69, 0x939187);
    strip(0, 0, 10.8, l, 0.73, 0x40464b);
    for (let s of [-1, 1]) strip(s * 4.84, 0, 0.151, l, 0.765, 0xeae3c8);
    for (let j = -l / 2; j < l / 2; j += 9)
      strip(0, j, 0.18, 4, 0.79, 0xf6c776);
  }
  for (let x of [332, 648]) avenue(x, 48, 1344, true);
  avenue(84, -408, 432, true);
  avenue(84, 408, 432, true);
  avenue(320, -288, 840, false);
  avenue(512, 96, 640, false);
  avenue(408, 576, 648, false);
  road.finish();
  const city = batch(scene);
  for (let x of [212, 252, 292, 350, 390]) avenueCity(x);
  function avenueCity(x) {
    city.box(x, 0.72, -288, 8, 0.08, 207, 0x4c5051);
    for (let t = -96; t <= 96; t += 8)
      city.box(x, 0.804, -288 + t, 0.16, 0.03, 3, 0xeed6aa);
    for (let t = -92; t < 92; t += 13) {
      if (abs(t) < 10) continue;
      city.box(x + 5, 0.83, -288 + t, 0.26, 3, 0.26, 0x6b5134);
      city.box(x + 5, 3, -288 + t, 2.1, 2.93, 2.1, 0x34593c);
    }
    for (let z of [-368, -328, -248, -208]) {
      city.box(x + 18, 0.72, z - 20, 40, 0.11, 7, 0x484b4f);
      for (let i of [0, 1])
        for (let j of [0, 1]) {
          const X = x + 11 + i * 15,
            Z = z - 8 + j * 16,
            h = 6 + rand() ** 2 * 46,
            w = 10 + rand() * 3;
          const base = [0xc9bdab, 0x98a5ac, 0xe0d5bd, 0x667987, 0xb59479][
            Math.floor(rand() * 5)
          ];
          solid(X, Z, w, w);
          city.box(X, 0.68, Z, w, h, w, base);
          city.box(X, h + 0.7, Z, w + 0.37, 0.45, w + 0.37, 0xeee7d7);
          city.box(X + 2, h + 1, Z, 4, 1.34, 3, 0x939897);
          for (let k = 3; k < h; k += 3.4)
            city.box(X, k, Z, w + 0.084, 1.64, w + 0.084, 0x345368);
          for (let a of [-1, 1])
            for (let b of [-1, 1])
              city.box(
                X + a * w * 0.49,
                0.72,
                Z + b * w * 0.49,
                0.52,
                h,
                0.52,
                base,
              );
        }
    }
  }
  city.finish();
  for (let [x, z] of [
    [332, 96],
    [648, 576],
  ]) {
    const camp = batch(scene),
      b = camp.box;
    for (const s of [-1, 1]) {
      b(x + 31 * s, 0.7, z, 48, 0.09, 92, 0xbda989);
      for (const j of [-3, -2, -1, 1, 2, 3]) {
        let X = x + 30 * s,
          Z = z + j * 13;
        solid(X, Z, 26, 9);
        b(X, 0.79, Z, 26, 4.7, 9, 0xc1b492);
        b(X, 5.49, Z, 27, 0.36, 10, 0x4c5844);
        for (let k of [-1, 1]) {
          camp.face(
            [
              [X - 13.5, 5.84, Z + k * 5],
              [X + 13.5, 5.84, Z + k * 5],
              [X + 13.5, 7.36, Z],
              [X - 13.5, 7.36, Z],
            ],
            k === 1 ? 0x465640 : 0x566149,
          );
          camp.face(
            [
              [X + k * 13.5, 5.84, Z - 5],
              [X + k * 13.5, 5.84, Z + 5],
              [X + k * 13.5, 7.36, Z],
            ],
            0xadb09b,
          );
        }
        for (let u = -4; u <= 4; u++)
          for (let v of [-1, 1])
            b(X + u * 2.71, 2.16, Z + 4.54 * v, 1.62, 1.91, 0.1, 0x283633);
        b(X - s * 13, 1, Z, 0.14, 3, 2, 0x4a5340);
      }
      for (let t of [-1, 1]) {
        let X = x + s * 56,
          Z = z + t * 48;
        b(X, 1, Z, 3, 10, 3, 0x928568);
        b(X, 10, Z, 6, 2.8, 6, 0x354849);
        b(X, 12.85, Z, 7, 0.54, 7, 0x535f48);
        solid(x + s * 56, z + t * 28, 1, 41);
        solid(x + s * 32, z + t * 48, 48, 1);
        b(x + s * 56, 0.68, z + t * 28, 1, 2.4, 41, 0x87836c);
        b(x + s * 32, 0.68, z + t * 48, 48, 2.4, 1, 0x87836c);
      }
    }
    camp.finish();
  }
  const port = batch(scene);
  port.box(-51, -1, -288, 115, 2.1, 119, 0x96948a);
  for (let j = -1; j <= 1; j++) {
    port.box(-145, -0.31, -288 + j * 45, 79, 1.48, 6.6, 0x977357);
    for (let k = 0; k < 10; k++)
      port.box(-113 - k * 7, -1, -285 + j * 45, 0.67, 2.9, 0.67, 0x503b2b);
    for (let k = 0; k < 3; k++)
      boats.push(boat(scene, -120 - 23 * k, -302 + 45 * j, 3 * j + k + 3));
  }
  for (let i = 0; i < 6; i++)
    for (let j = 0; j < 5; j++)
      port.box(
        -92 + i * 12,
        1.12,
        -243 - j * 6,
        10,
        3,
        4.4,
        [0xb25335, 0x285574, 0x4a7871, 0xb78d45][(i + j) % 4],
      );
  for (let x of [-85, -44]) {
    solid(x, -321, 31, 24);
    port.box(x, 1.1, -321, 31, 9, 24, 0xa7a699);
    port.box(x, 10.1, -321, 32, 0.84, 25, 0x586673);
  }
  for (let x of [-85, -44]) {
    for (let j = 0; j < 4; j++)
      port.box(x - 11 + j * 7.3, 1.1, -308.9, 5.45, 6.1, 0.42, 0x485463);
  }
  port.finish();
  return (t) =>
    boats.forEach((b, i) => {
      b.position.y = 0.12 * sin(t * 1.37 + i);
      b.rotation.z = 0.034 * sin(t * 1.13 + i * 3);
    });
}
