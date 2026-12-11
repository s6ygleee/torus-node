(() => {
  // Zoom and pan for diagrams marked with data-zoom: buttons, Ctrl/Cmd + wheel (and trackpad
  // pinch), two-finger pinch on touch screens, and drag to move once zoomed in.
  const MAX = 6;
  document.querySelectorAll('svg[data-zoom]').forEach(svg => {
    const host = svg.parentElement;
    host.classList.add('zoom-host');
    const bar = document.createElement('div');
    bar.className = 'zoom-bar';
    bar.innerHTML = '<button type="button" data-z="in" aria-label="Zoom in">+</button><button type="button" data-z="out" aria-label="Zoom out">−</button><button type="button" data-z="reset" aria-label="Reset zoom">Reset</button><span>Ctrl + scroll or pinch to zoom · drag to move</span>';
    host.prepend(bar);

    let base = null, vb = null, written = null;
    const read = () => svg.getAttribute('viewBox').split(/[\s,]+/).map(Number);
    const write = () => { written = vb.join(' '); svg.setAttribute('viewBox', written); svg.classList.toggle('zoomed', vb[2] < base[2] - 0.5); };
    const ensure = () => { if (!base) { base = read(); vb = base.slice(); } };
    // Only a viewBox set by the diagram itself (not by zooming) defines a new full view.
    new MutationObserver(() => { if (svg.getAttribute('viewBox') !== written) { base = read(); vb = base.slice(); svg.classList.remove('zoomed'); } }).observe(svg, { attributes: true, attributeFilter: ['viewBox'] });

    const clamp = () => {
      vb[2] = Math.min(base[2], Math.max(base[2] / MAX, vb[2]));
      vb[3] = vb[2] * base[3] / base[2];
      vb[0] = Math.min(base[0] + base[2] - vb[2], Math.max(base[0], vb[0]));
      vb[1] = Math.min(base[1] + base[3] - vb[3], Math.max(base[1], vb[1]));
    };
    const toSvg = (clientX, clientY) => {
      const r = svg.getBoundingClientRect();
      return [vb[0] + (clientX - r.left) / r.width * vb[2], vb[1] + (clientY - r.top) / r.height * vb[3]];
    };
    const zoom = (factor, cx, cy) => {
      ensure();
      if (cx === undefined) { cx = vb[0] + vb[2] / 2; cy = vb[1] + vb[3] / 2; }
      const w = vb[2] / factor, h = vb[3] / factor;
      vb = [cx - (cx - vb[0]) * (w / vb[2]), cy - (cy - vb[1]) * (h / vb[3]), w, h];
      clamp(); write();
    };
    bar.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      ensure();
      if (b.dataset.z === 'in') zoom(1.4);
      else if (b.dataset.z === 'out') zoom(1 / 1.4);
      else { vb = base.slice(); write(); }
    });
    svg.addEventListener('wheel', e => {
      if (!(e.ctrlKey || e.metaKey)) return; // plain scrolling keeps scrolling the page
      e.preventDefault();
      ensure();
      const [x, y] = toSvg(e.clientX, e.clientY);
      zoom(Math.exp(-e.deltaY * 0.0025), x, y);
    }, { passive: false });

    const pts = new Map();
    let drag = null, moved = false, pinch = null;
    svg.addEventListener('pointerdown', e => {
      ensure();
      pts.set(e.pointerId, [e.clientX, e.clientY]);
      moved = false;
      if (pts.size === 2) {
        const [a, b] = [...pts.values()];
        pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]), w: vb[2] };
      } else if (svg.classList.contains('zoomed')) {
        drag = { x: e.clientX, y: e.clientY, vb: vb.slice() };
      }
    });
    svg.addEventListener('pointermove', e => {
      if (!pts.has(e.pointerId)) return;
      pts.set(e.pointerId, [e.clientX, e.clientY]);
      if (pinch && pts.size === 2) {
        const [a, b] = [...pts.values()];
        const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        const [cx, cy] = toSvg((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
        zoom(vb[2] / (pinch.w * pinch.d / d), cx, cy);
        moved = true;
      } else if (drag) {
        const r = svg.getBoundingClientRect();
        const dx = (e.clientX - drag.x) / r.width * drag.vb[2], dy = (e.clientY - drag.y) / r.height * drag.vb[3];
        if (Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y) > 4) { moved = true; svg.setPointerCapture(e.pointerId); }
        vb = [drag.vb[0] - dx, drag.vb[1] - dy, drag.vb[2], drag.vb[3]];
        clamp(); write();
      }
    });
    const end = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; if (!pts.size) drag = null; };
    svg.addEventListener('pointerup', end);
    svg.addEventListener('pointercancel', end);
    // A drag must not count as a click on a box.
    svg.addEventListener('click', e => { if (moved) { e.stopPropagation(); e.preventDefault(); moved = false; } }, true);
  });
})();
