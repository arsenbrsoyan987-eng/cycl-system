// Быстрая проверка страницы в headless Chrome: печатает результат JS-выражения.
// Запуск: node tools/probe.mjs <url> "<выражение>" [width] [mobile]
const [, , url, expr, widthArg, mobileArg] = process.argv;
const width = Number(widthArg || 1440);
const mobile = mobileArg === 'mobile' || mobileArg === '1';
const PORT = 9334;

const { spawn } = await import('node:child_process');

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
    `--window-size=${width},1000`,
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
await send('Emulation.setDeviceMetricsOverride', { width, height: 1200, deviceScaleFactor: 1, mobile });
await send('Page.navigate', { url });
await sleep(2500);

const res = await send('Runtime.evaluate', {
  expression: `(async () => { ${expr} })()`,
  awaitPromise: true,
  returnByValue: true,
});

if (res.result?.exceptionDetails) {
  console.log('ERROR:', res.result.exceptionDetails.text);
  console.log(res.result.exceptionDetails.exception?.description || '');
} else {
  const v = res.result?.result?.value;
  console.log(typeof v === 'string' ? v : JSON.stringify(v, null, 2));
}

ws.close();
try { process.kill(-chrome.pid, 'SIGKILL'); } catch {}
process.exit(0);
