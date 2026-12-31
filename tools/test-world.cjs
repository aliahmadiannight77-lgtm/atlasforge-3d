const { chromium } = require("playwright"),
  assert = require("node:assert/strict");
(async () => {
  const b = await chromium.launch({
    executablePath: process.env.CHROMIUM,
    args: [
      "--no-sandbox",
      "--enable-unsafe-swiftshader",
      "--use-angle=swiftshader",
    ],
  });
  try {
    const p = await b.newPage({
      viewport: { width: 1540, height: 940 },
      reducedMotion: "reduce",
      hasTouch: true,
    });
    const errors = [];
    p.on("pageerror", (e) => {
      errors.push(e.message);
      console.error(e.message);
    });
    p.on("console", (m) => {
      if (m.type() === "error") {
        errors.push(m.text());
        console.error(m.text().slice(0, 200));
      }
    });
    p.setDefaultTimeout(105000);
    const base = "http://127.0.0.1:8822/#";
    async function shot(name) {
      await p.waitForTimeout(950);
      if (process.env.SHOTS_DIR)
        await p.screenshot({
          path: process.env.SHOTS_DIR + "/" + name + ".jpg",
          quality: 94,
        });
      console.log(name);
      assert.equal(
        await p.evaluate(() => document.documentElement.scrollWidth),
        p.viewportSize().width,
      );
    }
    await p.goto(base + "studio/world");
    await p.waitForFunction(
      () => document.querySelectorAll("#objects button").length === 9,
    );
    await shot("World");
    await p.click("#brush");
    await shot("Options");
    await p.locator('.picker button:has-text("Runway")').click();
    await p.locator("#chart").tap({ position: { x: 10, y: 15 } });
    const before = await p.textContent("#location");
    assert.match(before, /Runway/);
    await p.click("#keep");
    await p.click("#undoTile");
    assert.doesNotMatch(await p.textContent("#location"), /Runway/);
    await p.click("#restore");
    await p.waitForFunction(
      () => document.querySelectorAll("#objects button").length === 9,
    );
    await p.click('[data-tab="Map"]');
    assert.equal(await p.textContent("#location"), before);
    await p.setViewportSize({ width: 320, height: 780 });
    await p.evaluate(() => window.scrollTo(0, 0));
    await shot("Mobile");
    await p.click('[data-tab="Library"]');
    await p.selectOption("#groupFilter", "aircraft");
    assert.equal(await p.locator("#choices button:visible").count(), 10);
    await p.fill("#filterModels", "tomcat");
    await p.click('[data-add="f14"]');
    await p.waitForSelector('#title:text("Tomcat")');
    await shot("Object");
    await p.setViewportSize({ width: 1440, height: 900 });
    await p.goto(base + "asset/atlas-ocean-gallery");
    await p.click("#stern");
    await shot("Inspection");
    await p.click("#deck");
    await shot("FlightDeck");
    await p.click('[data-control="reset"]');
    await p.goto(base + "home");
    await p.waitForSelector("a.preview");
    assert.equal(await p.locator("a.preview").count(), 17);
    assert.equal(
      new Set(await p.locator("a.preview .tag").allTextContents()).size,
      17,
    );
    await p.waitForFunction(
      () => document.querySelector(".stage model-viewer")?.loaded,
    );
    await shot("Home");
    assert.deepEqual(errors, []);
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
