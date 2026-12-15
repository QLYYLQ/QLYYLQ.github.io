(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const motion = get('motion');
  const slider = get('pose');
  const demo = get('demo');
  const last = Number(slider.max);
  // C2 pad-centre distances in mm, in the same order as case-gripper.json.
  const gap = {
    neon: [2, 6.924, 12.853, 20.391, 28.224, 37.33, 46.919, 56.084, 66.062, 75.285, 85.022],
    ref: [4, 10.392, 18.284, 26.617, 34.073, 41.772, 50.983, 60.332, 68.35, 76.273, 85.258]
  };
  // Outer edges of the coloured fingertips in each 800 × 720 frame.
  // [left x, right x, y] is only for picking and placing the drag hints.
  // Readouts always use the CAD dimensions above.
  const tips = {
    neon: [[324,477,116],[315,487,113],[303,497,111],[288,512,108],[272,527,105],
           [254,545,104],[234,566,105],[214,586,107],[193,608,112],[173,629,117],[153,650,126]],
    ref:  [[287,486,168],[273,499,160],[256,515,150],[239,532,140],[222,547,132],
           [205,565,126],[185,585,118],[164,607,112],[145,628,109],[127,648,106],[106,671,104]]
  };
  const jaws = Array.from(motion.querySelectorAll('.jaw'));
  const cache = new Map();
  let current = 0;
  let requested = 0;
  let drag = null;
  let playback = 'ready';
  let direction = 1;
  let timer;
  let revision = 0;

  function load(i) {
    if (!cache.has(i)) {
      const pair = Promise.all(jaws.map(async jaw => {
        const img = new Image();
        img.src = 'assets/img/cases/gripper-' + jaw.dataset.gripper + '-' + i + '.webp';
        await img.decode();
        return img;
      }));
      cache.set(i, pair);
      pair.catch(() => cache.delete(i));
    }
    return cache.get(i);
  }

  function setPlayback(state) {
    clearTimeout(timer);
    playback = state;
    demo.querySelector('span').textContent = {
      ready: '自动演示', playing: '暂停', paused: '继续', done: '重放'
    }[state];
    demo.querySelector('path').setAttribute('d', state === 'playing'
      ? 'M3 2h4v12H3z M9 2h4v12H9z' : 'M3 1 15 8 3 15Z');
    motion.classList.toggle('playing', state === 'playing');
  }

  async function display(i) {
    const token = ++revision;
    requested = i;
    slider.value = i;
    try {
      const images = await load(i);
      if (token !== revision) return;
      current = i;
      motion.classList.toggle('opened', i === last);
      // Commit both original frames and their measurements together.
      const position = '位置 ' + (i + 1) + ' / 11';
      const value = position + '，Neon ' + gap.neon[i].toFixed(2) +
        ' 毫米，参考解 ' + gap.ref[i].toFixed(2) + ' 毫米';
      jaws.forEach((jaw, k) => {
        const tag = jaw.dataset.gripper;
        const [left, right, y] = tips[tag][i];
        jaw.style.setProperty('--left-tip', left / 8 + '%');
        jaw.style.setProperty('--right-tip', right / 8 + '%');
        jaw.style.setProperty('--tip-y', y / 7.2 + '%');
        jaw.setAttribute('aria-valuenow', i);
        jaw.setAttribute('aria-valuetext', value);
        get(tag + '-view').src = images[k].src;
        get(tag + '-gap').textContent = gap[tag][i].toFixed(2) + ' mm';
      });
      get('position').textContent = position;
      get('gap-difference').querySelector('b').textContent = (gap.ref[i] - gap.neon[i]).toFixed(2) + ' mm';
      slider.setAttribute('aria-valuetext', value);
      if (playback === 'playing') advance();
    } catch {
      if (token !== revision) return;
      setPlayback('ready');
      requested = current;
      slider.value = current;
      get('position').textContent = '加载失败';
      get('pose-status').textContent = '图像未能加载，请再试一次。';
    }
  }

  // One outward and return stroke. Never scale or blend the rendered parts.
  function advance() {
    if (current === last) direction = -1;
    if (current === 0 && direction < 0) {
      setPlayback('done');
      get('pose-status').textContent = '演示结束，两副夹爪都已合拢。';
      return;
    }
    const step = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 480 : 200;
    timer = setTimeout(() => display(current + direction), current === last ? 950 : step);
  }

  function pause() {
    if (playback !== 'playing') return;
    setPlayback('paused');
    ++revision;
    requested = current;
    slider.value = current;
  }

  function toggle() {
    if (playback === 'playing') return pause();
    if (playback !== 'paused') direction = 1;
    get('pose-status').textContent = '';
    setPlayback('playing');
    display(current);
  }

  function manual(i) {
    setPlayback('ready');
    display(Math.max(0, Math.min(last, i)));
  }

  function dragTo(event) {
    if (!drag || event.pointerId !== drag.id) return;
    const delta = (event.clientX - drag.x) * 800 / drag.width;
    if (drag.side === null) {
      if (Math.abs(delta) < 3) return;
      drag.side = delta > 0 ? 1 : 0;
    }
    const {side, edges, start} = drag;
    const target = edges[start][side] + delta;
    let closest = 0;
    for (let i = 1; i <= last; i++) {
      if (Math.abs(edges[i][side] - target) < Math.abs(edges[closest][side] - target)) closest = i;
    }
    if (closest !== requested) manual(closest);
  }

  function stopDrag(event) {
    if (!drag || event.pointerId !== drag.id) return;
    drag = null;
    motion.classList.remove('dragging');
  }

  jaws.forEach(jaw => {
    const tag = jaw.dataset.gripper;
    jaw.tabIndex = 0;
    jaw.setAttribute('role', 'slider');
    jaw.setAttribute('aria-label', tag === 'neon' ? 'Neon 圆底座夹爪' : '参考解矩形底座夹爪');
    jaw.setAttribute('aria-describedby', 'pose-keys');
    jaw.setAttribute('aria-valuemin', '0');
    jaw.setAttribute('aria-valuemax', last);
    jaw.setAttribute('aria-valuenow', 0);
    jaw.addEventListener('pointerdown', event => {
      if (drag || !event.isPrimary || event.button !== 0) return;
      pause();
      const rect = jaw.getBoundingClientRect();
      const edges = tips[tag];
      const offset = (event.clientX - rect.left) * 800 / rect.width -
        (edges[current][0] + edges[current][1]) / 2;
      // A pull from the seam of a closed pair can open it either way.
      const side = current === 0 && Math.abs(offset) < 36 ? null : Number(offset >= 0);
      drag = {id:event.pointerId, edges, side, x:event.clientX, width:rect.width, start:current};
      jaw.setPointerCapture(event.pointerId);
      motion.classList.add('dragging');
    });
    jaw.addEventListener('pointermove', dragTo);
    jaw.addEventListener('pointerup', stopDrag);
    jaw.addEventListener('pointercancel', stopDrag);
    jaw.addEventListener('lostpointercapture', stopDrag);
    jaw.addEventListener('keydown', event => {
      const keys = {ArrowLeft: requested-1, ArrowDown: requested-1,
        ArrowRight: requested+1, ArrowUp: requested+1, Home:0, End:last};
      if (Object.hasOwn(keys, event.key)) {
        event.preventDefault();
        manual(keys[event.key]);
      }
    });
  });

  motion.addEventListener('keydown', event => {
    if (event.key === 'Escape') pause();
    if (event.code === 'Space' && (event.target === slider || jaws.includes(event.target))) {
      event.preventDefault();
      if (!event.repeat) toggle();
    }
  });
  slider.addEventListener('pointerdown', pause);
  slider.addEventListener('input', () => manual(Number(slider.value)));
  motion.querySelectorAll('[data-pose]').forEach(button => {
    button.addEventListener('click', () => manual(Number(button.dataset.pose)));
  });
  demo.addEventListener('click', toggle);
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) pause();
    }).observe(motion);
  }
  for (let i = 0; i <= last; i++) get('pose-steps').append(new Option('', String(i)));
  motion.querySelector('.motion-head').hidden = false;
  get('controls').hidden = false;
  display(0);
  // 22 small WebP frames, about 0.5 MB in total. Warm the pair cache for drag.
  for (let i = 1; i <= last; i++) load(i);
})();
