// HTML -> PDF Chromiummal. Hasznalat: node 09_pdf.mjs <mappa> hu en fr
import { createRequire } from 'node:module';
import process from 'node:process';

const base = process.env.PLAYWRIGHT_DIR ?? process.cwd() + '/';
const { chromium } = createRequire(base)('playwright');
const [dir, ...langs] = process.argv.slice(2);
const browser = await chromium.launch({ executablePath: '/Applications/Chromium.app/Contents/MacOS/Chromium' });
for (const lang of langs) {
  const page = await browser.newPage();
  await page.goto(`file://${dir}/${lang}.html`);
  await page.pdf({ path: `${dir}/${lang}.pdf`, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
  await page.close();
}
await browser.close();
