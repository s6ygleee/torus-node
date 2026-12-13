// Runs when the browser is idle so tooltips never delay first paint or input.
(window.requestIdleCallback || (run => setTimeout(run, 200)))(() => {
  // Explain stable IDs (LC-09, PRED-001, BR-3, P0-01, TN-C002, TN-OP-01) wherever they
  // appear in page text: a dotted underline with a plain-language tooltip.
  const main = document.querySelector('main');
  if (!main) return;
  const ID_RE = /\b(LC-\d{2}|PRED-\d{3}|BR-\d|P[01]-\d{2}|TN-OP-\d{2}|TN-[A-Z]\d{3})\b/g;
  const KIND = { LC: 'Logic-chain step', PRED: 'Prediction', BR: 'Branch point', P0: 'Research track (priority 0)', P1: 'Research track (priority 1)', 'TN-OP': 'Open problem', 'TN-C': 'Challenge', 'TN-P': 'Project' };
  const STATUS = { proved: 'proved for the finite model', conditional: 'holds under stated premises', open: 'open', internal: 'declared choice', consistent: 'consistent with data', untested: 'not yet tested', failed: 'not reproduced' };
  const SKIP = new Set(['SCRIPT', 'STYLE', 'TEXTAREA', 'INPUT', 'SELECT', 'OPTION', 'ABBR', 'CODE', 'PRE']);
  const info = {};
  const kindOf = id => id.startsWith('TN-OP') ? KIND['TN-OP'] : KIND[id.slice(0, id.startsWith('TN-') ? 4 : id.indexOf('-') === 2 ? 2 : id.indexOf('-'))] || 'ID';

  // Load the ID data only when the page shows an ID (now or after a catalog renders).
  const HAS_ID = /\b(LC-\d{2}|PRED-\d{3}|BR-\d|P[01]-\d{2}|TN-OP-\d{2}|TN-[A-Z]\d{3})\b/;
  if (!HAS_ID.test(main.textContent)) {
    const wait = new MutationObserver(() => { if (HAS_ID.test(main.textContent)) { wait.disconnect(); load(); } });
    wait.observe(main, { childList: true, subtree: true, characterData: true });
    return;
  }
  load();

  function load() {
  const get = url => fetch(url).then(r => r.ok ? r.json() : null).catch(() => null);
  Promise.all([get('data/public/logic-chain.json'), get('data/public/control-center.json'), get('data/public/challenges.json'), get('data/public/projects.json')]).then(([chain, cc, ch, pr]) => {
    if (chain) {
      chain.nodes.forEach(n => { info[n.id] = `${n.title}: ${STATUS[n.status] || n.status}, ${n.importance} importance`; });
      chain.predictions.forEach(p => { info[p.id] = `${p.title}: ${p.verdict}`; });
      chain.junctions.forEach(j => { info[j.id] = `Where the route can split: ${j.at}. Chosen by: ${j.selector}`; });
    }
    if (cc) cc.workstreams.forEach(w => { info[w.id] = `${w.title}: ${w.public_summary}`; });
    [ch, pr].forEach(d => d && (d.items || []).forEach(i => { if (i.id && i.title) info[i.id] = i.title; }));
    for (let n = 1; n <= 7; n++) info['TN-OP-0' + n] = info['TN-OP-0' + n] || 'One of the seven open research problems';
    annotate(main);
    let timer = null;
    new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(() => annotate(main), 150); }).observe(main, { childList: true, subtree: true });
  });
  }

  function annotate(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: t => {
        for (let p = t.parentElement; p && p !== root; p = p.parentElement) {
          if (SKIP.has(p.tagName) || p.namespaceURI === 'http://www.w3.org/2000/svg' || p.classList.contains('lc-anchors')) return NodeFilter.FILTER_REJECT;
        }
        ID_RE.lastIndex = 0;
        return ID_RE.test(t.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(t => {
      const frag = document.createDocumentFragment();
      let last = 0;
      t.nodeValue.replace(ID_RE, (m, id, at) => {
        if (at > last) frag.append(t.nodeValue.slice(last, at));
        const a = document.createElement('abbr');
        a.className = 'id-tip';
        a.textContent = id;
        a.title = kindOf(id) + ' · ' + (info[id] || 'stable public ID');
        frag.append(a);
        last = at + m.length;
        return m;
      });
      if (last < t.nodeValue.length) frag.append(t.nodeValue.slice(last));
      t.replaceWith(frag);
    });
  }
});
