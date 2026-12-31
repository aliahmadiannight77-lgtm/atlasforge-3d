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
      viewport: { width: 1290, height: 800 },
      reducedMotion: "reduce",
    });
    p.setDefaultTimeout(90000);
    const errors = [];
    p.on("pageerror", (e) => {
      errors.push(e.message);
      console.error(e.message);
    });
    p.on("console", (m) => {
      if (m.type() === "error") {
        errors.push(m.text());
        console.error(m.text().slice(0, 160));
      }
    });
    await p.goto("http://127.0.0.1:8822/#studio");
    await p.waitForFunction(
      () => document.querySelectorAll("#objects button").length === 9,
    );
    const canvas = await p.locator("#world canvas").elementHandle();
    assert.equal(await p.locator("#links a[href^='#studio']").count(), 1);
    for (let i = 0; i < 8; i++) {
      await p.click('[data-stop="' + i + '"]');
      assert.equal(
        await canvas.evaluate(
          (n) => n === document.querySelector("#world canvas"),
        ),
        true,
      );
      assert.equal(await p.locator("#objects button").count(), 9);
    }
    console.log("8 destinations, one live scene");
    await p.selectOption("#startAt", "332,96");
    await p.click("#driveTank");
    await p.waitForSelector("#turretAngle");
    assert.equal(await p.inputValue("#x"), "332");
    await p.keyboard.down("w");
    await p.waitForFunction(() => +document.querySelector("#x").value > 332.5);
    await p.keyboard.up("w");
    await p.click("#studioPlay");
    await p.click("#keep");
    const saved = await p.evaluate(() =>
      JSON.parse(localStorage["atlas-scene"]),
    );
    assert.equal(saved.items.length, 9);
    assert.ok(saved.items[saved.selected].x > 332);
    console.log("driving in camp and saving passed");
    assert.deepEqual(errors, []);
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
