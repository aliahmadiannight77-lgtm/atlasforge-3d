const { chromium } = require("playwright"),
  assert = require("node:assert/strict");
const base = "http://127.0.0.1:8822/#";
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
    p.on("pageerror", (e) => console.log("ERR", e.message));
    p.on("console", (m) => {
      if (m.type() === "error") console.log("console", m.text().slice(0, 1300));
    });
    p.setDefaultTimeout(24000);
    await p.goto(base + "studio/onyx");
    await p.waitForSelector("#vehicle");
    await p.click("#vehicle");
    await p.locator('.picker button:has-text("Ember")').click();
    await p.waitForSelector('#title:text("Ember")');
    await p.keyboard.down("w");
    await p.waitForFunction(() => +document.querySelector("#x").value > 84.02);
    await p.keyboard.up("w");
    console.log("post pick keyboard OK");
    await p.goto(base + "asset/ember");
    await p.click("#quality");
    await p.click('.picker button:has-text("Lightweight")');
    await p.waitForFunction(() =>
      document
        .querySelector(".heading a[download]")
        ?.href.includes("lite/ember"),
    );
    console.log("quality OK");
    await p.goto(base + "compare/ember");
    await p.click(".pair section:first-child select");
    await p.fill(".picker input", "Arden");
    await p.keyboard.press("Enter");
    assert.equal(
      await p.inputValue(".pair section:first-child select"),
      "arden",
    );
    console.log("compare OK");
    await p.goto(base + "library");
    await p.click("#category");
    await p.fill(".picker input", "Armor");
    await p.keyboard.press("Enter");
    await p.waitForURL("**/#models/armor");
    await p.waitForFunction(() =>
      document.querySelector("#page h1")?.textContent.startsWith("Armor"),
    );
    assert.equal(await p.locator(".preview").count(), 11);
    console.log("filter OK");
    await p.click("#sort");
    await p.keyboard.press("ArrowDown");
    await p.keyboard.press("Enter");
    assert.equal(await p.inputValue("#sort"), "name");
    console.log("sort OK");
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
