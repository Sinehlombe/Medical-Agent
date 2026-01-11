import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';

// Use the repository root based on current working directory (script is run from repo root)
const ROOT = path.resolve(process.cwd());
const OUT = path.join(ROOT, 'docs', 'screenshots');
if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });
const URL = process.env.MD_FRONTEND || 'http://localhost:5173';

async function save(page, name) {
  const p = path.join(OUT, name);
  await page.screenshot({ path: p, fullPage: true });
  console.log('Saved', p);
}

async function run() {
  console.log('Launching chromium (headless)');
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1200, height: 900 } });
  const page = await context.newPage();
  console.log('Opening', URL);
  await page.goto(URL, { waitUntil: 'networkidle' });
  console.log('Page loaded, waiting for MediAssist selector');
  await page.waitForSelector('text=MediAssist', { timeout: 15000 });
  await page.waitForTimeout(600);
  await save(page, '1-home.png');

  // Add a symptom
  try {
    console.log('Clicking first symptom button');
    await page.click('.button-grid button');
    await page.waitForTimeout(200);
    console.log('Clicking Add Symptom');
    await page.click('text=Add Symptom');
    console.log('Waiting for response text');
    await page.waitForSelector('.response-text', { timeout: 5000 });
    await page.waitForTimeout(500);
    await save(page, '2-after-add-symptom.png');
  } catch (e) {
    console.warn('Add symptom interaction failed:', e.message || e);
  }

  // Correct last
  try {
    console.log('Clicking Correct Last');
    await page.click('text=↶ Correct Last');
    await page.waitForTimeout(400);
    await save(page, '3-correct-last.png');
  } catch (e) {
    console.warn('Correct Last interaction failed:', e.message || e);
  }

  // Reset All and accept confirm
  try {
    page.on('dialog', async dialog => { console.log('Dialog:', dialog.message()); await dialog.accept(); });
    console.log('Clicking Reset All');
    await page.click('text=Reset All');
    await page.waitForTimeout(900);
    await save(page, '4-reset-confirm.png');
  } catch (e) {
    console.warn('Reset All interaction failed:', e.message || e);
  }

  await browser.close();
}

run().catch(err => { console.error(err); process.exit(1); });
