// Real frontend integration check: no mocked API responses or edited screenshots.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const puppeteer = require('../../../frontend/node_modules/puppeteer-core');
const base = process.env.P11B_BASE_URL || 'http://localhost:8080';
const apiBase = `${base}/api`;
const results = [];
const record = message => { results.push(message); console.log(message); };

(async () => {
  const email = `p11b-${Date.now()}@example.test`;
  const password = 'P11bDemo123!';
  const registration = await fetch(`${apiBase}/register`, {
    method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({ name: 'Demo Favorit P11b', email, password, password_confirmation: password }),
  });
  assert.equal(registration.status, 201);
  const { token } = await registration.json();
  const headers = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json', Accept: 'application/json' };
  const catalog = await (await fetch(`${apiBase}/books`, { headers })).json();
  if (catalog.data.length < 4) {
    const response = await fetch(`${apiBase}/books`, {
      method: 'POST', headers,
      body: JSON.stringify({ title: 'Refactoring: Improving the Design of Existing Code', author: 'Martin Fowler',
        isbn: `P11B-${Date.now()}`, publisher: 'Addison-Wesley', year: 2018,
        description: 'Buku keempat untuk demonstrasi batas tiga favorit.' }),
    });
    assert.equal(response.status, 201);
  }
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/BraveSoftware/Brave-Browser/Application/brave.exe',
    headless: false, args: ['--no-first-run'],
  });
  try {
    const page = await browser.newPage();
    const pageErrors = [];
    const apiResponses = [];
    page.on('pageerror', error => pageErrors.push(error.message));
    page.on('response', response => {
      if (response.url().includes('/api/favorites')) apiResponses.push({
        method: response.request().method(), status: response.status(),
      });
    });
    await page.setViewport({ width: 1600, height: 1100, deviceScaleFactor: 1 });
    await page.goto(base, { waitUntil: 'networkidle0' });
    await page.type('#login-email', email);
    await page.type('#login-password', password);
    await page.click('form button[type="submit"]');
    await page.waitForFunction(() => document.querySelector('.favorites-toolbar')?.textContent.includes('0/3'));
    await page.waitForFunction(() => document.querySelectorAll('.clean-table tbody tr').length >= 4);
    const count = async number => page.waitForFunction(n =>
      document.querySelector('.favorites-toolbar')?.textContent.includes(`${n}/3`), {}, number);
    const clickFavorite = async index => {
      const rows = await page.$$('.clean-table tbody tr');
      const button = await rows[index].$('button.favorite');
      await button.click();
    };
    const capture = async name => {
      const section = await page.$('.catalog-section');
      await section.screenshot({ path: path.join(__dirname, name), type: 'jpeg', quality: 95 });
    };
    for (let index = 0; index < 3; index++) {
      await clickFavorite(index);
      await count(index + 1);
    }
    record('PASS AC1: tiga penambahan lewat tombol frontend menghasilkan 201 dan penghitung 3/3.');
    await capture('frontend-three.jpg');

    await clickFavorite(3);
    await page.waitForFunction(() => document.querySelector('.favorite-feedback.error')?.textContent.includes('Maksimal 3 buku favorit per pengguna.'));
    assert.equal(await page.$eval('.favorites-toolbar strong', node => node.textContent.trim()), 'Favorit saya: 3/3');
    assert.equal(await page.$$eval('button.favorite.selected', nodes => nodes.length), 3);
    record('PASS AC2/AC7: klik buku keempat ditolak 422; pesan terlihat, jumlah tetap 3, status buku tidak berubah.');
    await capture('frontend-limit.jpg');

    await page.reload({ waitUntil: 'networkidle0' });
    await count(3);
    assert.equal(await page.$$eval('button.favorite.selected', nodes => nodes.length), 3);
    record('PASS AC1: setelah reload, tiga favorit tetap tersimpan dari API.');

    await page.click('.favorites-filter input');
    await page.waitForFunction(() => document.querySelectorAll('.clean-table tbody tr').length === 3);
    record('PASS AC7: filter Hanya favorit saya menampilkan tepat tiga buku.');
    await capture('frontend-filter.jpg');

    await clickFavorite(0);
    await count(2);
    await page.waitForFunction(() => document.querySelectorAll('.clean-table tbody tr').length === 2);
    record('PASS AC6: hapus favorit menghasilkan 204, penghitung dan filter berubah menjadi dua.');
    await capture('frontend-remove.jpg');

    await page.click('.favorites-filter input');
    await page.waitForFunction(() => document.querySelectorAll('.clean-table tbody tr').length >= 4);
    await clickFavorite(3);
    await count(3);
    record('PASS AC6: slot yang dibebaskan menerima buku keempat dengan 201.');
    assert.deepEqual(pageErrors, []);
    assert.equal(apiResponses.filter(r => r.method === 'POST' && r.status === 201).length, 4);
    assert.equal(apiResponses.filter(r => r.method === 'POST' && r.status === 422).length, 1);
    assert.equal(apiResponses.filter(r => r.method === 'DELETE' && r.status === 204).length, 1);
    record(`PASS: tidak ada JavaScript page error; frontend diuji pada ${base}.`);
    fs.writeFileSync(path.join(__dirname, 'frontend-results.json'), JSON.stringify({
      base, checkedAt: new Date().toISOString(), results, apiResponses, pageErrors,
    }, null, 2));
  } finally {
    await browser.close();
    fs.writeFileSync(path.join(__dirname, 'frontend-uat.txt'), results.join('\n') + '\n');
  }
})().catch(error => { console.error(error); process.exit(1); });
