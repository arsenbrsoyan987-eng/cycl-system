// Скриншот только видимой области (fixed-элементы, меню).
// Запуск: node tools/shot_viewport.mjs <url> <out.png> [width] [height] [mobile] [js]
const [, , url, out, widthArg, heightArg, mobileArg, evalArg] = process.argv;
const width = Number(widthArg || 390);
const height = Number(heightArg || 780);
const mobile = mobileArg === 'mobile' || mobileArg === '1';
const PORT = 9336;

const { spawn } = await import('node:child_process');
const fs = await import('node:fs/promises');

const chrome = spawn(
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    `--remote-debugging-port=${PORT}`,
    `--window-size=${width},${height}`,
    'about:blank',
  ],
  { stdio: 'ignore', detached: true }
);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getWs() {
  for (let i = 0; i < 80; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${PORT}/json/list`);
      const list = await res.json();
      const page = list.find((t) => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error('CDP не поднялся');
}

const ws = new WebSocket(await getWs());
await new Promise((r) => ws.addEventListener('open', r, { once: true }));

let id = 0;
const pending = new Map();
ws.addEventListener('message', (e) => {
  const msg = JSON.parse(e.data);
  if (msg.id && pending.has(msg.id)) {
    pending.get(msg.id)(msg);
    pending.delete(msg.id);
  }
});

const send = (method, params = {}) =>
  new Promise((resolve) => {
    const mid = ++id;
    pending.set(mid, resolve);
    ws.send(JSON.stringify({ id: mid, method, params }));
  });

await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 2, mobile });
await send('Page.navigate', { url });
await sleep(2200);

if (evalArg) {
  const r = await send('Runtime.evaluate', { expression: evalArg, returnByValue: true });
  if (r.result?.exceptionDetails) {
    console.log('eval error:', r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text);
  }
  await sleep(1200);
}

const shot = await send('Page.captureScreenshot', { format: 'png' });
await fs.writeFile(out, Buffer.from(shot.result.data, 'base64'));
console.log(`saved ${out} (${width}x${height})`);

ws.close();
try { process.kill(-chrome.pid, 'SIGKILL'); } catch {}
process.exit(0);
