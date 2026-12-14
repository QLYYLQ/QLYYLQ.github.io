/* Glider · KiCad board coordinates in mm, viewed from the front.
   The same renderer draws the print figures and the interactive plates.
   Coordinates verified against the KiCad files by render/glider.cjs. Layer numbers: F.Cu, B.Cu, In1.Cu, In2.Cu. */
const gliderBoard = (() => {
  'use strict';
  const lanes = 'R7 R6 R5 R4 R3 R2 PCLK G7 G6 G5 G4 G3 G2 B7 B6 B5 B4 B3 B2 DE HS VS'.split(' ');
  const pairs = ['D2', 'D1', 'D0', 'CK'];
  const views = {
    cover: [112.4, 80.8, 64, 40],
    bus: [112.6, 80.8, 60, 41],
    fpga: [94, 69, 22.2, 14],
    hdmi: [143.2, 96.85, 16.5, 11.8],
    all: [113.8, 82.9, 76, 52],
    bundle: [112.5, 76.5, 32, 34]
  };

  // One of the two back-layer chains starts exactly at the via centre.
  // The other touches the same annulus away from its centre.
  const branch = new Set();
  const doubled = ['B6', 'B7', 'DE'];
  for (const name of doubled) {
    const [x,y] = boards.opus.via.find(v => v[4] === name);
    const traces = boards.opus.tr.filter(t => t[5] === 1 && t[6] === name);
    const seen = new Set([x + ',' + y]);
    let size;
    do {
      size = seen.size;
      for (const t of traces) {
        const [a,b,c,d] = t, p = a + ',' + b, q = c + ',' + d;
        if (seen.has(p) || seen.has(q)) {
          seen.add(p);
          seen.add(q);
          branch.add(t);
        }
      }
    } while (size !== seen.size);
  }

  function draw(canvas, id, {mode, net = '', layer = -1, gaps = false, zoom = 1,
                             dx = 0, dy = 0, print = false}) {
    const b = boards[id], ctx = canvas.getContext('2d');
    const w = print ? canvas.width : canvas.clientWidth;
    const h = print ? canvas.height : canvas.clientHeight;
    if (!w || !h) return;
    const density = print ? 1 : Math.min(3, Math.max(2, window.devicePixelRatio));
    if (canvas.width !== Math.round(w*density)) canvas.width = Math.round(w*density);
    if (canvas.height !== Math.round(h*density)) canvas.height = Math.round(h*density);
    const thermal = mode === 'thermal';
    const [cx, cy] = b.refs.U15;
    const [x,y,bw,bh] = thermal ? [cx, cy, 8.3, 8.3] : views[mode];
    const z = Math.min(w/bw, h/bh) * zoom;
    const left = w/2 - (x+dx)*z, top = h/2 - (y+dy)*z;
    const accent = mode === 'cover' ? '#d74410' : id === 'astra' ? '#b7410e' : '#1f6fae';
    const showLayer = l => layer === -1 || layer === l;
    const relevant = n => n && !thermal && (mode === 'all' ||
      (mode === 'hdmi' ? pairs.includes(n.slice(0,-1)) : lanes.includes(n)));
    const active = n => relevant(n) && (!net || n === net || (mode === 'hdmi' && n.slice(0,-1) === net));
    const ink = n => (!net && n === 'G5') || (net && mode === 'hdmi' && n.endsWith('N')) ? '#202d32' : accent;

    ctx.setTransform(density, 0, 0, density, 0, 0);
    ctx.fillStyle = '#eceef1';
    ctx.fillRect(0, 0, w, h);
    ctx.save();
    ctx.translate(left, top);
    ctx.scale(z, z);
    ctx.lineJoin = ctx.lineCap = 'round';
    const lines = new Map(), selected = [];
    for (const t of b.tr) {
      const [a,c,u,v,width,l,n] = t;
      if (!showLayer(l)) continue;
      if (active(n)) { selected.push(t); continue; }
      const key = width + ':' + (net && relevant(n) ? 4 : l);
      if (!lines.has(key)) lines.set(key, new Path2D());
      const p = lines.get(key);
      p.moveTo(a,c);
      p.lineTo(u,v);
    }
    for (const [key,path] of lines) {
      const [width,l] = key.split(':').map(Number);
      ctx.lineWidth = Math.max(width, .5/z);
      ctx.strokeStyle = ['#cdd3d7','#c4cdd2','#d6dcde','#d6dcde', id === 'astra' ? '#d7bdb2' : '#adc4d6'][l];
      ctx.stroke(path);
    }
    function pad([a,c,u,v,l,round], color) {
      ctx.beginPath();
      if (round) ctx.ellipse(a,c,u/2,v/2,0,0,Math.PI*2);
      else ctx.roundRect(a-u/2,c-v/2,u,v,Math.min(.045,u/5,v/5));
      ctx.fillStyle = color;
      ctx.fill();
    }
    function via([a,c,d,hole], color) {
      ctx.beginPath();
      ctx.arc(a,c,Math.max(d/2,1/z),0,Math.PI*2);
      ctx.fillStyle = color;
      ctx.fill();
      ctx.beginPath();
      ctx.arc(a,c,Math.max(hole/2,.48/z),0,Math.PI*2);
      ctx.fillStyle = '#fafafa';
      ctx.fill();
    }
    for (const p of b.pads) {
      if (showLayer(p[4])) pad(p, p[4] ? '#b9c4ca' : '#aab6bd');
    }
    if (thermal) {
      const ep = b.pads.find(([a,c,u,v]) => a === cx && c === cy && u === 5 && v === 5);
      pad(ep, id === 'astra' ? '#edd7ca' : '#cedfe9');
      ctx.strokeStyle = accent;
      ctx.lineWidth = .027;
      ctx.stroke();
    }
    for (const p of b.via) {
      const inside = thermal && Math.abs(p[0]-cx) <= 2.5 && Math.abs(p[1]-cy) <= 2.5;
      via(p, inside ? accent : '#95a4ae');
    }
    selected.sort((a,b) => (a[6] === 'G5') - (b[6] === 'G5'));
    for (const t of selected) {
      const [a,c,u,v,width,,n] = t;
      ctx.beginPath();
      ctx.moveTo(a,c);
      ctx.lineTo(u,v);
      ctx.lineWidth = Math.max(width, (net ? 2.15 : .95)/z);
      ctx.strokeStyle = net && branch.has(t) ? '#202d32' : ink(n);
      ctx.stroke();
    }
    for (const p of b.pads) if (showLayer(p[4]) && active(p[6])) pad(p, ink(p[6]));
    for (const p of b.via) if (active(p[4])) via(p, ink(p[4]));
    if (gaps) {
      for (const [n,[a,c,u,v]] of Object.entries(b.gaps)) {
        if (!(active(n) || (mode === 'all' && n === 'GND'))) continue;
        ctx.strokeStyle = '#a3261b';
        ctx.lineWidth = (net || mode === 'hdmi' ? 1.8 : 1)/z;
        ctx.setLineDash([4/z,4/z]);
        ctx.beginPath();
        ctx.moveTo(a,c);
        ctx.lineTo(u,v);
        ctx.stroke();
        ctx.setLineDash([]);
        for (const [px,py] of [[a,c],[u,v]]) {
          ctx.beginPath();
          ctx.arc(px,py,(net ? 5 : 3)/z,0,Math.PI*2);
          ctx.stroke();
        }
      }
    }
    ctx.restore();

    if (print) return;
    function label(name, a, c) {
      const u = left + a*z, v = top + c*z;
      ctx.font = 'bold 11px Menlo, monospace';
      const width = ctx.measureText(name).width + 12;
      if (u < width/2 || u > w-width/2 || v < 12 || v > h-12) return;
      ctx.fillStyle = '#f7f5efef';
      ctx.fillRect(u-width/2,v-10,width,20);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#161917';
      ctx.fillText(name,u,v+.6);
    }
    if (!net && zoom < 2.2) {
      if (mode === 'bus' || mode === 'all') {
        label('U1 · FPGA',90.5,78.7);
        label('U15',cx,cy);
        if (mode === 'all') label('J4 · HDMI',146,105);
      } else if (mode === 'fpga') label('U1 · BGA',89,74.1);
      else label('D9',b.refs.D9[0],b.refs.D9[1]-1.8);
    }
    const mm = [10,5,2,1,.5,.2,.1].find(n => n*z <= w*.13) || .1;
    ctx.fillStyle = '#f7f5efee';
    ctx.fillRect(10,h-32,mm*z+62,22);
    ctx.strokeStyle = ctx.fillStyle = '#161917';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.moveTo(18,h-24);
    ctx.lineTo(18,h-18);
    ctx.lineTo(18+mm*z,h-18);
    ctx.lineTo(18+mm*z,h-24);
    ctx.stroke();
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.font = '11px Menlo, monospace';
    ctx.fillText(mm+' mm',24+mm*z,h-20);
    return z;
  }
  return {draw, views, lanes, pairs, doubled};
})();
