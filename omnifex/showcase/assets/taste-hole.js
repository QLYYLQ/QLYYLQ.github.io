/* Each slider stop is a separate solid measured by evaluate_cad_horizontal_rows. */
(() => {
  'use strict';
  function mount() {
    const lab = document.getElementById('hole-lab');
    const source = document.getElementById('hole-data');
    if (!lab || !source || lab.querySelector('input')) return;
    const {series, dimensions, holeDiameter, holeY, cornerRadius, slot} = JSON.parse(source.textContent);
    const [width, height] = dimensions;
    const r = holeDiameter / 2;
    const y = height - holeY;
    const first = series[0].distance;
    const last = series[series.length - 1].distance;
    const step = series[1].distance - first;
    const byDistance = new Map(series.map(row => [row.distance, row]));
    lab.innerHTML = `
      <svg class="hl-board" viewBox="-4 -8 70 49" role="img" aria-label="底板俯视图。拖动滑块，左边的圆孔会沿中线移动。">
        <defs>
          <linearGradient id="hl-metal" x2=".55" y2="1">
            <stop stop-color="#bac5c8"/><stop offset="1" stop-color="#84979e"/>
          </linearGradient>
        </defs>
        <rect x="0" y=".8" width="${width}" height="${height}" rx="${cornerRadius}" fill="#546469"/>
        <rect width="${width}" height="${height}" rx="${cornerRadius}" fill="url(#hl-metal)" stroke="#5c7079" stroke-width=".18"/>
        <rect x="${slot.x-slot.width/2}" y="${height-slot.y-slot.height/2}" width="${slot.width}" height="${slot.height}" rx="${slot.width/2}" fill="#f5f3ec" stroke="#627780" stroke-width=".6"/>
        <path d="M0 ${y} H${last+r+3}" stroke="#4b5754" stroke-width=".28" stroke-dasharray="1 .8"/>
        <rect class="hl-strip" y="${y-1}" height="2" fill="currentColor"/>
        <circle class="hl-bore" cy="${y}" r="${r}" fill="#f5f3ec" stroke="currentColor" stroke-width=".76"/>
        <path class="hl-guide" fill="none" stroke="currentColor" stroke-width=".43"/>
        <text class="hl-tag" y="-2.7" font-size="4.15" font-weight="600" fill="currentColor"/>
      </svg>
      <div class="hl-controls">
        <div class="hl-row"><label for="hl-distance">孔心到左边缘</label><strong class="hl-value"></strong></div>
        <input id="hl-distance" type="range" min="${first}" max="${last}" step="${step}" value="${first}">
        <div class="hl-ends"><span>${first} mm</span><span>${last} mm</span></div>
        <div class="hl-row hl-score"><span>螺孔边距 · CB19</span><output for="hl-distance"></output></div>
        <div class="hl-track" aria-hidden="true"><i></i><b></b></div>
        <p class="hl-caption"></p>
      </div>`;
    const get = selector => lab.querySelector(selector);
    const slider = get('#hl-distance');
    const format = number => String(Number(number.toFixed(2)));
    function update() {
      const {distance: x, credit} = byDistance.get(slider.valueAsNumber);
      const score = credit * 100;
      const wall = x - r;
      const label = format(x) + ' mm';
      lab.style.setProperty('--hl-accent', score >= 100 ? '#126344' : score <= 30 ? '#a6390c' : '#284e63');
      get('.hl-bore').setAttribute('cx', x);
      get('.hl-strip').setAttribute('width', wall);
      get('.hl-guide').setAttribute('d', `M0 ${y} V-6 M${x} ${y+1.35} V-6 M-2 -4 H${x+2} M${x-1.35} ${y} h2.7`);
      get('.hl-tag').setAttribute('x', x+3);
      get('.hl-tag').textContent = label;
      get('.hl-value').textContent = label;
      slider.setAttribute('aria-valuetext', format(x) + ' 毫米');
      get('output').textContent = format(score) + ' / 100';
      get('.hl-track b').style.width = format(score - 30) + '%';
      get('.hl-caption').textContent = `孔壁到板边还剩 ${format(wall)} 毫米，边距得 ${format(score-30)} 分。工具都能伸进去，这 30 分不变。`;
    }
    slider.addEventListener('input', update);
    update();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount, {once:true});
  else mount();
})();
