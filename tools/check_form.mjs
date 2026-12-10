// Проверка консоли и работы формы.
// Запуск: node tools/check_form.mjs <url>
const [, , url] = process.argv;
const PORT = 9335;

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
    '--window-size=1440,1000',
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
const logs = [];

ws.addEventListener('message', (e) => {
  const msg = JSON.parse(e.data);
  if (msg.id && pending.has(msg.id)) {
    pending.get(msg.id)(msg);
    pending.delete(msg.id);
    return;
  }
  if (msg.method === 'Runtime.consoleAPICalled') {
    logs.push(`console.${msg.params.type}: ` + msg.params.args.map((a) => a.value ?? a.description).join(' '));
  }
  if (msg.method === 'Runtime.exceptionThrown') {
    logs.push('EXCEPTION: ' + (msg.params.exceptionDetails.exception?.description || msg.params.exceptionDetails.text));
  }
  if (msg.method === 'Log.entryAdded') {
    logs.push(`log.${msg.params.entry.level}: ${msg.params.entry.text}`);
  }
});

const send = (method, params = {}) =>
  new Promise((resolve) => {
    const mid = ++id;
    pending.set(mid, resolve);
    ws.send(JSON.stringify({ id: mid, method, params }));
  });

await send('Runtime.enable');
await send('Log.enable');
await send('Page.enable');
await send('Page.navigate', { url });
await sleep(2500);

const script = `(async () => {
  const form = document.getElementById('leadForm');
  const ok = document.getElementById('formOk');
  const out = {};

  // 1) пустая отправка — должна подсветить оба поля и не показать успех
  form.querySelector('button[type="submit"]').click();
  out.emptyHasError = form.elements.name.classList.contains('is-error')
    && form.elements.phone.classList.contains('is-error');
  out.emptyNoSuccess = ok.hidden;

  // 2) маска телефона
  const phone = form.elements.phone;
  phone.value = '89161234567';
  phone.dispatchEvent(new Event('input', { bubbles: true }));
  out.masked = phone.value;

  // 3) корректная отправка
  form.elements.name.value = 'Тест';
  form.elements.name.dispatchEvent(new Event('input', { bubbles: true }));
  form.querySelector('button[type="submit"]').click();
  out.successShown = !ok.hidden;
  out.buttonText = form.querySelector('button[type="submit"]').textContent.trim();
  out.formCleared = form.elements.name.value === '' && form.elements.phone.value === '';
  return JSON.stringify(out);
})()`;

const res = await send('Runtime.evaluate', { expression: script, awaitPromise: true, returnByValue: true });
console.log('form:', res.result?.result?.value ?? JSON.stringify(res.result));
console.log('logs:', logs.length ? '\n  ' + logs.join('\n  ') : 'нет ошибок');

ws.close();
try { process.kill(-chrome.pid, 'SIGKILL'); } catch {}
process.exit(0);
