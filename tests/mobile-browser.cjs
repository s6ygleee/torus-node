// Run with node tests/mobile-browser.cjs PATH_TO_CHROMIUM after validating public data.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const http = require('node:http');
const os = require('node:os');
const path = require('node:path');
const { spawn } = require('node:child_process');
const { once } = require('node:events');
const { setTimeout: delay } = require('node:timers/promises');

const root = path.resolve(__dirname, '..');
const types = { '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.html': 'text/html', '.svg': 'image/svg+xml', '.png': 'image/png' };

async function run(browser) {
  const profile = await fs.mkdtemp(path.join(os.tmpdir(), 'torus-mobile-'));
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const file = path.resolve(root, '.' + url.pathname.slice('/torus-node'.length));
    if (!url.pathname.startsWith('/torus-node/') || !file.startsWith(root + path.sep)) {
      res.writeHead(404).end(); return;
    }
    try {
      const body = await fs.readFile(file);
      res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' }).end(body);
    } catch { res.writeHead(404).end(); }
  });
  let child, socket, exited;
  try {
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const base = 'http://127.0.0.1:' + server.address().port + '/torus-node/';
    child = spawn(browser, ['--headless', '--disable-gpu', '--no-first-run', '--disable-extensions',
      '--disable-background-networking', '--remote-debugging-port=0', '--user-data-dir=' + profile,
      'about:blank'], { windowsHide: true, stdio: 'ignore' });
    exited = once(child, 'exit');
    let port;
    // Hosted runners can take well over 10 s to start Chromium; allow 45 s.
    for (let n = 0; n < 450 && !port; n++) {
      if (child.exitCode !== null) throw Error('Chromium exited during startup: ' + child.exitCode);
      try { port = (await fs.readFile(path.join(profile, 'DevToolsActivePort'), 'utf8')).split(/\s/)[0]; }
      catch { await delay(100); }
    }
    assert.ok(port, 'Chromium debugging port available');
    const targets = await (await fetch('http://127.0.0.1:' + port + '/json/list')).json();
    socket = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
    await once(socket, 'open');
    let next = 0;
    const pending = new Map();
    socket.addEventListener('message', event => {
      const msg = JSON.parse(event.data);
      pending.get(msg.id)?.(msg);
    });
    async function call(method, params = {}) {
      const id = ++next;
      const response = new Promise((resolve, reject) => {
        const timeout = setTimeout(() => reject(Error(method + ' timed out')), 10000);
        pending.set(id, msg => { clearTimeout(timeout); resolve(msg); });
      });
      socket.send(JSON.stringify({ id, method, params }));
      try {
        const msg = await response;
        if (msg.error) throw Error(msg.error.message);
        return msg.result;
      } finally { pending.delete(id); }
    }
    async function evaluate(expression) {
      const value = await call('Runtime.evaluate', { expression, returnByValue: true });
      if (value.exceptionDetails) throw Error(value.exceptionDetails.text);
      return value.result.value;
    }
    await call('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, mobile: true, deviceScaleFactor: 2 });
    await call('Page.navigate', { url: base + 'challenges.html?project=TN-P002' });
    for (let i = 0; i < 100; i++) {
      if (await evaluate("document.querySelectorAll('[data-catalog=challenges] .catalog-card').length === 1 && !!document.getElementById('TN-C002')")) break;
      await delay(100);
    }
    assert.equal(await evaluate("document.querySelectorAll('[data-catalog=challenges] .catalog-card').length"), 1);
    assert.ok(await evaluate("!!document.querySelector('#TN-C002 a[href*=challenge-participation]')"));
    assert.ok(await evaluate("document.documentElement.scrollWidth <= 390"), 'mobile horizontal overflow');
    assert.ok(await evaluate("document.querySelector('.nav-toggle').click(); document.querySelector('.nav-toggle').getAttribute('aria-expanded') === 'true'"));
    await call('Page.navigate', { url: base + 'lab.html' });
    for (let n = 0; n < 100; n++) {
      if (await evaluate("document.querySelector('#torus-values')?.textContent.includes('R=2.20')")) break;
      await delay(100);
    }
    assert.ok(await evaluate(`(() => {
      const canvas = document.querySelector('#torus-canvas');
      const before = canvas.toDataURL();
      const radius = document.querySelector('#major-radius');
      radius.value = '3.0';
      radius.dispatchEvent(new Event('input', { bubbles: true }));
      return document.querySelector('#torus-values').textContent.includes('R=3.00')
        && before !== canvas.toDataURL();
    })()`), 'radius input updates the canvas and accessible readout');
    assert.ok(await evaluate("document.documentElement.scrollWidth <= 390"), 'lab horizontal overflow');
    await call('Page.navigate', { url: base + 'knowledge.html' });
    for (let n = 0; n < 100; n++) {
      if (await evaluate("!!document.querySelector('input[type=search]')")) break;
      await delay(100);
    }
    const graph = require('../data/public/graph.json');
    assert.deepEqual(await evaluate(`Array.from(document.querySelectorAll('.relation-map li'), row =>
      Array.from(row.querySelectorAll('a'), a => a.hash.slice(1)))`),
      graph.edges.map(edge => [edge.from, edge.to]));
    assert.ok(await evaluate(`(() => {
      const input = document.querySelector('input[type=search]');
      input.value = 'THM-001';
      input.dispatchEvent(new Event('input'));
      if (document.getElementById('AX-001')) return false;
      document.querySelector('.relation-map a[href="#AX-001"]').click();
      return !!document.getElementById('AX-001') && location.hash === '#AX-001';
    })()`), 'map links reveal their record after a search');
    assert.ok(await evaluate("document.documentElement.scrollWidth <= 390"), 'knowledge page overflow');
    console.log('390px Chromium: participation, Lab redraw, knowledge relations and filtered anchors passed.');
  } finally {
    socket?.close();
    if (child && child.exitCode === null) child.kill();
    if (exited) await exited;
    server.closeAllConnections();
    server.close();
    await fs.rm(profile, { recursive: true, force: true, maxRetries: 8, retryDelay: 200 });
  }
}
run(process.argv[2]).catch(error => { console.error(error.message); process.exitCode = 1; });
