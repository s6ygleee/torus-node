(() => {
  const canvas = document.querySelector('#torus-canvas');
  if (!canvas) return;
  const context = canvas.getContext('2d');
  const controls = {
    major: document.querySelector('#major-radius'),
    minor: document.querySelector('#minor-radius'),
    alpha: document.querySelector('#view-alpha'),
    beta: document.querySelector('#view-beta'),
  };
  const output = document.querySelector('#torus-values');

  const rotate = (point, alpha, beta) => {
    const [x, y, z] = point;
    const x1 = x * Math.cos(alpha) - y * Math.sin(alpha);
    const y1 = x * Math.sin(alpha) + y * Math.cos(alpha);
    return [
      x1,
      y1 * Math.cos(beta) - z * Math.sin(beta),
      y1 * Math.sin(beta) + z * Math.cos(beta),
    ];
  };

  const point = (u, v, major, minor) => [
    (major + minor * Math.cos(v)) * Math.cos(u),
    (major + minor * Math.cos(v)) * Math.sin(u),
    minor * Math.sin(v),
  ];

  const drawCurve = (points, color, width, scale, cx, cy) => {
    context.beginPath();
    points.forEach((value, index) => {
      const x = cx + value[0] * scale;
      const y = cy - value[2] * scale;
      if (index === 0) context.moveTo(x, y);
      else context.lineTo(x, y);
    });
    context.strokeStyle = color;
    context.lineWidth = width;
    context.stroke();
  };

  const draw = () => {
    const major = Number(controls.major.value);
    const minor = Math.min(Number(controls.minor.value), major * 0.95);
    const alpha = Number(controls.alpha.value) * Math.PI / 180;
    const beta = Number(controls.beta.value) * Math.PI / 180;
    const ratio = window.devicePixelRatio || 1;
    const box = canvas.getBoundingClientRect();
    canvas.width = Math.max(320, Math.round(box.width * ratio));
    canvas.height = Math.round(430 * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const width = canvas.width / ratio;
    const height = canvas.height / ratio;
    context.clearRect(0, 0, width, height);
    context.fillStyle = '#07111f';
    context.fillRect(0, 0, width, height);

    const transform = value => rotate(value, alpha, beta);
    const scale = Math.min(width, height) * 0.38 / (major + minor);
    const cx = width / 2;
    const cy = height / 2;

    for (let i = 0; i < 16; i += 1) {
      const v = i * Math.PI * 2 / 16;
      const curve = [];
      for (let j = 0; j <= 96; j += 1) {
        const u = j * Math.PI * 2 / 96;
        curve.push(transform(point(u, v, major, minor)));
      }
      drawCurve(curve, 'rgba(105,212,208,.46)', 1, scale, cx, cy);
    }
    for (let i = 0; i < 12; i += 1) {
      const u = i * Math.PI * 2 / 12;
      const curve = [];
      for (let j = 0; j <= 64; j += 1) {
        const v = j * Math.PI * 2 / 64;
        curve.push(transform(point(u, v, major, minor)));
      }
      drawCurve(curve, 'rgba(217,187,115,.62)', 1.2, scale, cx, cy);
    }

    const selected = transform(point(alpha, beta, major, minor));
    context.beginPath();
    context.arc(cx + selected[0] * scale, cy - selected[2] * scale, 5, 0, Math.PI * 2);
    context.fillStyle = '#eef5ff';
    context.fill();
    output.textContent = `R=${major.toFixed(2)}, r=${minor.toFixed(2)}, view=α ${controls.alpha.value}°, β ${controls.beta.value}°. Parametrization: ((R+r cos v) cos u, (R+r cos v) sin u, r sin v).`;
  };

  Object.values(controls).forEach(control => control.addEventListener('input', draw));
  window.addEventListener('resize', draw);
  draw();
})();
