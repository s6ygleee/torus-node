(() => {
  const root = document.querySelector('[data-control-center]');
  if (!root) return;

  const metrics = document.querySelector('[data-control-metrics]');
  const feed = document.querySelector('[data-verification-feed]');
  const statusLine = document.querySelector('[data-control-status]');
  const priorityFilter = document.querySelector('[data-filter-priority]');
  const stateFilter = document.querySelector('[data-filter-state]');
  const areaFilter = document.querySelector('[data-filter-area]');
  const count = document.querySelector('[data-control-count]');

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const progress = checklist => Math.round(checklist.reduce(
    (sum, item) => sum + (item.status === 'done' ? 1 : item.status === 'in_progress' ? 0.5 : 0), 0
  ) / checklist.length * 100);
  const label = value => value.replaceAll('_', ' ');

  const renderMetrics = data => {
    const values = [
      [data.workstreams.filter(item => item.status === 'active').length, 'active research tracks'],
      [data.workstreams.length, 'defined proof or evidence gaps'],
      [data.workstreams.filter(item => item.public_owner !== 'Unassigned').length, 'tracks with a public owner'],
      [data.verification_feed.filter(item => item.status === 'accepted').length, 'accepted external results']
    ];
    metrics.replaceChildren(...values.map(([value, caption]) => {
      const card = el('div', 'control-metric');
      card.append(el('strong', '', String(value)), el('span', '', caption));
      return card;
    }));
  };

  const renderCard = item => {
    const card = el('article', 'card control-card');
    card.id = item.id;
    const heading = el('div', 'control-card-heading');
    const title = el('div');
    title.append(el('span', 'kicker', item.id + ' / ' + item.priority), el('h2', '', item.title));
    heading.append(title, el('span', 'state-chip ' + item.status, label(item.status)));
    card.append(heading, el('p', 'control-summary', item.public_summary));

    const score = progress(item.checklist);
    const progressHeader = el('div', 'progress-label');
    progressHeader.append(el('span', '', 'Operational progress'), el('strong', '', score + '%'));
    const bar = el('div', 'progress-track');
    const fill = el('span', 'progress-fill');
    fill.style.width = score + '%';
    bar.append(fill);
    card.append(progressHeader, bar);

    const facts = el('dl', 'control-facts');
    [['Area', item.area], ['Public owner', item.public_owner], ['Updated', item.updated_at.slice(0, 10)]]
      .forEach(([term, value]) => facts.append(el('dt', '', term), el('dd', '', value)));
    card.append(el('h3', '', 'Exact open gap'), el('p', 'proof-gap', item.proof_gap));
    const more = el('details', 'control-more');
    more.append(el('summary', '', 'Checklist, owner and verification'), facts);

    const checks = el('ul', 'checklist');
    item.checklist.forEach(check => {
      const row = el('li', 'check-' + check.status);
      row.append(el('span', 'check-mark', check.status === 'done' ? 'Done' : check.status === 'in_progress' ? 'Active' : 'Open'),
        el('span', '', check.label));
      checks.append(row);
    });
    more.append(checks);
    if (item.blocked_by.length) more.append(el('p', 'blocked-line', 'Depends on ' + item.blocked_by.join(', ')));

    const axes = el('div', 'verification-axes');
    Object.entries(item.verification).forEach(([key, value]) => {
      const axis = el('span', 'axis');
      axis.append(el('b', '', key), document.createTextNode(' ' + label(value)));
      axes.append(axis);
    });
    more.append(axes);

    const actions = el('p', 'actions');
    item.public_links.forEach(link => {
      const anchor = el('a', 'button small', link.label);
      anchor.href = link.url;
      actions.append(anchor);
    });
    more.append(actions);
    card.append(more);
    const submit = el('a', 'button small primary', 'Work on this gap');
    const target = new URL(item.submission_url);
    target.searchParams.set('title', '[' + item.id + '] ' + item.title);
    target.searchParams.set('track', item.id);
    submit.href = target.href;
    const submitLine = el('p', 'actions');
    submitLine.append(submit);
    card.append(submitLine);
    return card;
  };

  const renderFeed = entries => {
    feed.replaceChildren(...entries.map(item => {
      const row = el('article', 'verification-row');
      const header = el('div', 'verification-row-head');
      header.append(el('span', 'kicker', item.id + ' / ' + item.subject_id),
        el('span', 'state-chip', label(item.status)));
      row.append(header, el('h3', '', label(item.kind)), el('p', '', item.summary));
      row.append(el('p', 'catalog-meta', 'automation: ' + label(item.automated_checks) +
        ' / semantic: ' + label(item.semantic_review) +
        ' / independent: ' + label(item.independent_reproduction)));
      const link = el('a', '', 'Open the evidence record');
      link.href = item.evidence_url;
      row.append(link);
      return row;
    }));
  };

  fetch('data/public/control-center.json')
    .then(response => {
      if (!response.ok) throw new Error('HTTP ' + response.status);
      return response.json();
    })
    .then(data => {
      renderMetrics(data);
      renderFeed(data.verification_feed);
      statusLine.textContent = 'Candidate public snapshot updated ' + data.updated_at;
      const render = () => {
        const filtered = data.workstreams.filter(item =>
          (!priorityFilter.value || item.priority === priorityFilter.value) &&
          (!stateFilter.value || item.status === stateFilter.value) &&
          (!areaFilter.value || item.area === areaFilter.value)
        );
        root.replaceChildren(...filtered.map(renderCard));
        count.textContent = filtered.length + ' of ' + data.workstreams.length + ' research tracks';
      };
      [priorityFilter, stateFilter, areaFilter].forEach(input => input.addEventListener('change', render));
      render();
    })
    .catch(() => {
      statusLine.textContent += ' / Saved overview shown because the snapshot could not be loaded.';
    });
})();
