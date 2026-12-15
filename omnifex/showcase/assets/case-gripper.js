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
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const source = get('pose-source');
  const originalCaption = source.textContent;
  const difference = get('gap-difference').querySelector('b');
  let current = 0, requested = 0, revision = 0;
  let drag = null, scene = null;
  let playback = 'ready', clock = 0, started, animation, manualFrame;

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
    cancelAnimationFrame(animation);
    if (state === playback) return;
    playback = state;
    demo.querySelector('span').textContent = {
      ready: '自动演示', playing: '暂停', paused: '继续', done: '重放'
    }[state];
    demo.querySelector('path').setAttribute('d', state === 'playing'
      ? 'M3 2h4v12H3z M9 2h4v12H9z' : 'M3 1 15 8 3 15Z');
    motion.classList.toggle('playing', state === 'playing');
  }

  function show(i, images) {
    const original = Number.isInteger(i);
    const solved = scene?.render(i);
    const n = original ? gap.neon[i] : solved.neon;
    const r = original ? gap.ref[i] : solved.ref;
    const position = original ? '原判 ' + (i+1) + ' / 11' : '演示 ' + Math.round(i*10) + '%';
    const value = position + '，Neon ' + n.toFixed(2) + ' 毫米，参考解 ' + r.toFixed(2) + ' 毫米';
    current = i;
    motion.classList.toggle('opened', i === last);
    jaws.forEach((jaw, k) => {
      const tag = jaw.dataset.gripper;
      const index = Math.min(last-1, Math.floor(i));
      const edge = tips[tag][index];
      const [left,right,y] = edge.map((x,j) => x+(tips[tag][index+1][j]-x)*(i-index));
      jaw.style.setProperty('--left-tip', left / 8 + '%');
      jaw.style.setProperty('--right-tip', right / 8 + '%');
      jaw.style.setProperty('--tip-y', y / 7.2 + '%');
      jaw.setAttribute('aria-valuenow', i.toFixed(3));
      jaw.setAttribute('aria-valuetext', value);
      if (original) {
        const path = images ? images[k].src : 'assets/img/cases/gripper-' + tag + '-' + i + '.webp';
        get(tag+'-view').src = path;
      }
      get(tag + '-gap').textContent = (k ? r : n).toFixed(2) + ' mm';
    });
    get('position').textContent = position;
    difference.textContent = (r - n).toFixed(2) + ' mm';
    slider.setAttribute('aria-valuetext', value);
  }

  function display(position) {
    const rounded = Math.round(position);
    const i = !scene || Math.abs(position-rounded) < 1e-8 ? rounded : position;
    const token = ++revision;
    requested = i;
    slider.value = i;
    if (scene) return show(i);
    // With WebGL disabled, keep both original STEP renders in lockstep.
    load(i).then(images => {
      if (token === revision) show(i, images);
    }).catch(() => {
      if (token !== revision) return;
      setPlayback('ready');
      requested = current;
      slider.value = current;
      get('position').textContent = '加载失败';
      get('pose-status').textContent = '图像未能加载，请再试一次。';
    });
  }

  // One shared, time-based playhead, including a brief hold at full opening.
  // Motion speed here is illustrative, not an actuator specification.
  function tick(now) {
    if (started === undefined) started = now - clock;
    clock = now - started;
    const duration = reduced.matches ? 4200 : 2150;
    const travel = Math.max(0, Math.min(clock, duration, 2*duration+850-clock));
    const value = travel <= 0 ? 0 : last*(1-Math.cos(Math.PI*travel/duration))/2;
    const next = scene ? value : Math.round(value);
    if (requested !== next) display(next);
    if (clock >= 2*duration+850) {
      setPlayback('done');
      get('pose-status').textContent = '演示结束，两副夹爪都已合拢。';
    } else animation = requestAnimationFrame(tick);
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
    cancelAnimationFrame(manualFrame);
    if (playback !== 'paused') {
      clock = Math.acos(1-2*current/last) / Math.PI * (reduced.matches ? 4200 : 2150);
    }
    started = undefined;
    get('pose-status').textContent = '';
    setPlayback('playing');
    animation = requestAnimationFrame(tick);
  }

  function manual(i) {
    ++revision;
    setPlayback('ready');
    requested = Math.max(0, Math.min(last, i));
    cancelAnimationFrame(manualFrame);
    manualFrame = requestAnimationFrame(() => display(requested));
  }

  function dragTo(event) {
    if (!drag || event.pointerId !== drag.id) return;
    const delta = (event.clientX - drag.x) * 800 / drag.width;
    if (drag.side === null) {
      if (Math.abs(delta) < 3) return;
      drag.side = delta > 0 ? 1 : 0;
    }
    const {side, edges, start} = drag;
    const j = Math.min(last-1, Math.floor(start));
    const target = edges[j][side] + (edges[j+1][side]-edges[j][side])*(start-j) + delta;
    const sign = side ? 1 : -1;
    let i = 0;
    while (i < last-1 && sign*(target-edges[i+1][side]) > 0) i++;
    const position = i + (target-edges[i][side]) / (edges[i+1][side]-edges[i][side]);
    manual(scene ? position : Math.round(position));
  }

  function stopDrag(event) {
    if (!drag || event.pointerId !== drag.id) return;
    drag = null;
    motion.classList.remove('dragging');
  }

  function step(event) {
    const lower = Math.ceil(requested)-1, higher = Math.floor(requested)+1;
    const keys = {ArrowLeft:lower, ArrowDown:lower, ArrowRight:higher, ArrowUp:higher, Home:0, End:last};
    if (Object.hasOwn(keys, event.key)) {
      event.preventDefault();
      manual(keys[event.key]);
    }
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
        (edges[Math.round(current)][0] + edges[Math.round(current)][1]) / 2;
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
    jaw.addEventListener('keydown', step);
  });
  slider.addEventListener('keydown', step);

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
    }, {rootMargin:'-60px 0px 0px'}).observe(motion.querySelector('.pair'));
  }
  for (let i = 0; i <= last; i++) get('pose-steps').append(new Option('', String(i)));
  motion.querySelector('.motion-head').hidden = false;
  get('controls').hidden = false;
  display(0);
  function fallback() {
    scene = null;
    motion.classList.remove('live');
    slider.step = '1';
    source.textContent = originalCaption;
    display(Math.round(current));
    for (let i = 1; i <= last; i++) load(i);
  }

  if (!window.createGripperScene || location.protocol === 'file:') return fallback();
  window.createGripperScene(jaws, gap, fallback).then(viewer => {
    if (!viewer) return fallback();
    scene = viewer;
    slider.step = 'any';
    motion.classList.add('live');
    source.textContent = '滑轨上的 11 个刻度是原判位置。刻度之间按四连杆的几何关系实时计算，未另做碰撞检查。';
    display(requested);
  }).catch(fallback);
})();
