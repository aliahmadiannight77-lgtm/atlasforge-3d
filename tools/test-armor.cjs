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
    const snap = async (n) => {
      await p.waitForTimeout(600);
      if (out)
        await p.screenshot({ path: out + "/" + n + ".jpg", quality: 93 });
      console.log(
        n,
        await p.evaluate(() => [
          innerWidth,
          document.documentElement.scrollWidth,
        ]),
      );
    };
    await p.goto(base + "studio/arden");
    await p.waitForSelector("#objects button", { state: "attached" });
    console.log(
      "loaded",
      await p.evaluate(() => [
        document.querySelector("#drive").hidden,
        document.querySelector(".studioHeading h1").textContent,
        document.querySelector("#title").textContent,
      ]),
    );
    await snap("Drive");
    await p.click("#vehicle");
    await p.waitForSelector(".picker[open]");
    await snap("Options");
    await p.fill(".picker input", "Sirocco");
    await p.keyboard.press("Enter");
    await p.waitForSelector('#title:text("Sirocco")');
    await p.focus("#turretAngle");
    await p.keyboard.press("End");
    await p.keyboard.press("Home");
    await p.keyboard.press("ArrowRight");
    await p.evaluate(() => {
      let s = document.querySelector("#turretAngle");
      s.value = 18;
      s.dispatchEvent(new Event("input"));
      s.blur();
    });
    await p.keyboard.down("w");
    await p.waitForFunction(() => +document.querySelector("#x").value > 85);
    await p.keyboard.up("w");
    await p.click("#studioPlay");
    await p.click("#keep");
    const data = await p.evaluate(
      () => JSON.parse(localStorage["atlas-scene"]).items[0],
    );
    console.log(data);
    assert.equal(data.turretAngle, 18);
    assert.ok(data.x > 0);
    await snap("Sirocco");
    await p.setViewportSize({ width: 390, height: 844 });
    await p.waitForTimeout(400);
    await p.click("#homeView");
    await snap("Phone");
    const start = +(await p.inputValue("#x"));
    const target = await p.locator("[data-drive=w]").boundingBox();
    const session = await p.context().newCDPSession(p);
    await session.send("Input.dispatchTouchEvent", {
      type: "touchStart",
      touchPoints: [{ x: target.x + 14, y: target.y + 14 }],
    });
    await p.waitForFunction(
      (x) => +document.querySelector("#x").value > x,
      start,
    );
    await session.send("Input.dispatchTouchEvent", {
      type: "touchEnd",
      touchPoints: [],
    });
    await p.click("#studioPlay");
    console.log("touch drive passed");
    await p.tap("#vehicle");
    await p.waitForSelector(".picker[open]");
    await snap("OptionsPhone");
    await p.keyboard.press("Escape");
    await p.tap("#search");
    await p.fill("#query", "tank");
    await snap("Search");
    await p.keyboard.press("Escape");
    await p.setViewportSize({ width: 1340, height: 880 });
    for (const m of require("../dist/catalog.json").models.filter(
      (m) => m.tracked,
    )) {
      await p.selectOption("#vehicle", m.id);
      await p.waitForFunction(
        (n) => document.querySelector("#title").textContent === n,
        m.name,
      );
      assert.ok(await p.isVisible("#drive"));
      console.log("pass", m.name);
    }
    await p.click("#restore");
    await p.waitForFunction(
      () => document.querySelector("#title").textContent === "Sirocco 12",
    );
    await p.click("#objects button");
    assert.equal(await p.inputValue("#turretAngle"), "18");
    assert.deepEqual(errors, []);
    console.log("restore passed");
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
