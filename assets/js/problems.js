(() => {
  function openLinkedProblem() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target?.matches('details.problem-card')) return;
    target.open = true;
    target.scrollIntoView({ block: 'start' });
  }
  openLinkedProblem();
  window.addEventListener('hashchange', openLinkedProblem);
})();
