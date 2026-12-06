const assert = require('node:assert/strict');
const { test } = require('node:test');
const lab = require('../assets/js/emergence-lab.js');

test('D4 contains 24 roots and 96 inner-product-one edges', () => {
  const roots = lab.d4Roots();
  assert.equal(roots.length, 24);
  assert.equal(new Set(roots.map(root => root.join(','))).size, 24);
  assert.equal(lab.d4Edges(roots).length, 96);
  roots.forEach(root => assert.equal(root.reduce((sum, x) => sum + x * x, 0), 2));
});

test('network generation is deterministic and has no loops', () => {
  const a = lab.buildNetwork(32, 3, 1206);
  const b = lab.buildNetwork(32, 3, 1206);
  assert.deepEqual(a, b);
  assert.ok(a.edges.length >= 32);
  a.edges.forEach(([left, right]) => assert.ok(left < right));
});

test('discrete potential is finite and gauge-fixed to mean zero', () => {
  const graph = lab.buildNetwork(36, 4, 1206);
  const phi = lab.solvePotential(graph.nodes.length, graph.edges);
  assert.equal(phi.length, 36);
  assert.ok(phi.every(Number.isFinite));
  assert.ok(Math.abs(phi.reduce((a, b) => a + b, 0)) < 1e-9);
});
