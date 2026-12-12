const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { test } = require('node:test');

test('every challenge renders distinct participation and evidence links', async () => {
  const catalog = require('../data/public/challenges.json');
  const node = () => ({
    children: [],
    append(...items) { this.children.push(...items); },
    replaceChildren(...items) { this.children = items; }
  });
  const root = node();
  root.dataset = { catalog: 'challenges', source: 'data/public/challenges.json' };
  const status = node();
  const document = {
    URL: 'https://example.test/torus-node/challenges.html',
    createElement: node,
    querySelector: selector => selector === '[data-catalog]' ? root : status,
    querySelectorAll: selector => selector === '[data-catalog]' ? [root] : []
  };
  vm.runInNewContext(fs.readFileSync('assets/js/portal.js', 'utf8'), {
    document, URL, fetch: async () => ({ ok: true, json: async () => catalog })
  });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(root.children.length, catalog.items.length);
  for (const [index, item] of catalog.items.entries()) {
    const card = root.children[index];
    assert.equal(card.id, item.id);
    const materials = card.children.find(child => child.className === 'challenge-resources');
    assert.deepEqual(materials.children.map(row => row.children[0].href), item.resources);
    assert.ok(card.children.some(child => child.textContent === item.failure_record));
    assert.ok(card.children.some(child =>
      child.textContent === 'Verification status: ' + item.verification_status.replaceAll('_', ' ')));

    const actions = card.children.find(child => child.className === 'actions');
    const all = actions.children.map(link => new URL(link.href));
    const tracking = all.filter(url => /\/issues\/[0-9]+$/.test(url.pathname));
    assert.deepEqual(tracking.map(url => url.href), item.tracking_issue ? [item.tracking_issue] : []);
    const urls = all.filter(url => !tracking.includes(url));
    assert.equal(urls.length, 2);
    assert.equal(urls[0].searchParams.get('challenge'), item.id);
    const templates = urls.map(url => url.searchParams.get('template'));
    assert.equal(templates[0], 'challenge-participation.yml');
    assert.equal(templates[1], new URL(item.submission).searchParams.get('template'));
    for (const url of urls) {
      assert.equal(url.origin + url.pathname, 'https://github.com/s6ygleee/torus-node/issues/new');
      assert.ok(url.searchParams.get('title').includes(item.id));
      assert.ok(fs.existsSync('.github/ISSUE_TEMPLATE/' + url.searchParams.get('template')));
    }
  }
  for (const project of [...new Set(catalog.items.map(item => item.project_id)), 'unknown']) {
    document.URL = 'https://example.test/torus-node/challenges.html?project=' + project;
    vm.runInNewContext(fs.readFileSync('assets/js/portal.js', 'utf8'), {
      document, URL, fetch: async () => ({ ok: true, json: async () => catalog })
    });
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(root.children[0].children[0].href, 'challenges.html');
    assert.deepEqual(root.children.filter(card => card.id).map(card => card.id),
      catalog.items.filter(item => item.project_id === project).map(item => item.id));
  }
});
