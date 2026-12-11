/* Citation tracker view: renders data/public/citations.json into [data-citations]. */
(() => {
  const root = document.querySelector('[data-citations]');
  if (!root) return;
  const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const doiUrl = (d) => 'https://doi.org/' + d;
  const fmt = (n) => (n == null ? '–' : Number(n).toLocaleString('en'));

  function spark(points, key) {
    const vals = points.map((p) => p[key]).filter((v) => v != null);
    if (vals.length < 2) return '';
    const w = 96, h = 26, max = Math.max(...vals), min = Math.min(...vals);
    const xy = vals.map((v, i) => `${(i / (vals.length - 1)) * w},${h - 2 - ((v - min) / (max - min || 1)) * (h - 4)}`);
    return `<svg class="cit-spark" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" aria-hidden="true"><polyline points="${xy.join(' ')}"/></svg>`;
  }

  function servers(work) {
    const latest = {};
    work.records.forEach((r) => { latest[r.server] = r; });
    return Object.values(latest).map((r) => `<a class="cit-chip" href="${doiUrl(r.doi)}" title="${esc(r.doi)}">${esc(r.server)}</a>`).join('');
  }

  function render(data) {
    const works = data.works;
    const total = (k) => works.reduce((s, w) => s + (k === 'citations' || k === 'self_citations' ? w[k] : (w.usage?.[k] || 0)), 0);
    const hist = (id) => data.history.map((h) => h.works[id] || {});
    const updated = data.updated_at.slice(0, 10);
    const stats = [
      ['Works found', works.length, 'All versions and servers merged'],
      ['External citations', total('citations'), 'Citing works by other authors'],
      ['Self-citations', total('self_citations'), 'Counted apart'],
      ['Zenodo views', total('views'), 'All versions'],
      ['Zenodo downloads', total('downloads'), 'All versions'],
    ];
    const rows = works.map((w) => {
      const h = hist(w.id);
      const kind = w.cls === 'software' ? 'Software' : 'Paper';
      const cites = w.citing.length
        ? `<ul class="cit-list">${w.citing.map((c) => `<li>${c.new ? '<span class="cit-new">new</span>' : ''}<a href="${c.doi ? doiUrl(c.doi) : esc(c.key)}">${esc(c.title)}</a> <small>${esc([c.venue, c.year].filter(Boolean).join(' · '))}</small></li>`).join('')}</ul>`
        : '';
      return `<tr>
        <th scope="row"><span class="cit-kind cit-${kind.toLowerCase()}">${kind}</span> ${esc(w.title)}<div class="cit-chips">${servers(w)}<small>${w.records.length} record${w.records.length > 1 ? 's' : ''} · since ${esc(w.first.slice(0, 4))}</small></div>${cites}</th>
        <td class="cit-num"><b>${w.citations}</b>${spark(h, 'citations')}</td>
        <td class="cit-num">${w.self_citations}</td>
        <td class="cit-num">${fmt(w.usage?.views)}${w.usage ? spark(h, 'views') : ''}</td>
        <td class="cit-num">${fmt(w.usage?.downloads)}${w.usage ? spark(h, 'downloads') : ''}</td>
      </tr>`;
    }).join('');
    const failed = data.failures.length ? `<p class="cit-note">Last check could not reach: ${esc(data.failures.join('; '))}. Earlier values are kept.</p>` : '';
    const cand = data.arxiv_candidates.length ? `<p class="cit-note">arXiv name matches awaiting confirmation: ${data.arxiv_candidates.map((c) => `<a href="https://arxiv.org/abs/${esc(c.arxiv)}">${esc(c.arxiv)}</a>`).join(', ')}.</p>` : '';
    root.innerHTML = `
      <div class="glance-stats cit-stats">${stats.map(([k, v, d]) => `<div><strong>${fmt(v)}</strong><span>${k}</span><small>${d}</small></div>`).join('')}</div>
      <div class="table-scroll"><table class="cit-table">
        <thead><tr><th scope="col">Work and where it is published</th><th scope="col">External citations</th><th scope="col">Self</th><th scope="col">Views</th><th scope="col">Downloads</th></tr></thead>
        <tbody>${rows}</tbody></table></div>
      <p class="cit-note">Found automatically by ORCID <a href="https://orcid.org/${esc(data.orcid)}">${esc(data.orcid)}</a> in Crossref (Preprints.org), DataCite (Zenodo) and arXiv; citing works from INSPIRE-HEP (physics papers), OpenAlex and DataCite. Checked ${esc(updated)}, refreshed weekly${data.history.length < 2 ? '; trend lines appear from the second check' : ''}. Preprints.org does not publish view counts.</p>${failed}${cand}`;
  }

  fetch('data/public/citations.json', { cache: 'no-cache' })
    .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
    .then(render)
    .catch(() => { root.innerHTML = '<p class="cit-note">Citation data could not be loaded.</p>'; });
})();
