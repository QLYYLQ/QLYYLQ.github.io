/* Sensor Watch. No time series is inferred for steps or power. The elapsed
   time control scales only the one-minute duty ratio in case-watch.json. */
(() => {
  'use strict';
  const demo = document.getElementById('watch-demo');
  if (!demo) return;
  const get = selector => demo.querySelector(selector);
  const toggle = get('#watch-switch');
  const play = get('#watch-play');
  const slider = get('#watch-time');
  const model = get('#watch-model');
  const elapsed = get('#watch-elapsed');
  const announcement = get('.watch-announcement');
  const controls = [...demo.querySelectorAll('[data-program]')];
  const seconds = Number(slider.max);
  const speed = 10;
  // Published C4.metrics.duty_pct, copied at full precision for offline use.
  const duty = { Neon: 3.8649, reference: 0.928 };
  const rows = controls.map(button => ({
    button, name: button.firstElementChild.textContent,
    ratio: duty[button.dataset.program] / 100,
    value: button.querySelector('b')
  }));
  const maxAwake = 2.5; // seconds, same scale as the chart in 01 / POWER
  const digits = get('#watch-digits');
  const segments = [
    'M4 3 7 0H35L38 3 34 7H8Z',
    'M39 5 42 8V28L38 32 35 29V9Z',
    'M38 35 42 39V59L39 62 35 58V38Z',
    'M4 64 8 60H34L38 64 35 67H7Z',
    'M4 35 7 38V58L3 62 0 59V39Z',
    'M3 5 7 9V29L4 32 0 28V8Z',
    'M5 33.5 9 30H33L37 33.5 33 37H9Z'
  ];
  const masks = [0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f];
  function svgNode(tag, attrs) {
    const el = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
    digits.appendChild(el);
    return el;
  }
  const cells = [0, 66, 122].map(x => segments.map(d => svgNode('path', { d, transform: 'translate(' + x + ' 0)' })));
  svgNode('circle', { cx: 53, cy: 62, r: 5 });
  let shown = '';
  function display(value) {
    const str = value.replace('.', '');
    if (shown === str) return;
    cells.forEach((cell, i) => {
      if (str[i] === shown[i]) return;
      cell.forEach((segment, bit) => {
        segment.setAttribute('opacity', masks[str[i]] & (1 << bit) ? '1' : '.055');
      });
    });
    shown = str;
  }

  let selected = 0;
  let time = seconds;
  let playing = false;
  let frame = 0;
  let start = 0;
  let played = false;
  function draw(t) {
    time = Math.max(0, Math.min(seconds, Math.round(t * 10) / 10));
    slider.value = time;
    slider.setAttribute('aria-valuetext', time.toFixed(1) + ' 秒');
    slider.style.setProperty('--seek', time * 100 / seconds + '%');
    elapsed.textContent = time.toFixed(1) + ' / ' + seconds + ' s';
    rows.forEach(({ button, ratio, value }, i) => {
      const duration = time * ratio;
      const label = duration.toFixed(2);
      if (i === selected) display(label);
      value.textContent = label + ' 秒';
      button.style.setProperty('--awake', duration * 100 / maxAwake + '%');
    });
  }
  function notify() {
    const row = rows[selected];
    announcement.textContent = row.name + '，' + time.toFixed(1) + ' 秒内累计工作约 ' + row.value.textContent;
  }
  function updatePlay() {
    const action = playing ? '暂停' : time === seconds ? (played ? '重播' : '回放') : time ? '继续' : '播放';
    play.querySelector('b').textContent = action;
    play.querySelector('path').setAttribute('d', playing ? 'M3 2H7V14H3ZM9 2H13V14H9Z' : 'M3 2 14 8 3 14Z');
    play.setAttribute('aria-label', action + '计步表演示');
  }
  function select(index) {
    selected = index;
    model.textContent = rows[selected].name;
    rows.forEach(({ button }, i) => button.setAttribute('aria-pressed', String(i === selected)));
    toggle.setAttribute('aria-label', '切换到' + rows[1 - selected].name);
    draw(time);
    notify();
  }
  function stop() {
    playing = false;
    cancelAnimationFrame(frame);
    updatePlay();
    notify();
  }
  function tick(now) {
    if (!playing) return;
    const t = (now - start) * speed / 1000;
    if (t >= seconds) {
      draw(seconds);
      stop();
      return;
    }
    // Keep tenths in lockstep with the slider, including on high-refresh screens.
    const next = Math.floor(t * 10) / 10;
    if (next > time) draw(next);
    frame = requestAnimationFrame(tick);
  }
  play.addEventListener('click', () => {
    if (playing) return stop();
    if (time >= seconds) draw(0);
    playing = true;
    played = true;
    start = performance.now() - time * 1000 / speed;
    updatePlay();
    frame = requestAnimationFrame(tick);
  });
  toggle.addEventListener('click', () => select(1 - selected));
  rows.forEach(({ button }, i) => button.addEventListener('click', () => select(i)));
  get('#watch-reset').addEventListener('click', () => {
    draw(0);
    stop();
  });
  slider.addEventListener('pointerdown', () => { if (playing) stop(); });
  slider.addEventListener('input', () => {
    draw(Number(slider.value));
    stop();
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden && playing) stop(); });
  select(0);
  get('.watch-console').hidden = false;
  get('figcaption').hidden = false;
  get('.watch-still').hidden = true;
})();
