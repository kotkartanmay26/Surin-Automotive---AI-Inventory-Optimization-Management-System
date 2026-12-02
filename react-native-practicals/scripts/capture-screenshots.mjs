import { spawn } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

const appRoot = resolve(import.meta.dirname, '..');
const outputDir = resolve(appRoot, '..', 'Practical_Outputs');
const edge = process.env.EDGE_PATH || 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const devtoolsPort = 9222;
const profileDir = resolve(appRoot, '..', 'tmp', 'edge-practical-profile');
const appUrl = process.env.PRACTICALS_URL || 'http://127.0.0.1:8081';

await mkdir(outputDir, { recursive: true });
await mkdir(profileDir, { recursive: true });
const browser = spawn(edge, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-address=127.0.0.1', `--remote-debugging-port=${devtoolsPort}`,
  `--user-data-dir=${profileDir}`, 'about:blank',
], { windowsHide: true, stdio: 'ignore' });

async function waitForDevTools() {
  const url = `http://127.0.0.1:${devtoolsPort}/json/version`;
  for (let i = 0; i < 90; i++) {
    try { const response = await fetch(url); if (response.ok) return response.json(); } catch {}
    await delay(500);
  }
  throw new Error('Edge DevTools did not start.');
}

class CDP {
  constructor(url) { this.url = url; this.nextId = 1; this.pending = new Map(); }
  async connect() {
    this.socket = new WebSocket(this.url);
    await new Promise((resolveOpen, reject) => {
      this.socket.addEventListener('open', resolveOpen, { once: true });
      this.socket.addEventListener('error', reject, { once: true });
    });
    this.socket.addEventListener('message', event => {
      const message = JSON.parse(event.data);
      if (!message.id) return;
      const pending = this.pending.get(message.id);
      if (!pending) return;
      this.pending.delete(message.id);
      if (message.error) pending.reject(new Error(message.error.message));
      else pending.resolve(message.result);
    });
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolveCommand, rejectCommand) => {
      this.pending.set(id, { resolve: resolveCommand, reject: rejectCommand });
      this.socket.send(JSON.stringify({ id, method, params }));
      setTimeout(() => { if (this.pending.has(id)) { this.pending.delete(id); rejectCommand(new Error(`Timed out: ${method}`)); } }, 30000).unref?.();
    });
  }
  async evaluate(expression) {
    const result = await this.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true, userGesture: true });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text || 'Browser script failed.');
    return result.result?.value;
  }
  async waitFor(expression, timeout = 20000) {
    const until = Date.now() + timeout;
    while (Date.now() < until) {
      try { const value = await this.evaluate(expression); if (value) return value; } catch {}
      await delay(250);
    }
    return false;
  }
  async clickLabel(part) {
    const expression = `(() => { const nodes=[...document.querySelectorAll('[role=button],button')]; const node=nodes.find(n=>(n.innerText||n.textContent||'').includes(${JSON.stringify(part)})); if(!node) return false; node.click(); return true; })()`;
    return this.evaluate(expression);
  }
  async capture(path) {
    const result = await this.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false, fromSurface: true });
    await writeFile(path, Buffer.from(result.data, 'base64'));
  }
}

const version = await waitForDevTools();
const targetResponse = await fetch(`http://127.0.0.1:${devtoolsPort}/json/new?about:blank`, { method: 'PUT' });
if (!targetResponse.ok) throw new Error(`Could not create Edge tab: HTTP ${targetResponse.status}`);
const target = await targetResponse.json();
const page = new CDP(target.webSocketDebuggerUrl);
await page.connect();
await page.send('Page.enable');
await page.send('Runtime.enable');
await page.send('Emulation.setDeviceMetricsOverride', { width: 430, height: 932, deviceScaleFactor: 1, mobile: true });

const titles = [
  'Student Profile', 'Reusable Component with Props', 'Attendance Counter with useState',
  'TextInput, Button and State', 'Dynamic Course List', 'Course Attendance Counter',
  'Bottom Tab Navigation', 'Two-Screen Navigation', 'Fetch Data with fetch()',
  'JSON Records with FlatList', 'Fade-in Animation', 'Replayable Button Animation',
  'Posts with FlatList', 'API Loading and Error Handling', 'Save Preferences with AsyncStorage',
  'Retrieve Stored User Data', 'Expo Camera Permission', 'Capture and Display Photo',
];

for (let number = 1; number <= 18; number++) {
  const url = `${appUrl}/?p=${number}`;
  await page.send('Page.navigate', { url });
  const titleVisible = await page.waitFor(`document.body.innerText.includes('PRACTICAL ${String(number).padStart(2,'0')}')`);
  if (!titleVisible) throw new Error(`Practical ${number} did not render at ${url}`);

  if (number === 3) { await page.clickLabel('Mark one present'); await delay(250); }
  if (number === 4) {
    await page.evaluate(`(() => { const input=document.querySelector('input[placeholder="Your name"]'); if(!input) return false; const set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set; set.call(input,'Aarav'); input.dispatchEvent(new Event('input',{bubbles:true})); input.dispatchEvent(new Event('change',{bubbles:true})); return true; })()`);
    await delay(250); await page.clickLabel('Show greeting'); await delay(250);
  }
  if (number === 6) { await page.clickLabel('Add attendance'); await delay(250); }
  if (number === 7) { await page.clickLabel('Courses'); await delay(500); }
  if (number === 8) { await page.clickLabel('Open course details'); await page.waitFor(`document.body.innerText.includes('SCREEN TWO')`); }
  if (number === 9) await page.waitFor(`document.body.innerText.includes('Leanne Graham') || document.body.innerText.includes('Request failed')`, 25000);
  if (number === 10) await page.waitFor(`document.body.innerText.includes('Leanne Graham') || document.body.innerText.includes('Could not load records')`, 25000);
  if (number === 11) await delay(1200);
  if (number === 12) { await page.clickLabel('Replay animation'); await delay(450); }
  if (number === 13) await page.waitFor(`document.body.innerText.includes('sunt aut facere') || document.body.innerText.includes('Post request failed')`, 25000);
  if (number === 14) await page.waitFor(`document.body.innerText.includes('Post loaded successfully') || document.body.innerText.includes('Request error')`, 25000);
  if (number === 15) { await page.clickLabel('Save preferences'); await page.waitFor(`document.body.innerText.includes('Saved on this device')`); }
  if (number === 16) await page.waitFor(`document.body.innerText.includes('Aarav Sharma') || document.body.innerText.includes('No profile is saved yet')`);
  await delay(350);
  await page.capture(resolve(outputDir, `Practical_${String(number).padStart(2, '0')}.png`));
  console.log(`Captured Practical ${String(number).padStart(2, '0')}: ${titles[number - 1]}`);
}

page.socket.close();
browser.kill();

