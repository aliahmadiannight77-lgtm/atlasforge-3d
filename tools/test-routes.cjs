const { chromium } = require("playwright"),
  assert = require("node:assert/strict");
const base = "http://127.0.0.1:8822/#",
  out = process.env.SHOTS_DIR;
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
      viewport: { width: 1440, height: 900 },
      reducedMotion: "reduce",
      hasTouch: true,
    });
    const errors = [];
    p.on("pageerror", (e) => errors.push(e.message));
    p.on("console", (m) => {
      if (m.type() === "error") console.log("console", m.text().slice(0, 1300));
    });
    p.setDefaultTimeout(65000);
    const shots = async (name) => {
      await p.waitForTimeout(550);
      if (out)
        await p.screenshot({ path: out + "/" + name + ".jpg", quality: 92 });
      assert.equal(
        await p.evaluate(() => document.documentElement.scrollWidth),
        p.viewportSize().width,
      );
      console.log(name);
    };
    const white = async () => {
      await p.waitForFunction(
        () => document.querySelector(".stage model-viewer")?.loaded,
      );
      assert.ok(
        await p.evaluate(
          () =>
            [...document.querySelectorAll(".stage, model-viewer")].every(
              (v) =>
                getComputedStyle(v).backgroundColor === "rgb(255, 255, 255)",
            ) && !document.querySelector("#world"),
        ),
      );
    };
    let studio = false;
    p.on("request", (r) => {
      if (r.url().endsWith("/studio.js")) studio = true;
    });
    await p.goto(base + "library");
    await white();
    await p.click("button[data-theme=dark]");
    await white();
    assert.equal(await p.inputValue("#category"), "library");
    await shots("LibraryDark");
    await p.selectOption("#category", "models/aircraft");
    await p.waitForURL("**/#models/aircraft");
    await white();
    assert.equal(await p.locator("a.preview").count(), 10);
    await p.selectOption("#category", "library");
    await p.waitForURL("**/#library");
    await white();
    assert.equal(await p.locator("a.preview").count(), 75);
    console.log("category OK");
    await p.click('a.preview[data-id="f35-visual"]');
    await p.waitForSelector("#quality");
    await white();
    await shots("WhiteModel");
    assert.equal(studio, false);
    await p.click('.actionShelf a[href^="#studio"]');
    await p.waitForSelector('#title:text("Kestrel 07")');
    await shots("JetStudio");
    await p.click("#exitStudio");
    await white();
    assert.ok(p.url().endsWith("asset/f35-visual"));
    console.log("back OK");
    await p.click("button[data-theme=light]");
    await white();
    await p.setViewportSize({ width: 320, height: 760 });
    await shots("PhoneAsset");
    await p.click("#menu");
    await p.click('#links a[href="#studio"]');
    await p.waitForFunction(
      () => document.querySelectorAll("#objects button").length === 9,
    );
    await shots("PhoneStudio");
    assert.equal(await p.locator("#links a[href^='#studio']").count(), 1);
    await p.click('[data-tab="Library"]');
    await p.click('[data-add="reef"]');
    await p.waitForSelector('#title:text("Reef 09")');
    assert.equal(
      await p.locator(".studioHeading h1").textContent(),
      "Open world",
    );
    console.log("added vessel");
    await p.click("#exitStudio");
    await white();
    assert.ok(p.url().endsWith("#library"));
    assert.deepEqual(errors, []);
    console.log("done");
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
