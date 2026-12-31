import assert from "node:assert/strict";
import { advance } from "../dist/assets/tracked.js";
const start = () => ({ speed: 0, x: 0, z: 0, yaw: 0 });
const step = (a, keys, n, h) => {
  for (let i = 0; i < n; i++) advance(a, new Set(keys), h);
  return a;
};
const a = step(start(), "w", 120, 1 / 60);
assert.ok(a.x > 0 && a.z === 0 && a.speed === 10);
assert.equal(step(a, "", 60, 1 / 60).speed, 0);
assert.equal(step(start(), "s", 60, 1 / 60).speed, -5);
assert.ok(step(start(), "wd", 30, 1 / 30).z > 0);
assert.ok(step(start(), "wa", 30, 1 / 30).z < 0);
const slow = step(start(), "wa", 60, 1 / 30),
  fast = step(start(), "wa", 240, 1 / 120);
assert.ok(Math.hypot(slow.x - fast.x, slow.z - fast.z) < 0.0001);
const blocked = step(start(), "w", 600, 1 / 60);
assert.ok(blocked.x <= 56 && blocked.x > 55.9);
assert.deepEqual(step(start(), "wsad", 30, 1 / 30), start());
const beach = start();
advance(beach, new Set("w"), 15, 186, (x) => (x < 73 ? 0.68 : 0));
assert.ok(beach.x > 72.9 && beach.x < 73);
assert.equal(beach.speed, 0);
console.log("10 movement checks passed");
