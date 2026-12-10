// Скриншоты страницы через Chrome DevTools Protocol.
// Запуск: node tools/shoot.mjs <url> <prefix> [width] [mobile] [js]
// Сохраняет: <prefix>.png (вся страница) и <prefix>-0..N.png (нарезка по 1600px).
// Пятый аргумент — JS-выражение, выполняемое перед съёмкой (например, открыть меню).
const [, , url, prefix, widthArg, mobileArg, evalArg] = process.argv;
const width = Number(widthArg || 1440);
const mobile = mobileArg === 'mobile' || mobileArg === '1';
const PORT = 9333;
const SLICE = 1600;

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
await send('Emulation.setDeviceMetricsOverride', {
  width,
  height: 1200,
  deviceScaleFactor: 1,
  mobile,
});

await send('Page.navigate', { url });
await sleep(2800);

// раскрыть reveal-блоки и подгрузить картинки
await send('Runtime.evaluate', {
  expression: `(async () => {
    document.querySelectorAll('.reveal').forEach(el => {
      el.style.transition = 'none';
      el.classList.add('is-in');
    });
    document.querySelectorAll('img[loading="lazy"]').forEach(img => { img.loading = 'eager'; });
    await Promise.all([...document.images].map(img => img.decode().catch(() => {})));
    await new Promise(r => setTimeout(r, 700));
  })()`,
  awaitPromise: true,
});

// диагностика картинок: какие не загрузились
const imgReport = await send('Runtime.evaluate', {
  expression: `JSON.stringify([...document.images].map(i => ({
    src: i.currentSrc.split('/').pop(),
    ok: i.complete && i.naturalWidth > 0,
    w: i.naturalWidth,
    h: i.naturalHeight,
  })))`,
  returnByValue: true,
});
try {
  const list = JSON.parse(imgReport.result.result.value);
  const broken = list.filter((i) => !i.ok);
  console.log(`images: ${list.length - broken.length}/${list.length} ok`);
  broken.forEach((i) => console.log(`  BROKEN ${i.src}`));
} catch {}

const metrics = await send('Page.getLayoutMetrics');
const total = Math.ceil(metrics.result.cssContentSize.height);

// произвольный JS перед съёмкой (например, открыть мобильное меню)
if (evalArg) {
  await send('Runtime.evaluate', { expression: evalArg, awaitPromise: true });
  await sleep(900);
}

let y = 0;
let idx = 0;
while (y < total) {
  const height = Math.min(SLICE, total - y);
  const shot = await send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: true,
    clip: { x: 0, y, width, height, scale: 1 },
  });
  await fs.writeFile(`${prefix}-${idx}.png`, Buffer.from(shot.result.data, 'base64'));
  y += SLICE;
  idx += 1;
}

console.log(`saved ${prefix}-0..${idx - 1}.png  (${width}x${total})`);

ws.close();
try { process.kill(-chrome.pid, 'SIGKILL'); } catch {}
process.exit(0);