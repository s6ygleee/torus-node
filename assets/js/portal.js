(() => {
  const roots = document.querySelectorAll('[data-catalog]');
  roots.forEach((root, index) => {
  const source = root.dataset.source;
  const type = root.dataset.catalog;
  // The page's snapshot line belongs to its last (primary) catalog.
  const status = index === roots.length - 1 ? document.querySelector('[data-catalog-status]') : null;

  const element = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  const addLink = (parent, href, label) => {
    const link = element('a', '', label);
    link.href = href;
    parent.append(link);
  };

  const projectCard = item => {
    const card = element('article', 'card catalog-card');
    card.append(element('span', 'kicker', item.id), element('h2', '', item.title));
    const meta = element('p', 'catalog-meta', `${item.area} · ${item.status} · ${item.relation_to_core}`);
    card.append(meta, element('p', '', item.public_summary));
    const axes = element('p', 'catalog-axes', `claim: ${item.claim_status} · formal: ${item.formal_status} · review: ${item.independent_review} · empirical: ${item.empirical_status}`);
    card.append(axes);
    const limits = element('ul');
    item.limitations.forEach(value => limits.append(element('li', '', value)));
    card.append(element('h3', '', 'Known limits'), limits);
    card.id = item.id;
    addLink(card, 'challenges.html?project=' + encodeURIComponent(item.id), 'Find challenges for ' + item.id);
    return card;
  };

  const challengeCard = item => {
    const card = element('article', 'card catalog-card');
    card.append(element('span', 'kicker', `${item.id} · ${item.difficulty}`), element('h2', '', item.title));
    card.append(element('p', 'catalog-meta', `${item.project_id} · ${item.type} · ${item.status}`));
    card.append(element('p', '', item.public_summary));
    card.id = item.id;
    card.append(element('h3', '', 'Problem'), element('p', '', item.precise_problem));
    card.append(element('h3', '', 'Prerequisites'), element('p', '', item.prerequisites.join(', ')));
    card.append(element('h3', '', 'Success or counterexample criterion'));
    const criteria = element('ul');
    item.success_criteria.forEach(value => criteria.append(element('li', '', value)));
    card.append(criteria);
    card.append(element('h3', '', 'Materials and reproduction environment'));
    const resources = element('ul', 'challenge-resources');
    item.resources.forEach(resource => {
      const row = element('li');
      const target = new URL(resource, document.URL);
      if (target.protocol === 'https:' || target.protocol === 'http:') {
        addLink(row, resource, resource);
      } else {
        row.textContent = resource;
      }
      resources.append(row);
    });
    card.append(resources, element('h3', '', 'Recording an unsuccessful attempt'),
      element('p', '', item.failure_record),
      element('p', 'catalog-meta', 'Verification status: ' + item.verification_status.replaceAll('_', ' ')));

    const action = element('p', 'actions');
    const join = new URL(item.submission);
    join.searchParams.set('template', 'challenge-participation.yml');
    join.searchParams.set('challenge', item.id);
    join.searchParams.set('title', '[' + item.id + '] ' + item.title);
    addLink(action, join.href, 'Ask a question or join this challenge');
    const submit = new URL(item.submission);
    submit.searchParams.set('title', '[' + item.id + '] ' + item.title);
    addLink(action, submit.href, 'Submit evidence on GitHub');
    if (item.tracking_issue) addLink(action, item.tracking_issue, 'Discussion and progress: issue #' + item.tracking_issue.split('/').pop());
    card.append(action);
    return card;
  };

  const roadmapCard = item => {
    const card = element('article', 'card catalog-card');
    card.append(element('span', 'kicker', item.id), element('h2', '', item.title));
    card.append(element('p', 'catalog-meta', `${item.status} · target ${item.target_date}`));
    card.append(element('p', '', item.public_summary));
    return card;
  };

  const graphView = data => {
    const wrapper = element('div', 'knowledge-list');
    data.nodes.forEach(item => {
      const card = element('article', 'card catalog-card');
      card.id = item.id;
      card.append(element('span', 'kicker', `${item.id} · ${item.kind}`), element('h2', '', item.title));
      card.append(element('p', 'catalog-meta', item.status), element('p', '', item.public_summary));
      addLink(card, item.source, 'View source for ' + item.id);
      const related = data.edges.filter(edge => edge.from === item.id || edge.to === item.id);
      if (related.length) {
        card.append(element('h3', '', 'Public relations'));
        const list = element('ul');
        related.forEach(edge => list.append(element('li', '', `${edge.from} — ${edge.relation} → ${edge.to}`)));
        card.append(list);
      }
      wrapper.append(card);
    });
    return wrapper;
  };

  const snapshot = Array.from(root.childNodes || []);
  const snapshotDate = status?.textContent || '';
  fetch(source)
    .then(response => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then(data => {
      root.replaceChildren();
      if (type === 'projects') data.items.forEach(item => root.append(projectCard(item)));
      if (type === 'challenges') {
        const project = new URL(document.URL).searchParams.get('project');
        const items = project ? data.items.filter(item => item.project_id === project) : data.items;
        if (project) {
          const navigation = element('p', 'actions');
          addLink(navigation, 'challenges.html', 'Show all challenges');
          root.append(navigation);
        }
        if (!items.length) root.append(element('p', '', 'No public challenges match this selection.'));
        items.forEach(item => root.append(challengeCard(item)));
      }
      if (type === 'roadmap') data.milestones.forEach(item => root.append(roadmapCard(item)));
      if (type === 'knowledge') {
        const label = element('label', '', 'Search public knowledge by ID, title or term ');
        const input = element('input');
        input.type = 'search';
        label.append(input);
        const count = element('p', 'catalog-meta');
        count.setAttribute('role', 'status');
        const results = element('div');
        const filter = () => {
          const query = input.value.trim().toLowerCase();
          const nodes = data.nodes.filter(node =>
            [node.id, node.title, node.kind, node.status, node.public_summary]
              .some(value => value.toLowerCase().includes(query))
          );
          count.textContent = nodes.length + ' of ' + data.nodes.length + ' public entries';
          results.replaceChildren(graphView({ nodes, edges: data.edges }));
        };
        input.addEventListener('input', filter);
        document.querySelector('.relation-map')?.addEventListener('click', event => {
          const anchor = event.target.closest('a[href^="#"]');
          if (anchor && !document.getElementById(anchor.hash.slice(1))) {
            input.value = '';
            filter();
          }
        });
        root.append(label, count, results);
        filter();
      }
      if (status) status.textContent = `Approved snapshot updated ${data.updated_at}`;
    })
    .catch(() => {
      root.replaceChildren(...snapshot);
      if (status) status.textContent = snapshotDate + ' ? Showing the saved catalog.';
    });
  });
})();
