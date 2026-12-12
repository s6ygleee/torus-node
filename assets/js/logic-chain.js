(() => {
  const svg = document.querySelector('[data-lc-svg]');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const NAME = { proved: 'Proved (finite)', conditional: 'Conditional', open: 'Open', consistent: 'Consistent', untested: 'Untested', failed: 'Not reproduced', internal: 'Internal or declared' };
  const DASH = { open: '2 5', conditional: '7 5', internal: '3 3' };
  const color = status => 'var(--' + status + ')';

  const s = (tag, attrs, text) => {
    const node = document.createElementNS(NS, tag);
    for (const [key, value] of Object.entries(attrs || {})) node.setAttribute(key, String(value));
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const el = (tag, text, className) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const dot = status => { const d = el('span', undefined, 'lc-dot'); d.style.background = color(status); return d; };

  const draw = data => {
    const preds = data.predictions.map(p => ({ ...p, x: 1010, w: 220, h: 40, prediction: true }));
    const all = [...data.nodes, ...preds];
    const by = Object.fromEntries(all.map(n => [n.id, n]));

    const defs = s('defs');
    const marker = s('marker', { id: 'lc-ar', viewBox: '0 0 10 10', refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: 'auto-start-reverse' });
    marker.append(s('path', { d: 'M0,0L10,5L0,10z', fill: 'context-stroke' }));
    defs.append(marker);

    // Stage bands: read the board left to right.
    const TOP = 54;
    const STAGES = [
      [0, 228, '1 · Source and model', 'where the cells come from'],
      [228, 452, '2 · Proved finite core', 'checked in Lean'],
      [452, 722, '3 · Bridges to physics', 'hold under stated premises'],
      [722, 935, '4 · Vacuum selection', 'chosen by data, not derived'],
      [935, 1240, '5 · Predictions and tests', 'compared with experiments'],
    ];
    const bands = STAGES.map(([x0, x1, title, sub], i) => {
      const g = s('g', { class: 'lc-band' });
      g.append(s('rect', { x: x0, y: 0, width: x1 - x0, height: 740, fill: i % 2 ? 'rgba(159,195,222,.035)' : 'rgba(159,195,222,.0)' }),
        s('text', { x: x0 + 12, y: 22, class: 'lc-stage' }, title),
        s('text', { x: x0 + 12, y: 39, class: 'lc-stage-sub' }, sub));
      return g;
    });
    const board = s('g', { transform: `translate(0,${TOP})` });
    svg.replaceChildren(defs, ...bands, board);
    board.append(s('text', { class: 'lc-lbl', x: 1010, y: 18 }, 'Outputs of the V11 route'),
      s('text', { class: 'lc-lbl', x: 1010, y: 398 }, 'Outputs of the V1 route'));

    for (const p of preds) {
      const a = by[p.from];
      const x1 = a.x + a.w, y1 = a.y + a.h / 2, x2 = p.x, y2 = p.y + p.h / 2, mx = x1 + (x2 - x1) * 0.55;
      board.append(s('path', { d: `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`, fill: 'none', stroke: color(p.status), 'stroke-width': 1.6, opacity: 0.75, 'data-from': p.from, 'data-to': p.id }));
    }
    for (const e of data.edges) {
      const a = by[e.from], b = by[e.to];
      const vertical = Math.abs(a.x - b.x) < 40;
      let x1, y1, x2, y2, d;
      if (vertical) {
        x1 = x2 = a.x + a.w / 2;
        y1 = a.y > b.y ? a.y : a.y + a.h;
        y2 = a.y > b.y ? b.y + b.h : b.y;
        d = `M${x1},${y1}L${x2},${y2}`;
      } else {
        x1 = a.x + a.w; y1 = a.y + a.h / 2; x2 = b.x; y2 = b.y + b.h / 2;
        const mx = (x1 + x2) / 2;
        d = `M${x1},${y1}C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
      }
      const path = s('path', { d, fill: 'none', stroke: e.status === 'proved' ? 'currentColor' : color(e.status), 'stroke-width': e.status === 'proved' ? 3 : 2.4, 'marker-end': 'url(#lc-ar)', 'data-from': e.from, 'data-to': e.to });
      if (DASH[e.status]) path.setAttribute('stroke-dasharray', DASH[e.status]);
      board.append(path);
      if (e.label && (vertical || x2 - x1 >= 60)) { // very short links keep their meaning in the stage band
        const lx = vertical ? x1 + 8 : (x1 + x2) / 2;
        let ly = (y1 + y2) / 2 - 6;
        if (data.junctions.some(j => Math.abs(j.x - lx) < 45 && Math.abs(j.y - ly) < 18)) ly += 26; // move clear of a branch diamond
        board.append(s('text', { class: 'lc-lbl', x: lx, y: ly, 'text-anchor': vertical ? 'start' : 'middle', 'data-from': e.from, 'data-to': e.to }, e.label));
      }
    }
    for (const n of all) {
      const g = s('g', { class: 'lc-n', tabindex: 0, role: 'button', 'data-id': n.id, 'aria-label': n.title + ': ' + NAME[n.status] });
      const rect = s('rect', { x: n.x, y: n.y, width: n.w, height: n.h, rx: 5, stroke: color(n.status) });
      if (!n.prediction && DASH[n.status]) rect.setAttribute('stroke-dasharray', DASH[n.status]);
      g.append(rect, s('title', {}, n.title + ' — ' + NAME[n.status] + (n.verdict ? ' · ' + n.verdict : '')));
      if (n.prediction) {
        g.append(s('circle', { cx: n.x + 14, cy: n.y + 14, r: 6, fill: color(n.status) }),
          s('text', { x: n.x + 28, y: n.y + 17 }, n.title),
          s('text', { x: n.x + 28, y: n.y + 32, class: 'lc-sub', fill: color(n.status) }, n.verdict));
      } else {
        g.append(s('circle', { cx: n.x + n.w - 11, cy: n.y + 11, r: 5, fill: color(n.status) }),
          s('text', { class: 't', x: n.x + 10, y: n.y + 19 }, n.title),
          ...n.lines.map((line, i) => s('text', { x: n.x + 10, y: n.y + 36 + i * 15 }, line)));
      }
      board.append(g);
    }
    // Label offsets per branch point so names never sit on a box.
    const LBL = { 'BR-1': [18, 4, 'start'], 'BR-2': [16, -12, 'start'], 'BR-3': [-18, 4, 'end'], 'BR-4': [-18, 4, 'end'], 'BR-5': [-12, 26, 'end'], 'BR-6': [-18, 4, 'end'] };
    for (const j of data.junctions) {
      const g = s('g', { class: 'lc-n lc-jn', tabindex: 0, role: 'button', 'data-id': j.id, 'aria-label': 'Branch point ' + j.id + ': ' + j.at });
      g.append(s('rect', { x: j.x - 13, y: j.y - 13, width: 26, height: 26, transform: `rotate(45 ${j.x} ${j.y})`, style: 'fill:var(--ink);stroke:var(--panel)' }),
        s('text', { x: j.x, y: j.y + 4, 'text-anchor': 'middle' }, j.id.replace('BR-', 'B')),
        s('text', { x: j.x + (LBL[j.id] || [18, 4, 'start'])[0], y: j.y + (LBL[j.id] || [18, 4, 'start'])[1], 'text-anchor': (LBL[j.id] || [18, 4, 'start'])[2], class: 'lc-jlbl' }, j.at),
        s('title', {}, j.id + ' · ' + j.at + ' — ' + j.arms));
      board.append(g);
      by[j.id] = { ...j, title: j.at, what: 'Arms: ' + j.arms, evidence: 'Chosen by: ' + j.selector, branches: 'This is a point where the route can split; each arm leads to different outputs.', track: '', lines: [] };
    }

    // Hover or focus a box: keep its upstream route and downstream outputs, dim the rest.
    const JOIN = { 'BR-1': ['LC-01', 'LC-02'], 'BR-2': ['LC-07', 'LC-08', 'LC-10'], 'BR-3': ['LC-08', 'LC-09'], 'BR-4': ['LC-09', 'PRED-002', 'PRED-003'], 'BR-5': ['LC-09', 'PRED-012', 'PRED-010', 'PRED-011'], 'BR-6': ['LC-09', 'PRED-005'] };
    const links = [...data.edges.map(e => [e.from, e.to]), ...data.predictions.map(p => [p.from, p.id])];
    const walk = (start, forward) => {
      const seen = new Set([start]), todo = [start];
      while (todo.length) {
        const cur = todo.pop();
        for (const [a, b] of links) {
          const [from, to] = forward ? [a, b] : [b, a];
          if (from === cur && !seen.has(to)) { seen.add(to); todo.push(to); }
        }
      }
      return seen;
    };
    const related = id => {
      const roots = JOIN[id] || [id];
      const keep = new Set(JOIN[id] ? [id] : []);
      roots.forEach(r => { walk(r, true).forEach(x => keep.add(x)); walk(r, false).forEach(x => keep.add(x)); });
      return keep;
    };
    const focus = id => {
      const keep = id ? related(id) : null;
      if (keep) Object.entries(JOIN).forEach(([j, roots]) => { if (roots.some(r => keep.has(r))) keep.add(j); });
      board.querySelectorAll('[data-id]').forEach(el => el.classList.toggle('dim', !!keep && !keep.has(el.dataset.id)));
      board.querySelectorAll('[data-from]').forEach(el => el.classList.toggle('dim', !!keep && !(keep.has(el.dataset.from) && keep.has(el.dataset.to))));
    };
    board.addEventListener('mouseover', e => { const g = e.target.closest('.lc-n'); if (g) focus(g.dataset.id); });
    board.addEventListener('mouseleave', () => focus(null));
    board.addEventListener('focusin', e => { const g = e.target.closest('.lc-n'); if (g) focus(g.dataset.id); });
    board.addEventListener('focusout', () => focus(null));
    return by;
  };

  const REPO = 'https://github.com/s6ygleee/torus-node';
  const link = (text, href) => { const a = el('a', text); a.href = href; return a; };
  const formUrl = (template, id, title) => REPO + '/issues/new?' + new URLSearchParams({ template, title: title + id + ' ', target: id }).toString();
  let EXPS = {}, WATCH = [], WORK = [];

  const panelFor = (panel, n) => {
    const tag = el('span', NAME[n.status], 'lc-tag');
    tag.style.background = color(n.status);
    const dl = el('dl');
    const rows = n.prediction
      ? [['ID', n.id], ['Route', n.path], ['Model value', n.value], ['Comparison', n.comparison], ['Verdict', n.verdict], ['Conditions', n.experiment]]
      : [['ID', n.id], ['Importance', n.importance], ['What it is', n.what], ['Evidence and limits', n.evidence], ['Branches', n.branches]];
    for (const [k, v] of rows) dl.append(el('dt', k), el('dd', v));
    const tasks = WORK.filter(w => w.public_id === n.id || (n.track && w.public_id === n.track));
    if (tasks.length) {
      const dd = el('dd');
      tasks.forEach(w => dd.append(el('p', w.public_id + ': ' + w.status.replace('_', ' ') + ', ' + w.priority + ' priority (updated ' + w.updated + ')')));
      dd.append(link('Live work board', 'control-center.html#work-board'));
      dl.append(el('dt', 'Work status'), dd);
    }
    if (n.track) { const dd = el('dd'); dd.append(link('Research track ' + n.track, 'control-center.html#' + n.track)); dl.append(el('dt', 'Work on it'), dd); }
    if (n.prediction && n.experiments.length) {
      const dd = el('dd');
      for (const id of n.experiments) {
        const x = EXPS[id]; if (!x) continue;
        const p = el('p', x.name + ' (' + x.status + ', ' + x.location + '). ' + x.coverage + '. Checked ' + x.checked + '. ');
        x.sources.forEach(s => p.append(link(s.label, s.url), document.createTextNode(' ')));
        dd.append(p);
      }
      dl.append(el('dt', 'Experiments'), dd);
    }
    if (n.prediction) {
      const recent = WATCH.filter(q => q.predictions.includes(n.id)).flatMap(q => q.entries).slice(0, 3);
      if (recent.length) {
        const dd = el('dd');
        recent.forEach(e => { const p = el('p', (e.new ? 'New: ' : '') + e.published + ' '); p.append(link(e.title, e.url)); dd.append(p); });
        dl.append(el('dt', 'Latest related papers (weekly arXiv watch)'), dd);
      }
    }
    const act = el('p', undefined, 'lc-actions');
    act.append(link('Submit a calculation or data comparison', formUrl('computational-or-empirical-result.yml', n.id, '[Evidence]: ')), document.createTextNode(' · '),
      link('Submit a Lean or proof check', formUrl('mathematical-verification.yml', n.id, '[Verification]: ')), document.createTextNode(' · '),
      link('Report an error', REPO + '/issues/new?template=counterexample-or-error.yml&title=' + encodeURIComponent('[Possible error]: ' + n.id + ' ')), document.createTextNode(' · '),
      link('Discussion and records for ' + n.id, REPO + '/issues?q=' + encodeURIComponent(n.id)));
    panel.replaceChildren(tag, el('h3', n.title), dl, act);
  };

  const fillWeak = data => {
    const rank = { critical: 0, high: 1, medium: 2, low: 3 };
    const items = [...data.nodes.filter(n => n.status === 'open' || n.status === 'conditional').map(n => ({ id: n.id, title: n.title, st: n.status, imp: n.importance, why: n.evidence, track: n.track })),
      ...data.junctions.filter(j => j.status !== 'internal').map(j => ({ id: j.id, title: j.at, st: j.status, imp: j.importance, why: j.selector, track: '' }))]
      .sort((a, b) => rank[a.imp] - rank[b.imp] || a.id.localeCompare(b.id));
    const labels = ['Importance', 'ID', 'Weak point', 'Why it is weak', 'Status'];
    document.querySelector('[data-lc-weak]').replaceChildren(...items.map(w => {
      const tr = el('tr');
      [w.imp, w.id, w.title, w.why].forEach((c, i) => { const td = el('td', c); td.dataset.l = labels[i]; tr.append(td); });
      const td = el('td', undefined, 'nowrap'); td.dataset.l = labels[4]; td.append(dot(w.st), document.createTextNode(NAME[w.st]));
      if (w.track) { td.append(document.createTextNode(' · ')); td.append(link(w.track, 'control-center.html#' + w.track)); }
      tr.append(td); return tr;
    }));
  };

  const fillExperiments = exps => {
    const labels = ['Experiment', 'Where', 'Status', 'Coverage', 'Predictions', 'Source'];
    document.querySelector('[data-lc-exp]').replaceChildren(...exps.experiments.map(x => {
      const tr = el('tr');
      [x.name, x.location, x.status + ' (checked ' + x.checked + ')', x.coverage, x.predictions.join(', ')].forEach((c, i) => { const td = el('td', c); td.dataset.l = labels[i]; tr.append(td); });
      const td = el('td'); td.dataset.l = labels[5]; x.sources.forEach(s => { td.append(link(s.label, s.url), el('br')); }); tr.append(td);
      return tr;
    }));
  };

  const fill = data => {
    fillWeak(data);
    const by = draw(data);
    const panel = document.querySelector('[data-lc-panel]');
    const show = id => {
      svg.querySelectorAll('.lc-n').forEach(g => g.classList.toggle('sel', g.dataset.id === id));
      panelFor(panel, by[id]);
    };
    // Narrow screens: the same chain as a vertical list of steps with their outputs.
    const mobile = document.querySelector('[data-lc-mobile]');
    if (mobile) {
      const card = (n, sub) => {
        const b = el('button', undefined, 'lc-mcard' + (sub ? ' sub' : ''));
        b.type = 'button';
        b.style.borderLeftColor = color(n.status);
        b.append(el('b', n.id + ' ' + n.title), el('span', NAME[n.status] + (n.importance ? ' · ' + n.importance : '') + (n.verdict ? ' · ' + n.verdict : '')));
        b.addEventListener('click', () => { show(n.id); panel.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
        return b;
      };
      const preds = id => data.predictions.filter(p => p.from === id).map(p => card(by[p.id], true));
      const order = ['LC-01', 'LC-02', 'LC-03', 'LC-04', 'LC-05', 'LC-06', 'LC-07', 'LC-08', 'LC-09', 'LC-10'];
      mobile.replaceChildren(...order.filter(id => by[id]).flatMap(id => [card(by[id], false), ...preds(id)]),
        el('p', 'Branch points: ' + data.junctions.map(j => j.id + ' ' + j.at).join(' · '), 'lc-mnote'));
    }
    svg.addEventListener('click', e => { const g = e.target.closest('.lc-n'); if (g) show(g.dataset.id); });
    svg.addEventListener('keydown', e => {
      const g = e.target.closest('.lc-n');
      if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); show(g.dataset.id); }
    });
    const fromHash = () => { const id = decodeURIComponent(location.hash.slice(1)); if (by[id]) { show(id); svg.scrollIntoView({ block: 'center' }); } };
    show('LC-09');
    fromHash();
    window.addEventListener('hashchange', fromHash);

    const count = st => data.predictions.filter(p => p.status === st).length;
    const verdict = [[count('refuted'), 'refuted predictions'], [count('consistent'), 'consistent, not refuted'], [count('untested'), 'untested'],
      [count('failed'), 'sectors not reproduced or without prediction'], [data.junctions.length, 'branch points'],
      [data.nodes.filter(n => n.status === 'open').length, 'open bridges']];
    document.querySelector('[data-lc-verdict]').replaceChildren(...verdict.map(([v, c]) => { const d = el('div'); d.append(el('strong', String(v)), el('span', c)); return d; }));

    const row = (cells, labels, statusCell) => {
      const tr = el('tr');
      cells.forEach((c, i) => { const td = el('td', c); td.dataset.l = labels[i]; tr.append(td); });
      const td = el('td', undefined, 'nowrap'); td.dataset.l = labels[labels.length - 1];
      td.append(dot(statusCell[0]), document.createTextNode(statusCell[1])); tr.append(td);
      return tr;
    };
    const pl = ['ID', 'Output', 'Route', 'Model value', 'Comparison', 'Verdict'];
    document.querySelector('[data-lc-predictions]').replaceChildren(...data.predictions.map(p => row([p.id, p.title, p.path, p.value, p.comparison], pl, [p.status, p.verdict])));
    const jl = ['Branch', 'Arms', 'What selects', 'Status'];
    document.querySelector('[data-lc-junctions]').replaceChildren(...data.junctions.map(j => row([j.id + ' ' + j.at, j.arms, j.selector], jl, [j.status, NAME[j.status]])));
    document.querySelector('[data-lc-rule]').textContent = data.reading_rule;
    document.querySelector('[data-lc-sources]').replaceChildren(...data.sources.map(src => { const li = el('li'); const a = el('a', src.label); a.href = src.url; li.append(a); return li; }));
    document.querySelector('[data-lc-status]').textContent = 'Snapshot ' + data.source_version + ', based on ' + data.manuscript.label;
  };

  const get = url => fetch(url).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  Promise.all([get('data/public/logic-chain.json'), get('data/public/experiments.json'), get('data/public/literature-watch.json').catch(() => ({ queries: [] })), get('data/public/work-status.json').catch(() => ({ items: [] }))])
    .then(([data, exps, watch, work]) => {
      WORK = work.items || [];
      EXPS = Object.fromEntries(exps.experiments.map(x => [x.id, x]));
      WATCH = watch.queries || [];
      fillExperiments(exps);
      fill(data);
      const w = document.querySelector('[data-lc-watch]');
      if (w && watch.updated_at) w.textContent = 'Literature watch last run ' + watch.updated_at.slice(0, 10) + ' (' + WATCH.reduce((s, q) => s + q.entries.filter(e => e.new).length, 0) + ' new papers since the previous run).';
    })
    .catch(() => { document.querySelector('[data-lc-status]').textContent = 'The snapshot could not be loaded. Open data/public/logic-chain.json directly.'; });
})();
