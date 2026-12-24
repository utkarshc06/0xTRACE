// Emulate Render TLS termination. All traffic stays on the temporary test listener.
import { chromium } from "playwright-core";
import assert from "node:assert/strict";
import http from "node:http";

const host = "trace-test.onrender.com";
const base = "https://" + host;
const port = Number(process.argv[2]);
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  const page = await browser.newPage({ serviceWorkers: "block" });
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  page.setDefaultTimeout(7000);
  await page.route("**/*", async route => {
    const req = route.request();
    const url = new URL(req.url());
    if (url.origin !== base) {
      errors.push("External request");
      return route.abort();
    }
    const headers = { ...req.headers(), host };
    delete headers["accept-encoding"];
    const response = await new Promise((resolve, reject) => {
      const proxy = http.request({
        hostname: "127.0.0.1", port, method: req.method(),
        path: url.pathname + url.search, headers,
      }, resolve);
      proxy.on("error", reject);
      proxy.end(req.postDataBuffer());
    });
    const chunks = [];
    for await (const chunk of response) chunks.push(chunk);
    if (response.statusCode !== 200) errors.push(url.pathname + " " + response.statusCode);
    const outgoing = { ...response.headers };
    delete outgoing["transfer-encoding"];
    delete outgoing.connection;
    await route.fulfill({ status: response.statusCode, headers: outgoing, body: Buffer.concat(chunks) });
  });
  const click = name => page.getByRole("button", { name, exact: true }).click();
  await page.goto(base);
  await page.getByText(/PUBLIC DEMO · Synthetic security evidence/).waitFor();
  await page.getByText("Incident activity").waitFor();
  await click("Incidents");
  await click("#1");
  await page.getByText("Evidence timeline").waitFor();
  assert.equal(await page.getByText("Save review").count(), 0);
  assert.equal(await page.getByLabel("Analyst note").count(), 0);
  await click("Analyze incident");
  await page.getByText("Deterministic", { exact: true }).waitFor();
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: "Report" }).click();
  assert.equal((await download).suggestedFilename(), "incident-1.txt");
  await click("Ask Copilot");
  await click("Why this risk score?");
  await page.getByText(/contributing factors/).waitFor();
  await click("Detection rules");
  await page.getByText("Reviewed detection catalog").waitFor();
  await click("Infrastructure");
  await page.getByText("Lab topology").waitFor();
  await click("MITRE ATT&CK");
  await page.getByText("T1110.001").waitFor();
  await click("AI settings");
  await page.getByText("Private lab architecture").waitFor();
  assert.equal(await page.getByText("Check local model").count(), 0);
  await page.setViewportSize({ width: 390, height: 844 });
  await click("Navigation");
  await click("Overview");
  await page.getByText("Incident activity").waitFor();
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert.deepEqual(errors, []);
  console.log("Hosted HTTPS simulation passed all seven pages");
} finally {
  await browser.close();
}
