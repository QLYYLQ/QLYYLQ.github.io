/* Native controls for the Showcase plates. The static pair remains if data is unavailable. */
(() => {
  'use strict';
  if (typeof boards === 'undefined' || typeof gliderBoard === 'undefined') return;
  const {draw, views, lanes, pairs, doubled} = gliderBoard;
  const get = id => document.getElementById(id);
  const panels = ['astra','opus'].map(id => ({
    id, canvas: get(id).querySelector('canvas'),
    label: get(id).querySelector('.panel-label span'),
    value: get(id).querySelector('.board-value')
  }));
  const captions = {
    bus: ['沿 G5 两侧排出 9 条和 12 条新主干', '15 路像素信号未接通'],
    fpga: ['每路用两个过孔连接背面主干', 'B6、B7、DE 各有两条背面路径'],
    hdmi: ['四对均走正面，每对正负线等长', 'D2 负线在 D9 与 J4 之间未接通'],
    all: ['像素信号、差分对和地线均已接通', '15 路像素信号、1 根差分线和 1 处地线未连']
  };
  const state = {};
  let queued = false;
  function redraw() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      for (const p of panels) p.scale = draw(p.canvas, p.id, state);
    });
  }
  function zoom(value) {
    state.zoom = Math.max(1, Math.min(8, value));
    if (state.zoom === 1) state.dx = state.dy = 0;
    get('viewer').classList.toggle('magnified', state.zoom > 1);
    get('reset').textContent = state.zoom.toFixed(1)+'×';
    get('out').disabled = state.zoom <= 1;
    get('in').disabled = state.zoom >= 8;
    redraw();
  }
  function update() {
    const {mode, net, layer, gaps} = state;
    if (location.protocol.startsWith('http')) {
      const url = new URL(location.href);
      if (net) url.searchParams.set('net', net);
      else url.searchParams.delete('net');
      if (mode === 'bus' || (mode === 'hdmi' && net)) url.searchParams.delete('view');
      else url.searchParams.set('view', mode);
      if (url.href !== location.href) history.replaceState(null, '', url);
    }
    const hdmi = mode === 'hdmi';
    const choices = hdmi ? pairs : lanes;
    const missing = (b,n) => Boolean(b.gaps[hdmi ? n+'N' : n]);
    document.querySelectorAll('[data-mode]').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === mode));
    get('nets').querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.net === net));
    get('gaps').checked = gaps;
    get('layer').value = String(layer);
    for (const [i,p] of panels.entries()) {
      const b = boards[p.id], n = choices.filter(k => !missing(b,k)).length;
      p.label.textContent = mode === 'all' ? Object.keys(b.gaps).length+' 处未连' :
        n+' / '+choices.length+(hdmi ? ' 对接通' : ' 路接通');
      let info = captions[mode][i];
      if (net && hdmi) {
        info = net+' · P '+b.stats[net+'P'][0].toFixed(3)+' / N '+b.stats[net+'N'][0].toFixed(3)+' mm · '+
          (missing(b,net) ? 'N 线未通' : '已接通');
      } else if (net) {
        const data = b.stats[net];
        info = 'DPI_'+net+' · '+(data ?
          data[0].toFixed(3)+' mm · '+data[2]+' 段 · '+data[1]+' 个过孔' : '未接通，只有焊盘');
      }
      p.value.textContent = info;
    }
    let hint = '点选信号，两图同步高亮。红点表示 Opus 未接通，黑线为 G5。拖动任意一图可同步平移。';
    if (hdmi) hint = '点选差分对，黑色显示负线。红点表示 Opus 未接通。长度只统计现有铜线。';
    if (mode === 'all') hint = '按两份交卷的板图坐标对齐。勾选「未连线」可标出所有断点。';
    if (net && !hdmi) hint = '按整网累加走线长度，不含过孔的垂直长度。再点一次信号可恢复全部走线。';
    if (net === 'G5') hint = '两份交卷都保留了起点已有的 G5 背面主干，分别补上电阻端的连接。';
    if (doubled.includes(net)) hint = 'Opus 的 '+net+' 在同一对过孔间有两条背面路径，分别以黑色和蓝色标出。两条均计入铜长。';
    if (layer !== -1) hint = '当前只显示所选铜层和贯穿过孔。长度、未连项和接通数仍按整板计算。';
    if (layer === 3) hint = 'In2.Cu 为地平面，两份交卷在这一层均无独立走线。隐藏铺铜后只显示贯穿过孔和已勾选的未连线。';
    get('board-hint').textContent = hint;
    redraw();
  }
  function select(mode, net = '') {
    Object.assign(state, {mode, net, layer:-1, gaps:mode === 'hdmi' || mode === 'all' || !!boards.opus.gaps[net]});
    zoom(1);
    const hdmi = mode === 'hdmi', box = get('nets');
    box.replaceChildren();
    box.hidden = mode === 'all';
    box.classList.toggle('pairs', hdmi);
    for (const name of ['', ...(hdmi ? pairs : lanes)]) {
      const b = document.createElement('button');
      b.type = 'button';
      b.dataset.net = name;
      b.textContent = name || '全部';
      const missing = boards.opus.gaps[hdmi ? name+'N' : name];
      if (missing) b.classList.add('missing');
      b.setAttribute('aria-label', name ? name+(missing ? '，Opus 未接通' : '，双方均接通') : '显示全部信号');
      b.onclick = () => {
        state.net = state.net === name ? '' : name;
        state.gaps = hdmi || !!boards.opus.gaps[state.net];
        update();
      };
      box.append(b);
    }
    update();
  }
  function openSignal(name) {
    select(pairs.includes(name) ? 'hdmi' : 'bus', pairs.includes(name) || lanes.includes(name) ? name : '');
  }
  get('layer').onchange = e => { state.layer = Number(e.target.value); update(); };
  get('gaps').onchange = e => { state.gaps = e.target.checked; update(); };
  get('in').onclick = () => zoom(state.zoom*1.5);
  get('out').onclick = () => zoom(state.zoom/1.5);
  get('reset').onclick = () => zoom(1);
  document.querySelectorAll('[data-mode]').forEach(b => b.onclick = () => select(b.dataset.mode));
  document.querySelectorAll('[data-signal]').forEach(a => a.onclick = e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    openSignal(a.dataset.signal);
    history.replaceState(null, '', '#interactive');
    get('interactive').scrollIntoView({block:'start'});
    get('nets').querySelector('[aria-pressed="true"]').focus({preventScroll:true});
  });

  const observer = new ResizeObserver(redraw);
  for (const panel of panels) {
    const c = panel.canvas;
    let start;
    function pan(x,y) {
      if (!panel.scale) return;
      const [,,w,h] = views[state.mode];
      state.dx = Math.min(w/2, Math.max(-w/2, state.dx + x/panel.scale));
      state.dy = Math.min(h/2, Math.max(-h/2, state.dy + y/panel.scale));
      redraw();
    }
    c.onpointerdown = e => {
      if (!e.isPrimary || e.button !== 0) return;
      start = [e.clientX, e.clientY];
      c.setPointerCapture(e.pointerId);
    };
    c.onpointermove = e => {
      if (!start || !c.hasPointerCapture(e.pointerId)) return;
      pan(start[0]-e.clientX, start[1]-e.clientY);
      start = [e.clientX,e.clientY];
    };
    c.onlostpointercapture = () => { start = null; };
    c.onkeydown = e => {
      const moves = {ArrowLeft:[-36,0], ArrowRight:[36,0], ArrowUp:[0,-36], ArrowDown:[0,36]};
      if (moves[e.key]) pan(...moves[e.key]);
      else if (e.key === '+' || e.key === '=') zoom(state.zoom*1.5);
      else if (e.key === '-') zoom(state.zoom/1.5);
      else if (e.key === '0') zoom(1);
      else return;
      e.preventDefault();
    };
    observer.observe(c);
  }
  const params = new URLSearchParams(location.search);
  const view = params.get('view'), net = params.get('net');
  if (view === 'fpga' || view === 'all' || view === 'hdmi') {
    select(view, view === 'fpga' && lanes.includes(net) ? net : '');
  } else openSignal(net);
  get('viewer').hidden = false;
  get('static-pair').hidden = true;
})();
