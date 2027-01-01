const { chromium } = require("playwright");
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
    let p = await b.newPage({ deviceScaleFactor: process.env.SHOTS ? 1 : 0.5 });
    p.setDefaultTimeout(100000);
    p.on("pageerror", (e) => {
      console.log(e);
      process.exitCode = 1;
    });
    for (let [id, w] of [
      ["arleigh-burke", 390],
      ["gerald-ford", 1340],
      ["ssgn-ohio", 320],
      ["makran", 780],
      ["bagheri", 720],
      ["atlas-ocean-gallery", 1150],
    ]) {
      await p.setViewportSize({ width: w, height: 860 });
      await p.goto("http://127.0.0.1:8822/#asset/" + id);
      await p.waitForSelector("[data-clip]");
      let clips = await p
        .locator("[data-clip]")
        .evaluateAll((els) => els.map((e) => e.dataset.clip));
      console.log(id, clips, await p.evaluate(() => document.body.scrollWidth));
      require("node:assert/strict").equal(
        await p.evaluate(() => document.body.scrollWidth),
        w,
      );
      if (process.env.SHOTS)
        await p.screenshot({
          path: process.env.SHOTS + "/" + id + ".jpg",
          quality: 93,
        });
      // Keep short, one-shot clips observable on slow software WebGL.
      await p.locator("model-viewer").evaluate((m) => (m.timeScale = 0.1));
      for (const clip of clips) {
        let btn = p.locator('[data-clip="' + clip + '"]');
        await btn.click();
        await p.waitForFunction((c) => {
          let m = document.querySelector("model-viewer");
          return m.animationName === c && m.currentTime > 0;
        }, clip);
        console.log("played", clip);
        if ((await btn.getAttribute("aria-pressed")) === "true")
          await btn.click();
      }
      if (w === 390)
        for (let k of ["lite", "detail"]) {
          await p.selectOption("#quality", k);
          await p.waitForFunction(
            (k) =>
              document
                .querySelector("model-viewer")
                ?.src.includes("/" + k + "/") &&
              document.querySelector("[data-clip]"),
            k,
          );
          console.log(k);
        }
    }
  } finally {
    await b.close();
  }
})();
