// Render saved, unedited command transcripts; this does not rerun historical tests.
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const puppeteer = require('../../frontend/node_modules/puppeteer-core');

(async () => {
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe',
    headless: true,
    args: ['--no-first-run'],
  });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1100, height: 1000, deviceScaleFactor: 1.5 });
    const names = ['red', 'green', 'git-log'];
    if (require('node:fs').existsSync(path.join(__dirname, 'docker-status.html'))) names.push('docker-status');
    for (const name of names) {
      await page.goto(pathToFileURL(path.join(__dirname, `${name}.html`)).href);
      const height = Math.min(1000, Math.ceil(await page.$eval('body', body => body.getBoundingClientRect().height)) + 56);
      await page.screenshot({ path: path.join(__dirname, `${name}.png`), clip: { x: 0, y: 0, width: 1100, height } });
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exit(1); });
