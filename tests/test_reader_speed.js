const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { chromium } = require("playwright");

const root = path.resolve(__dirname, "..");
const chromePath = process.env.CHROME_PATH;

async function setWpm(page, value) {
  await page.evaluate((next) => {
    const input = document.querySelector("#wpm");
    input.value = String(next);
    input.dispatchEvent(new Event("input", { bubbles: true }));
  }, value);
}

async function run() {
  const tmpdir = fs.mkdtempSync(path.join(os.tmpdir(), "scan-read-test-"));
  const source = path.join(tmpdir, "sample.md");
  const output = path.join(tmpdir, "sample-scan-read.html");
  fs.writeFileSync(
    source,
    [
      "# Sample",
      "",
      "## Intro",
      "",
      "Short opening.",
      "",
      "This paragraph is intentionally long enough to wrap across multiple visual lines in the block reader. It gives the scanner enough content to measure, compare speeds, and advance through a paragraph.",
      "",
      "Another paragraph keeps paragraph navigation available.",
    ].join("\n"),
    "utf8"
  );
  execFileSync(
    path.join(root, "bin", "scan-read"),
    [source, "--out", tmpdir, "--no-open"],
    { cwd: root, stdio: "pipe" }
  );

  const launchOptions = { headless: true };
  if (chromePath) launchOptions.executablePath = chromePath;
  const browser = await chromium.launch(launchOptions);
  const page = await browser.newPage({ viewport: { width: 1280, height: 850 } });
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("console", msg => {
    if (msg.type() === "error") errors.push(msg.text());
  });

  await page.goto(`file://${output}`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.selectOption("#chapterSelect", "0");
  await page.click("#wordRsvpMode");
  await setWpm(page, 120);
  const slowWordDelay = await page.evaluate(() => delayFor(segments[state.token]));
  await setWpm(page, 900);
  const fastWordDelay = await page.evaluate(() => delayFor(segments[state.token]));

  await page.click("#rsvpMode");
  await setWpm(page, 120);
  const slowScan = await page.evaluate(() => Number.parseFloat(
    document.querySelector("#focusWord").style.getPropertyValue("--scan-duration")
  ));
  await setWpm(page, 900);
  const fastScan = await page.evaluate(() => Number.parseFloat(
    document.querySelector("#focusWord").style.getPropertyValue("--scan-duration")
  ));
  const initialScan = await page.evaluate(() => ({
    lineFrame: !!document.querySelector(".line-frame"),
    scanTokens: document.querySelectorAll(".scan-token").length,
    activeScanTokens: document.querySelectorAll(".scan-token.active").length,
    lineScanning: document.querySelector("#focusWord")?.classList.contains("line-scanning") || false,
    lineIndex: window.__scanReadDebug?.lineIndex,
    tokenIndex: window.__scanReadDebug?.tokenIndex,
  }));
  await page.click("#nextBtn");
  const advancedScan = await page.evaluate(() => ({
    lineFrame: !!document.querySelector(".line-frame"),
    scanTokens: document.querySelectorAll(".scan-token").length,
    activeScanTokens: document.querySelectorAll(".scan-token.active").length,
    lineScanning: document.querySelector("#focusWord")?.classList.contains("line-scanning") || false,
    lineIndex: window.__scanReadDebug?.lineIndex,
    tokenIndex: window.__scanReadDebug?.tokenIndex,
  }));

  await browser.close();
  const failed = [];
  if (errors.length) failed.push(`browser errors: ${errors.join("; ")}`);
  if (!(slowWordDelay > fastWordDelay)) {
    failed.push(`expected word delay to decrease with WPM, got slow=${slowWordDelay}, fast=${fastWordDelay}`);
  }
  if (!(slowScan > fastScan)) {
    failed.push(`expected scan duration to update with WPM, got slow=${slowScan}, fast=${fastScan}`);
  }
  if (!initialScan.lineFrame || !advancedScan.lineFrame) failed.push("expected block reader line frame");
  if (!initialScan.lineScanning || !advancedScan.lineScanning) failed.push("expected block reader line scanning mode");
  if (initialScan.scanTokens < 2) failed.push(`expected scan tokens inside block reader, got ${initialScan.scanTokens}`);
  if (initialScan.activeScanTokens !== 1) failed.push(`expected 1 active scan token, got ${initialScan.activeScanTokens}`);
  if (advancedScan.activeScanTokens !== 1) failed.push(`expected 1 active scan token after advance, got ${advancedScan.activeScanTokens}`);
  if (
    advancedScan.lineIndex === initialScan.lineIndex &&
    advancedScan.tokenIndex === initialScan.tokenIndex
  ) {
    failed.push("expected next step to advance line scan position");
  }
  if (failed.length) {
    console.error(failed.join("\n"));
    process.exit(1);
  }
  console.log(JSON.stringify({ slowWordDelay, fastWordDelay, slowScan, fastScan, initialScan, advancedScan }, null, 2));
}

run().catch(error => {
  console.error(error);
  process.exit(1);
});
