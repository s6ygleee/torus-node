(() => {
  const root = document.querySelector('[data-branch-lab]');
  if (!root) return;
  const $ = sel => root.querySelector(sel);
  const NS = 'http://www.w3.org/2000/svg';
  const s = (tag, attrs, text) => { const n = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v)); if (text !== undefined) n.textContent = text; return n; };

  // Values transcribed from preprint v2 (benchmark and constrained-specialisation tables).
  const ROUTES = {
    v1: { label: 'Fixed reference V1', lo: 172.89, hi: 172.89, alphaShift: 0.32, note: 'Bound moves by 0.32 GeV per 0.0009 change of alpha_s (direction not tabulated, shown as a band).' },
    v11a: { label: 'Selected class V11, option (a)', lo: 174.31, hi: 174.31, alphaShift: 0, note: 'Assumes the unproved global lower bound M* >= 5.906e8 GeV.' },
    v11b: { label: 'Selected class V11, option (b)', lo: 173.0, hi: 173.9, alphaShift: 0, note: 'Assumes a heavy-state threshold at M* (plausible, not proved); the bound lies in 173.0-173.9 GeV.' }
  };
  const MEAS = { direct: [172.57, 0.29, 'Manuscript comparison value'], pole: [172.80, 0.26, '2026 pole-mass global fit (different mass definition)'] };
  const DIPOLE = { '3e-12': ['1.3-5.2e-6', '1.9e-6 to 1.7e-5'], '1e-11': ['2.5-9.4e-6', '3.4e-6 to 3.1e-5'], '1e-10': ['0.78-3.0e-5', '1.1e-5 to 9.8e-5'] };

  const topDraw = () => {
    const r = ROUTES[$('#bl-route').value];
    const custom = $('#bl-meas').value === 'custom';
    const [m, sig, src] = custom ? [Number($('#bl-mt').value), Number($('#bl-sig').value), 'Your value'] : MEAS[$('#bl-meas').value];
    const da = Number($('#bl-as').value);
    const shift = r.alphaShift * Math.abs(da - 0.1180) / 0.0009;
    const lo = r.lo - shift, hi = r.hi + shift;
    $('#bl-as-out').value = da.toFixed(4);
    const svg = $('#bl-top');
    const W = 640, X = v => 30 + (v - 170.5) / (176 - 170.5) * (W - 60);
    svg.replaceChildren();
    for (let v = 171; v <= 176; v++) svg.append(s('line', { x1: X(v), x2: X(v), y1: 20, y2: 90, stroke: 'var(--line)' }), s('text', { x: X(v), y: 108, 'text-anchor': 'middle', class: 'bl-tick' }, v + ' GeV'));
    svg.append(s('rect', { x: X(m - 2 * sig), y: 40, width: X(m + 2 * sig) - X(m - 2 * sig), height: 30, fill: 'var(--cyan)', opacity: .18 }),
      s('rect', { x: X(m - sig), y: 40, width: X(m + sig) - X(m - sig), height: 30, fill: 'var(--cyan)', opacity: .35 }),
      s('line', { x1: X(m), x2: X(m), y1: 34, y2: 76, stroke: 'var(--cyan)', 'stroke-width': 2 }),
      s('rect', { x: X(lo) - 1, y: 22, width: Math.max(2, X(hi) - X(lo) + 2), height: 66, fill: 'var(--gold)', opacity: .8 }),
      s('text', { x: X(hi) + 6, y: 30, class: 'bl-tick' }, 'model bound'),
      s('text', { x: X(m) - 6, y: 30, 'text-anchor': 'end', class: 'bl-tick' }, 'measured'));
    const z = (m - lo) / sig; // tightest end of the bound
    const verdict = z > 3 ? 'Refuted at more than 3 sigma for this route.' : z > 2 ? 'Tension: the measurement exceeds the bound by more than 2 sigma.' : z > 0 ? 'Measurement above the bound but within 2 sigma: not refuted.' : 'Consistent: the measurement lies below the bound.';
    $('#bl-top-out').textContent = `${r.label}: m_t <= ${lo === hi ? lo.toFixed(2) : lo.toFixed(2) + '-' + hi.toFixed(2)} GeV. ${src}: ${m.toFixed(2)} +- ${sig.toFixed(2)} GeV. Margin to the tightest end ${((lo - m) / sig).toFixed(1)} sigma. ${verdict} ${r.note}`;
  };

  const axionDraw = () => {
    const lf = Number($('#bl-fa').value);
    const fa = 10 ** lf;
    const ma = 5.70e12 / fa; // micro-eV, QCD relation used in the manuscript
    $('#bl-fa-out').value = fa.toExponential(2) + ' GeV';
    const svg = $('#bl-ax');
    const W = 640, L = v => 30 + (Math.log10(v) + 5) / 10 * (W - 60); // 1e-5 .. 1e5 micro-eV
    svg.replaceChildren();
    for (let e = -5; e <= 5; e++) svg.append(s('line', { x1: L(10 ** e), x2: L(10 ** e), y1: 14, y2: 128, stroke: 'var(--line)' }), s('text', { x: L(10 ** e), y: 146, 'text-anchor': 'middle', class: 'bl-tick' }, '1e' + e));
    const band = (a, b, y, color, label) => svg.append(s('rect', { x: L(a), y, width: L(b) - L(a), height: 16, fill: color, opacity: .55, rx: 3 }), s('text', { x: L(b) + 6, y: y + 12, class: 'bl-tick' }, label));
    band(40, 400, 20, 'var(--cyan)', 'MADMAX design range');
    band(40, 80, 42, 'var(--green)', 'ALPHA Phase I');
    band(80, 200, 64, 'var(--green)', 'ALPHA later');
    band(124, 9651, 86, 'var(--gold)', 'option (a) branch');
    const mark = (v, label) => svg.append(s('line', { x1: L(v), x2: L(v), y1: 14, y2: 128, stroke: 'var(--rose)', 'stroke-dasharray': '3 3' }), s('text', { x: L(v) + 4, y: 124, class: 'bl-tick' }, label));
    mark(358, 'V1');
    mark(5.70e12 / 5.8e16, 'V11');
    const inRange = ma >= 1e-5 && ma <= 1e5;
    if (inRange) svg.append(s('circle', { cx: L(ma), cy: 110, r: 7, fill: 'var(--ink)' }));
    const covered = [[40, 400, 'MADMAX design range'], [40, 80, 'ALPHA Phase I'], [80, 200, 'ALPHA later stage']].filter(([a, b]) => ma >= a && ma <= b).map(x => x[2]);
    $('#bl-ax-out').textContent = `f_a = ${fa.toExponential(2)} GeV gives m_a = ${ma < 0.01 ? ma.toExponential(2) : ma.toFixed(2)} micro-eV (m_a = 5.70 micro-eV x 10^12 GeV / f_a). ` + (covered.length ? 'Inside: ' + covered.join(', ') + '. ' : 'Outside the listed haloscope ranges. ') + 'The model sets f_a = M*: V1 gives 358 micro-eV, the selected class V11 about 0.1 neV.';
  };

  const dipoleDraw = () => {
    const [d, g] = DIPOLE[$('#bl-ok').value];
    $('#bl-dip-out').textContent = `|Omega_k| = ${$('#bl-ok').value}: alpha dipole D_alpha = ${d}, G dipole ${g}, same direction. The disputed 1e-5 alpha-dipole claim would need |Omega_k| of about 1e-11 to 2e-10.`;
  };

  const routeList = data => {
    const sel = $('#bl-route').value;
    const path = sel === 'v1' ? /^V1\b/ : /^V11/;
    const pick = data.predictions.filter(p => path.test(p.path) && (sel === 'v1' || !/option \((a|b)\)/.test(p.path) || p.path.includes(sel === 'v11a' ? '(a)' : '(b)')));
    $('#bl-list').replaceChildren(...pick.map(p => {
      const li = document.createElement('li');
      const a = document.createElement('a'); a.href = 'logic-chain.html#' + p.id; a.textContent = p.id + ' ' + p.title;
      li.className = 'st-' + p.status; li.append(a, document.createTextNode(' · ' + p.verdict)); return li;
    }));
  };

  let chain = null;
  const all = () => { topDraw(); axionDraw(); dipoleDraw(); if (chain) routeList(chain); };
  root.addEventListener('input', all);
  $('#bl-meas').addEventListener('change', () => { $('#bl-custom').hidden = $('#bl-meas').value !== 'custom'; all(); });
  fetch('data/public/logic-chain.json').then(r => r.json()).then(d => { chain = d; routeList(d); }).catch(() => {});
  all();
})();
