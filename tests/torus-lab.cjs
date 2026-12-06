const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const { test } = require('node:test');

test('outer equator projection and redraw at a quarter-turn', () => {
  const starts = [];
  const handlers = {};
  const noop = () => {};
  const context = {
    beginPath: noop, lineTo: noop, stroke: noop, setTransform: noop,
    clearRect: noop, fillRect: noop, arc: noop, fill: noop,
    moveTo(x, y) { starts.push([x, y]); }
  };
  const nodes = {
    '#torus-canvas': { getContext: () => context, getBoundingClientRect: () => ({ width: 400 }) },
    '#torus-values': {}
  };
  for (const [id, value] of Object.entries({
    '#major-radius': 2, '#minor-radius': 1, '#view-alpha': 0, '#view-beta': 0
  })) {
    nodes[id] = { value, addEventListener(event, callback) { handlers[id] = callback; } };
  }
  vm.runInNewContext(fs.readFileSync('assets/js/torus-lab.js', 'utf8'), {
    document: { querySelector: id => nodes[id] },
    window: { devicePixelRatio: 1, addEventListener: noop }
  });
  assert.equal(starts.length, 28);
  assert.deepEqual(starts[0], [352, 215]);
  starts.length = 0;
  nodes['#view-alpha'].value = 90;
  nodes['#view-beta'].value = 90;
  handlers['#view-beta']();
  assert.equal(starts.length, 28);
  assert.ok(Math.abs(starts[0][0] - 200) < 1e-9);
  assert.ok(Math.abs(starts[0][1] - 63) < 1e-9);
  assert.match(nodes['#torus-values'].textContent, /R=2\.00, r=1\.00/);
});
