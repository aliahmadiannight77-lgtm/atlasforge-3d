const { chromium } = require("playwright"),
  assert = require("node:assert/strict");
(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM,
    args: [
      "--no-sandbox",
      "--enable-unsafe-swiftshader",
      "--use-angle=swiftshader",
    ],
  });
  try {
    const p = await browser.newPage({
      viewport: { width: 1420, height: 910 },
      reducedMotion: "reduce",
      hasTouch: true,
    });
    p.setDefaultTimeout(75000);
    const errors = [];
    p.on("pageerror", (e) => {
      errors.push(e.message);
      console.error(e.message);
    });
    p.on("console", (m) => {
      if (m.type() === "error") errors.push(m.text());
    });
    const snap = async (name) => {
      if (process.env.SHOTS_DIR)
        await p.screenshot({
          path: process.env.SHOTS_DIR + "/" + name + ".jpg",
          quality: 95,
        });
      console.log(name);
    };
    await p.goto("http://127.0.0.1:8822/#studio/arden");
    await p.waitForSelector("#turretAngle");
    await p.selectOption("#renderMode", "Performance", { force: true });
    console.log("loaded");
    await p.click("#shotSound");
    assert.equal(await p.getAttribute("#shotSound", "aria-pressed"), "true");
    await p.keyboard.down("q");
    await p.waitForFunction(
      () => +document.querySelector("#turretAngle").value > 12,
    );
    await p.keyboard.up("q");
    console.log("turned");
    assert.equal(await p.inputValue("#yaw"), "-30");
    await p.selectOption("#rate", ".25", { force: true });
    await p.keyboard.press("f");
    await p.waitForFunction(() =>
      document.querySelector("#hud").textContent.includes("Shots 1"),
    );
    await p.evaluate(() => document.querySelector("#studioPlay").click());
    await snap("Turret");
    await p.setViewportSize({ width: 320, height: 780 });
    const start = +(await p.inputValue("#turretAngle"));
    await p.selectOption("#rate", "1", { force: true });
    await p.keyboard.down("e");
    await p.waitForFunction(
      (v) => +document.querySelector("#turretAngle").value < v - 3,
      start,
    );
    await p.keyboard.up("e");
    console.log("reverse");
    await p.waitForSelector('[data-drive=f][data-loading="false"]');
    console.log("ready");
    await p.locator("[data-drive=f]").tap();
    console.log(await p.textContent("#hud"));
    await p.waitForFunction(() =>
      document.querySelector("#hud").textContent.includes("Shots 2"),
    );
    await snap("TankMobile");
    assert.equal(
      await p.evaluate(() => document.documentElement.scrollWidth),
      320,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
