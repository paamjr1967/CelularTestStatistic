const { chromium, webkit } = require("playwright"),
  fs = require("fs"),
  http = require("http"),
  path = require("path");
const base = __dirname;
fs.mkdirSync("runs", { recursive: true });
const server = http.createServer((req, res) => {
  const f = path.join(base, req.url == "/" ? "index.html" : req.url);
  if (
    path.dirname(f) !== base ||
    !/^[a-zA-Z][a-zA-Z_.]+$/.test(path.basename(f)) ||
    !fs.existsSync(f)
  ) {
    res.writeHead(404);
    res.end();
    return;
  }
  res.setHeader(
    "Content-Type",
    ({
      js: "application/javascript",
      html: "text/html",
      css: "text/css",
      svg: "image/svg+xml",
    }[f.split(".").pop()] || "text/plain") + "; charset=utf-8",
  );
  fs.createReadStream(f).pipe(res);
});
server.listen(0, "127.0.0.1", async () => {
  const wk = process.argv.includes("--webkit");
  const b = wk
    ? await webkit.launch({ headless: true })
    : await chromium.launch({ channel: "chrome", headless: true });
  try {
    const p = await b.newPage({
      viewport: { width: 390, height: 844 },
      deviceScaleFactor: 2,
      hasTouch: true,
      isMobile: true,
    });
    p.on("pageerror", (e) => console.log(e.message));
    p.on("console", (m) => {
      if (["warning", "error"].includes(m.type()))
        console.log(m.text().slice(0, 250));
    });
    await p.goto("http://127.0.0.1:" + server.address().port);
    await p.waitForFunction(
      () => ready || !document.getElementById("restart").hidden,
      null,
      { timeout: 130000 },
    );
    if (!(await p.evaluate(() => ready))) throw Error("Worker unavailable");
    const snap = async (name) =>
      p.screenshot({ path: "runs/" + (wk ? "wk" : "") + name + ".png" });
    console.log(await b.version());
    await snap("home");
    for (const width of [320, 375, 430]) {
      await p.setViewportSize({ width, height: 820 });
      console.log(
        width,
        await p.evaluate(() => {
          const bad = [];
          for (const t of menu) {
            openTest(t);
            fresh(true);
            if (document.documentElement.scrollWidth > innerWidth)
              bad.push(t.id);
          }
          return bad;
        }),
      );
    }
    await p.setViewportSize({ width: 390, height: 844 });
    await p.evaluate(() => {
      openTest(menu[38]);
      fresh(true);
    });
    await snap("table");
    await p.click("#run");
    await p.waitForSelector("#answer");
    await p.selectOption("#mode", "engineering");
    await p.waitForFunction(() => !busy);
    await p.locator("#answer").scrollIntoViewIfNeeded();
    await snap("out");
    console.log(await p.innerText("#numbers"));
    await p.click("#fields .tools button:nth-child(4)");
    await p.fill("#clip", "5\t1\n5\t13");
    await p.click("#apply");
    await p.selectOption("#mode", "fixed");
    await p.selectOption("#places", "2");
    await p.click("#run");
    await p.waitForSelector("#answer");
    console.log(await p.innerText("#numbers"));
    await snap("threshold");
    await p.evaluate(() => {
      openTest(menu[6]);
      fresh(false);
    });
    await p.click("#fields .tools button:nth-child(4)");
    await p.fill("#clip", "1,2; 3,4; -1e-3");
    await p.click("#apply");
    await p.locator("#fields input").last().fill("3");
    console.log("parsed", await p.evaluate(() => values()));
    await p.evaluate(() => {
      openTest(menu[77]);
      fresh(true);
    });
    await snap("sheets");
    const result = await p.evaluate(async () => {
      const tests = [];
      for (const t of menu) {
        openTest(t);
        fresh(true);
        document.querySelectorAll("#fields input").forEach((a) => {
          if (a.getAttribute("aria-label") === "Replicates") {
            a.value = "199";
            a.dispatchEvent(new Event("input"));
          }
        });
        const width = document.documentElement.scrollWidth;
        $("run").click();
        while (busy) await new Promise((done) => setTimeout(done, 10));
        tests.push([
          t.id,
          cache,
          $("error").textContent,
          width,
          document.documentElement.scrollWidth,
        ]);
      }
      return tests;
    });
    fs.writeFileSync(
      wk ? "runs/webkit.json" : "runs/browser.json",
      JSON.stringify(result),
    );
    console.log(
      "browser",
      result.length,
      result
        .filter((x) => !x[1] || x[3] > 390 || x[4] > 390)
        .map((x) => [x[0], x[2], x[3], x[4]]),
    );
  } catch (e) {
    process.exitCode = 1;
    console.log(e.stack);
  } finally {
    await b.close();
    server.close();
  }
});
