(() => {
  const TAU = Math.PI * 2;
  const mulberry32 = seed => () => {
    let value = seed += 0x6D2B79F5;
    value = Math.imul(value ^ value >>> 15, value | 1);
    value ^= value + Math.imul(value ^ value >>> 7, value | 61);
    return ((value ^ value >>> 14) >>> 0) / 4294967296;
  };
  const torusDistance = (a, b) => {
    const du = Math.min(Math.abs(a.u - b.u), TAU - Math.abs(a.u - b.u));
    const dv = Math.min(Math.abs(a.v - b.v), TAU - Math.abs(a.v - b.v));
    return Math.hypot(du, dv);
  };
  const buildNetwork = (count, neighbors, seed) => {
    const random = mulberry32(seed);
    const nodes = Array.from({ length: count }, (_, id) => ({
      id, u: random() * TAU, v: random() * TAU
    }));
    const keys = new Set();
    nodes.forEach(node => {
      nodes.filter(other => other.id !== node.id)
        .map(other => [torusDistance(node, other), other.id])
        .sort((a, b) => a[0] - b[0])
        .slice(0, neighbors)
        .forEach(([, target]) => {
          const a = Math.min(node.id, target);
          const b = Math.max(node.id, target);
          keys.add(a + ':' + b);
        });
    });
    const edges = [...keys].map(key => key.split(':').map(Number));
    return { nodes, edges };
  };
  const d4Roots = () => {
    const roots = [];
    for (let i = 0; i < 4; i += 1) for (let j = i + 1; j < 4; j += 1) {
      for (const a of [-1, 1]) for (const b of [-1, 1]) {
        const root = [0, 0, 0, 0];
        root[i] = a; root[j] = b; roots.push(root);
      }
    }
    return roots;
  };
  const d4Edges = roots => {
    const edges = [];
    for (let i = 0; i < roots.length; i += 1) for (let j = i + 1; j < roots.length; j += 1) {
      const dot = roots[i].reduce((sum, value, k) => sum + value * roots[j][k], 0);
      if (dot === 1) edges.push([i, j]);
    }
    return edges;
  };
  const adjacency = (count, edges) => {
    const rows = Array.from({ length: count }, () => []);
    edges.forEach(([a, b]) => { rows[a].push(b); rows[b].push(a); });
    return rows;
  };
  const components = (count, edges) => {
    const rows = adjacency(count, edges);
    const seen = new Set();
    let total = 0;
    for (let start = 0; start < count; start += 1) if (!seen.has(start)) {
      total += 1; const stack = [start]; seen.add(start);
      while (stack.length) rows[stack.pop()].forEach(next => {
        if (!seen.has(next)) { seen.add(next); stack.push(next); }
      });
    }
    return total;
  };
  const solvePotential = (count, edges, iterations = 180) => {
    const rows = adjacency(count, edges);
    const rho = Array(count).fill(count > 1 ? -1 / (count - 1) : 0);
    if (count) rho[0] = 1;
    let phi = Array(count).fill(0);
    for (let step = 0; step < iterations; step += 1) {
      const next = phi.map((_, i) => rows[i].length
        ? (rho[i] + rows[i].reduce((sum, j) => sum + phi[j], 0)) / rows[i].length
        : 0);
      const mean = next.reduce((a, b) => a + b, 0) / Math.max(1, count);
      phi = next.map(value => value - mean);
    }
    return phi;
  };
  const api = { mulberry32, torusDistance, buildNetwork, d4Roots, d4Edges, components, solvePotential };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;

  const canvas = document.querySelector('#emergence-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const controls = {
    stage: document.querySelector('#emergence-stage'),
    count: document.querySelector('#emergence-count'),
    neighbors: document.querySelector('#emergence-neighbors'),
    seed: document.querySelector('#emergence-seed'),
    coarse: document.querySelector('#emergence-coarse'),
    field: document.querySelector('#emergence-field')
  };
  const summary = document.querySelector('#emergence-summary');
  const metrics = document.querySelector('#emergence-metrics');
  const assumptions = document.querySelector('#emergence-assumptions');

  const resize = () => {
    const ratio = window.devicePixelRatio || 1;
    const box = canvas.getBoundingClientRect();
    canvas.width = Math.max(320, Math.round(box.width * ratio));
    canvas.height = Math.round(520 * ratio);
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    return [canvas.width / ratio, canvas.height / ratio];
  };
  const torusProject = (node, width, height) => {
    const R = Math.min(width, height) * 0.29;
    const r = R * 0.42;
    const x3 = (R + r * Math.cos(node.v)) * Math.cos(node.u);
    const y3 = (R + r * Math.cos(node.v)) * Math.sin(node.u);
    const z3 = r * Math.sin(node.v);
    return [width / 2 + x3 * .8, height / 2 + y3 * .28 - z3 * .72];
  };
  const rootProject = (root, width, height) => {
    const x = root[0] + .42 * root[2] - .25 * root[3];
    const y = root[1] - .3 * root[2] + .48 * root[3];
    return [width / 2 + x * width * .15, height / 2 - y * height * .18];
  };
  const colorPotential = (value, max) => {
    const t = max ? Math.max(-1, Math.min(1, value / max)) : 0;
    return t >= 0 ? `rgba(223,159,159,${.45 + .5 * t})` : `rgba(105,212,208,${.45 - .5 * t})`;
  };
  const drawGraph = (points, edges, colors) => {
    ctx.strokeStyle = 'rgba(169,183,201,.22)'; ctx.lineWidth = 1;
    edges.forEach(([a, b]) => {
      ctx.beginPath(); ctx.moveTo(...points[a]); ctx.lineTo(...points[b]); ctx.stroke();
    });
    points.forEach((point, index) => {
      ctx.beginPath(); ctx.arc(point[0], point[1], index === 0 ? 6 : 4, 0, TAU);
      ctx.fillStyle = colors ? colors[index] : index === 0 ? '#eef5ff' : '#69d4d0';
      ctx.fill();
    });
  };
  const draw = () => {
    const [width, height] = resize();
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = '#07111f'; ctx.fillRect(0, 0, width, height);
    const stage = controls.stage.value;
    const count = Number(controls.count.value);
    const neighbors = Number(controls.neighbors.value);
    const seed = Number(controls.seed.value);
    const network = buildNetwork(count, neighbors, seed);
    let metricText = '';
    if (stage === 'd4') {
      const roots = d4Roots();
      const edges = d4Edges(roots);
      drawGraph(roots.map(root => rootProject(root, width, height)), edges);
      summary.textContent = 'A two-dimensional projection of all 24 roots of D4. Lines join roots with inner product 1. Projection overlap is visual only.';
      assumptions.textContent = 'D4 is a rank-four root system. This diagram does not identify rank with four-dimensional spacetime and does not derive D4 from a Poisson count.';
      metricText = `24 roots / ${edges.length} inner-product edges / rank 4`;
    } else {
      let points = network.nodes.map(node => torusProject(node, width, height));
      let edges = network.edges;
      let colors = null;
      if (stage === 'micro') {
        edges = [];
        summary.textContent = 'Sampled torus nodes carry two angular coordinates. No adjacency has been inferred yet.';
        assumptions.textContent = 'A point set or Poisson count does not determine which nodes interact. The next stage adds an explicit k-nearest rule.';
      } else if (stage === 'network') {
        summary.textContent = 'The same nodes are connected by an explicit nearest-neighbor rule in angular torus distance.';
        assumptions.textContent = 'This connection rule is an input to the toy model, not a theorem derived from Poisson statistics or the Torus-Node paper.';
      } else {
        const level = Number(controls.coarse.value);
        if (level > 1) {
          const scale = 1 / level;
          points = points.map(([x, y]) => [
            width / 2 + (x - width / 2) * (1 - .08 * level),
            height / 2 + (y - height / 2) * (1 - .08 * level)
          ]);
          ctx.strokeStyle = 'rgba(217,187,115,.25)';
          for (let i = 1; i < level; i += 1) {
            ctx.beginPath(); ctx.arc(width / 2, height / 2, Math.min(width, height) * scale * i * .2, 0, TAU); ctx.stroke();
          }
        }
        if (controls.field.value === 'potential') {
          const phi = solvePotential(count, edges);
          const max = Math.max(...phi.map(Math.abs), 1e-9);
          colors = phi.map(value => colorPotential(value, max));
        } else if (controls.field.value === 'phase') {
          colors = network.nodes.map(node => `hsl(${node.u / TAU * 360} 62% 64%)`);
        }
        summary.textContent = 'A coarse visual scale is applied to the graph. Node color shows either a discrete graph-Poisson potential or an angular phase field.';
        assumptions.textContent = 'This is an educational graph field. Deriving a continuum metric, Lorentzian spacetime, Einstein-Hilbert dynamics, gauge fields, or measured particles requires the open P0/P1 bridges shown in the Research Map.';
      }
      drawGraph(points, edges, colors);
      const comps = components(count, network.edges);
      metricText = `${count} nodes / ${network.edges.length} edges / average degree ${(2 * network.edges.length / count).toFixed(2)} / ${comps} component${comps === 1 ? '' : 's'}`;
    }
    metrics.textContent = metricText + ` / seed ${seed}`;
  };
  Object.values(controls).forEach(control => control.addEventListener('input', draw));
  window.addEventListener('resize', draw);
  draw();
})();
