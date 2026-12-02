const { spawn } = require('node:child_process');
const path = require('node:path');
const { chromium } = require('C:/Users/BiKiMC/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = 'D:/TrashPR';
const env = { ...process.env, PYTHONDONTWRITEBYTECODE: '1', VITE_API_BASE_URL: 'http://127.0.0.1:18033' };
const start = (cmd, args, cwd) => spawn(cmd, args, { cwd, env, windowsHide: true, stdio: 'ignore' });
const backend = start(`${root}/.venv/Scripts/python.exe`, ['-m','uvicorn','app.main:app','--host','127.0.0.1','--port','18033'], `${root}/project1_backend`);
const frontend = start(process.execPath, ['node_modules/vite/bin/vite.js','--host','127.0.0.1','--port','5173','--strictPort'], `${root}/project2_frontend`);
async function ready(url) {
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch(url)).ok) return; } catch {}
    await new Promise(resolve => setTimeout(resolve, 500));
  }
  throw new Error(`Could not start ${url}`);
}
let browser;
(async () => {
  const api = 'http://127.0.0.1:18033';
  await Promise.all([ready(`${api}/health`), ready('http://127.0.0.1:5173')]);
  if (backend.exitCode !== null || frontend.exitCode !== null) throw new Error('A demo port is busy or a server process exited.');
  const spec = await (await fetch(`${api}/openapi.json`)).json();
  const health = await (await fetch(`${api}/health`)).json();
  console.log(JSON.stringify({routes:Object.keys(spec.paths),health}));
  browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const page = await browser.newPage({ viewport: {width: 1260, height: 870}, deviceScaleFactor: 1.5 });
  await page.goto('http://127.0.0.1:5173');
  const responsePromise = page.waitForResponse(r => r.url().includes('/predict?top_k=7'));
  await page.locator('.sample-tile').filter({hasText:'Nhựa'}).click();
  const response = await responsePromise;
  const result = await response.json();
  if (!response.ok() || result.predicted_class !== 'plastic' || result.probabilities.length !== 7) throw new Error(JSON.stringify(result));
  await page.locator('.history-table').waitFor();
  await page.screenshot({ path:path.join(__dirname,'frontend.png'), fullPage:true });
  console.log(JSON.stringify({sample:result.filename,prediction:result.predicted_class,confidence:result.confidence,probabilities:result.probabilities.length}));
  await page.goto(`${api}/docs`);
  await page.locator('.opblock').first().waitFor({timeout:10000});
  await page.locator('.swagger-ui .wrapper').first().waitFor();
  await page.screenshot({ path:path.join(__dirname,'swagger.png') });
})().catch(e => { console.error(e); process.exitCode = 1; }).finally(async () => {
  if (browser) await browser.close();
  backend.kill(); frontend.kill();
});
