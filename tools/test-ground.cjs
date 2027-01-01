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
    const p = await b.newPage();
    p.setDefaultTimeout(90000);
    p.on("pageerror", (e) => {
      console.error(e);
      process.exitCode = 1;
    });
    for (const [id, width, clips] of [
      ["aegis-field", 1320, ["Drive", "Elevate", "Launch", "Radar"]],
      ["beacon-arc", 360, ["Drive", "Radar"]],
      ["ridge-8", 768, ["Drive", "Elevate", "Launch"]],
      ["ember-6", 360, ["Drive", "Elevate", "Launch"]],
      ["granite-10", 1320, ["Drive", "Elevate", "Launch"]],
    ]) {
      await p.setViewportSize({ width, height: 892 });
      await p.goto("http://127.0.0.1:8822/#asset/" + id);
      await p.waitForSelector("[data-clip]");
      assert.deepEqual(
        await p
          .locator("[data-clip]")
          .evaluateAll((bs) => bs.map((x) => x.dataset.clip)),
        clips,
      );
      assert.equal(await p.evaluate(() => document.body.scrollWidth), width);
      for (const c of clips) {
        await p.evaluate((c) => {
          document.querySelector("model-viewer").timeScale = 0.1;
          document.querySelector('[data-clip="' + c + '"]').click();
        }, c);
        await p.waitForFunction((c) => {
          const m = document.querySelector("model-viewer");
          return m.animationName === c && m.currentTime > 0 && !m.paused;
        }, c);
        console.log(id, c);
        if (process.env.SHOTS && (c === "Launch" || c === "Radar")) {
          await p.evaluate((c) => {
            const m = document.querySelector("model-viewer");
            m.pause();
            m.currentTime = (c === "Launch" ? 2.84 : 0.68) / m.timeScale;
          }, c);
          await p.waitForTimeout(950);
          await p.screenshot({
            path: process.env.SHOTS + "/" + id + c + ".jpg",
            quality: 95,
          });
        }
        await p.locator("[data-control=reset]").evaluate((b) => b.click());
        assert.equal(
          await p.locator("[data-clip][aria-pressed=true]").count(),
          0,
        );
      }
    }
  } finally {
    await b.close();
  }
})();
