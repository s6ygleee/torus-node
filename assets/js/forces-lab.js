(() => {
  const root = document.querySelector('[data-forces-lab]');
  if (!root) return;
  const $ = s => root.querySelector(s);
  const NS = 'http://www.w3.org/2000/svg';
  const sv = (tag, a, t) => { const n = document.createElementNS(NS, tag); for (const k in a) n.setAttribute(k, String(a[k])); if (t !== undefined) n.textContent = t; return n; };

  /* ---------- Part 1: ordered histories and gauge blocks (exact S4 algebra) ---------- */
  const DIRS = ['x', 'y', 'z', 't'];
  const COL = ['#69d4d0', '#d9bb73', '#df9f9f', '#b9afe7'];
  const perms = [];
  (function gen(a, k) { if (k === 4) { perms.push(a.slice()); return; } for (let i = k; i < 4; i++) { [a[k], a[i]] = [a[i], a[k]]; gen(a, k + 1); [a[k], a[i]] = [a[i], a[k]]; } })([0, 1, 2, 3], 0);
  perms.sort((p, q) => p.join('').localeCompare(q.join('')));
  const compose = (p, q) => q.map(i => p[i]); // first p, then q
  const key = p => p.join('');
  let A = perms[1], B = perms.find(q => compose(perms[1], q).join('') !== compose(q, perms[1]).join(''));

  const drawHist = (svg, p, label) => {
    svg.replaceChildren(sv('text', { x: 4, y: 14, class: 'fl-t' }, label));
    p.forEach((d, i) => {
      const x = 14 + i * 46;
      svg.append(sv('rect', { x, y: 22, width: 38, height: 26, rx: 5, fill: COL[d] }), sv('text', { x: x + 19, y: 40, 'text-anchor': 'middle', class: 'fl-d' }, DIRS[d]));
      if (i < 3) svg.append(sv('path', { d: `M${x + 39},35 l6,0`, stroke: 'currentColor' }));
    });
  };
  const pickers = () => {
    for (const [sel, which] of [['#fl-a', 'A'], ['#fl-b', 'B']]) {
      const el = $(sel);
      el.replaceChildren(...perms.map((p, i) => { const o = document.createElement('option'); o.value = i; o.textContent = p.map(d => DIRS[d]).join(' → '); return o; }));
      el.value = perms.indexOf(which === 'A' ? A : B);
      el.addEventListener('change', () => { if (which === 'A') A = perms[+el.value]; else B = perms[+el.value]; histories(); });
    }
  };
  const histories = () => {
    const ab = compose(A, B), ba = compose(B, A);
    drawHist($('#fl-ab'), ab, 'A then B');
    drawHist($('#fl-ba'), ba, 'B then A');
    const same = key(ab) === key(ba);
    $('#fl-order').textContent = same
      ? 'Same result: these two histories commute. Try another pair.'
      : 'Different results: the order of moves matters. Order-dependent (non-commuting) symmetry is exactly what a non-abelian gauge group needs.';
    $('#fl-order').className = 'fl-verdict ' + (same ? 'same' : 'diff');
  };

  // Wedderburn decomposition of the 24 histories: C[S4] = M1 + M1 + M2 + M3 + M3 (1 + 1 + 4 + 9 + 9 = 24).
  const BLOCKS = [
    { d: 1, name: 'trivial', u: 'U(1)', sel: true },
    { d: 1, name: 'sign', u: 'U(1)', sel: false },
    { d: 2, name: 'two-dimensional', u: 'U(2)', sel: true },
    { d: 3, name: 'standard', u: 'U(3)', sel: true },
    { d: 3, name: 'standard x sign', u: 'U(3)', sel: false },
  ];
  const DECLARED = [true, false, true, true, false];
  const blocks = () => {
    const svg = $('#fl-blocks');
    const cell = 12, off = 6;
    svg.replaceChildren(sv('rect', { x: off, y: off, width: 24 * cell, height: 24 * cell, fill: 'none', stroke: 'var(--line-strong)' }));
    let pos = 0;
    BLOCKS.forEach((b, bi) => {
      for (let m = 0; m < b.d; m++) { // each d-dimensional block appears d times
        const x = off + pos * cell, w = b.d * cell;
        const r = sv('rect', { x, y: x, width: w, height: w, fill: b.sel ? COL[bi % 4] : 'rgba(159,195,222,.18)', stroke: 'var(--ink)', 'stroke-width': .6, class: 'fl-block' });
        r.addEventListener('click', () => { b.sel = !b.sel; blocks(); });
        r.append(sv('title', {}, `${b.name} block, ${b.d}x${b.d} matrices -> ${b.u}. Click to select.`));
        svg.append(r);
        pos += b.d;
      }
    });
    const chosen = BLOCKS.filter(b => b.sel);
    const group = chosen.map(b => b.u).sort((p, q) => q.localeCompare(p)).join(' x ') || 'nothing selected';
    const gens = chosen.reduce((s, b) => s + b.d * b.d, 0);
    const isPaper = BLOCKS.every((b, i) => b.sel === DECLARED[i]);
    $('#fl-group').textContent = group;
    $('#fl-gens').textContent = `${gens} generators before the central quotient`;
    $('#fl-paper').textContent = isPaper
      ? 'This is the manuscript\'s declared selection: U(3) x U(2) x U(1). With the central quotient it reduces to (SU(3) x SU(2) x U(1))/Z6, the Standard Model group (8 + 3 + 1 = 12 force carriers).'
      : 'A different selection gives a different gauge group. The block choice is a declared input of the model, not derived: that is weak point LC-04 / P0-03.';
    $('#fl-paper').className = 'fl-verdict ' + (isPaper ? 'diff' : 'same');
  };
  $('#fl-reset').addEventListener('click', () => { BLOCKS.forEach((b, i) => { b.sel = DECLARED[i]; }); blocks(); });

  /* ---------- Part 2: nodes coupled to neighbours -> potential of a point mass ---------- */
  const solve = (dim) => {
    const N = dim === 2 ? 121 : dim === 3 ? 49 : 25;
    const size = N ** dim, c = (N - 1) / 2;
    const idx = co => co.reduce((s, v, i) => s + v * N ** i, 0);
    const phi = new Float64Array(size);
    const src = idx(Array(dim).fill(c));
    // Successive over-relaxation: converges in O(N) sweeps instead of O(N^2) for plain Jacobi.
    const omega = 2 / (1 + Math.sin(Math.PI / N));
    const steps = dim === 2 ? 600 : dim === 3 ? 260 : 150;
    const strides = Array.from({ length: dim }, (_, i) => N ** i);
    const coord = new Int16Array(size * dim);
    for (let k = 0; k < size; k++) { let r = k; for (let i = 0; i < dim; i++) { coord[k * dim + i] = r % N; r = Math.floor(r / N); } }
    for (let it = 0; it < steps; it++) {
      for (let k = 0; k < size; k++) {
        let boundary = false, sum = 0;
        for (let i = 0; i < dim; i++) { const v = coord[k * dim + i]; if (v === 0 || v === N - 1) { boundary = true; break; } sum += phi[k - strides[i]] + phi[k + strides[i]]; }
        if (!boundary) phi[k] += omega * ((sum + (k === src ? 1 : 0)) / (2 * dim) - phi[k]);
      }
    }
    const prof = [];
    // Shell average over all directions (reduces lattice anisotropy): bins of width 1 around r.
    const rmax = Math.floor(c * 0.6), sums = new Float64Array(rmax + 2), counts = new Float64Array(rmax + 2);
    for (let k = 0; k < size; k++) {
      let d2 = 0;
      for (let i = 0; i < dim; i++) { const v = coord[k * dim + i] - c; d2 += v * v; }
      const b = Math.round(Math.sqrt(d2));
      if (b >= 1 && b <= rmax) { sums[b] += phi[k]; counts[b] += 1; }
    }
    for (let r = 1; r <= rmax; r++) prof.push([r, sums[r] / counts[r]]);
    // slice through the source for the picture
    const slice = [];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const co = Array(dim).fill(c); co[0] = x; co[1] = y; slice.push(phi[idx(co)]); }
    return { N, prof, slice };
  };
  const fitExponent = prof => { // force F = -dphi/dr ~ r^-p, fit p from the middle range
    // Force between neighbouring radii; drop the innermost (lattice-scale) and outermost (box-boundary) points.
    const forces = prof.slice(0, -1).map(([r, v], i) => [r + .5, v - prof[i + 1][1]]);
    const pts = forces.slice(1, -1).filter(([, f]) => f > 0);
    const xs = pts.map(p => Math.log(p[0])), ys = pts.map(p => Math.log(p[1]));
    const mx = xs.reduce((a, b) => a + b) / xs.length, my = ys.reduce((a, b) => a + b) / ys.length;
    const slope = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0) / xs.reduce((s, x) => s + (x - mx) ** 2, 0);
    return -slope;
  };
  // Run the lattice solve in a Web Worker so the page stays responsive; fall back to the main thread.
  let worker = null, runId = 0;
  try {
    const src = 'const solve = ' + solve.toString() + '; onmessage = e => postMessage(solve(e.data));';
    worker = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
  } catch { worker = null; }
  const compute = dim => worker
    ? new Promise(resolve => { worker.onmessage = e => resolve(e.data); worker.postMessage(dim); })
    : new Promise(resolve => setTimeout(() => resolve(solve(dim)), 30));
  const gravity = () => {
    const dim = +$('#fl-dim').value;
    $('#fl-g-out').textContent = 'Computing...';
    const token = ++runId;
    compute(dim).then(({ N, prof, slice }) => {
      if (token !== runId) return; // a newer request superseded this one
      const cv = $('#fl-field'), ctx = cv.getContext('2d');
      cv.width = N; cv.height = N;
      const img = ctx.createImageData(N, N), max = Math.max(...slice);
      slice.forEach((v, i) => { const t = Math.pow(v / max, 0.35); img.data.set([20 + 85 * t, 30 + 182 * t, 50 + 158 * t, 255], i * 4); });
      ctx.putImageData(img, 0, 0);
      const p = fitExponent(prof);
      const svg = $('#fl-plot'); const W = 300, H = 170;
      svg.replaceChildren(sv('path', { d: 'M30,10V150H295', fill: 'none', stroke: 'var(--line-strong)' }), sv('text', { x: 34, y: 18, class: 'fl-t' }, 'pull of the mass vs distance'), sv('text', { x: 250, y: 165, class: 'fl-t' }, 'distance'));
      const forces = prof.slice(0, -1).map(([r, v], i) => [r + .5, v - prof[i + 1][1]]);
      const fm = forces[0][1];
      const pts = forces.map(([r, f]) => [30 + (r / forces[forces.length - 1][0]) * 260, 150 - (f / fm) * 135]);
      svg.append(sv('polyline', { points: pts.map(q => q.join(',')).join(' '), fill: 'none', stroke: 'var(--cyan)', 'stroke-width': 2 }));
      const newton = forces.map(([r]) => [30 + (r / forces[forces.length - 1][0]) * 260, 150 - ((forces[0][0] / r) ** 2) * 135]);
      svg.append(sv('polyline', { points: newton.map(q => q.join(',')).join(' '), fill: 'none', stroke: 'var(--gold)', 'stroke-dasharray': '4 3' }), sv('text', { x: 200, y: 40, class: 'fl-t', fill: 'var(--gold)' }, 'Newton 1/r²'));
      const law = { 2: 'force ~ 1/r, not Newton\'s law', 3: 'force ~ 1/r²: Newton\'s inverse-square law', 4: 'force ~ 1/r³ (no stable orbits)' }[dim];
      $('#fl-g-out').textContent = `${dim} space dimensions: measured force exponent ${p.toFixed(2)} (expected ${dim - 1}; a finite lattice agrees to about 10%). ${law}.`;
      $('#fl-g-out').className = 'fl-verdict ' + (dim === 3 ? 'diff' : 'same');
    });
  };
  $('#fl-dim').addEventListener('change', gravity);

  pickers(); histories(); blocks(); gravity();
})();
