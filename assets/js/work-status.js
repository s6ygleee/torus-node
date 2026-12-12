(() => {
  const board = document.querySelector('[data-work-board]');
  if (!board) return;
  const COLS = [['in_progress', 'In progress'], ['ready', 'Ready'], ['backlog', 'Backlog'], ['done', 'Done']];
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text !== undefined) n.textContent = text; return n; };
  const href = id => /^(LC|PRED|BR)-/.test(id) ? 'logic-chain.html#' + id : /^P[01]-/.test(id) ? 'control-center.html#' + id : /^TN-C/.test(id) ? 'challenges.html#' + id : 'challenges.html#' + id;
  fetch('data/public/work-status.json').then(r => r.json()).then(d => {
    board.replaceChildren(...COLS.map(([key, label]) => {
      const items = d.items.filter(i => i.status === key);
      const col = el('div', 'wb-col');
      col.append(el('h3', '', label + ' · ' + items.length));
      items.forEach(i => {
        const a = el('a', 'wb-card prio-' + i.priority);
        a.href = href(i.public_id);
        a.append(el('b', '', i.public_id), el('span', '', i.title), el('small', '', i.priority + ' · ' + i.updated));
        col.append(a);
      });
      return col;
    }));
    const meta = document.querySelector('[data-work-meta]');
    if (meta) meta.textContent = 'Mirrored from the maintainer work board on ' + d.updated_at.slice(0, 10) + '. Public IDs, titles, status and priority only.';
  }).catch(() => { board.textContent = 'The work board could not be loaded.'; });
})();
