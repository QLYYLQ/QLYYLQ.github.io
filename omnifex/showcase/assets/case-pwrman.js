/* The static diagrams carry all the readings. Enhance them without fetching data. */
(() => {
  'use strict';

  const ports = document.querySelectorAll('#pw-ports .pw-port');
  const selected = document.getElementById('pw-selected');
  const cell = (heading, value) => {
    const item = document.createElement('span');
    const label = document.createElement('b');
    label.textContent = heading;
    item.append(label, value);
    return item;
  };
  const showPort = (port, index) => {
    ports.forEach(p => p.setAttribute('aria-pressed', String(p === port)));
    const [ref, opus] = port.querySelectorAll('[data-time]');
    const format = el => el.dataset.time + ' 秒报出 ' + el.textContent + ' A';
    const excess = Number(opus.textContent) - 3;
    selected.replaceChildren(
      cell('端口 ' + index, excess > 0 ? 'Opus 超出上限 ' + excess + ' A' : '两份固件都保留了 2 A 上限'),
      cell('参考解', format(ref)),
      cell('Opus 第二次', format(opus))
    );
  };
  ports.forEach((p, i) => {
    p.disabled = false;
    p.addEventListener('click', () => showPort(p, i));
  });
  showPort(ports[0], 0);
  selected.hidden = false;

  const graph = document.querySelector('#pw-time .pw-scope');
  const events = Array.from(graph.querySelectorAll('button[data-second]'));
  const times = events.map(button => Number(button.dataset.second));
  const [dip, cap, up, lift] = times;
  const [volts, reference] = graph.querySelectorAll('.pw-readout b');
  const cursor = graph.querySelector('.pw-cursor');
  const input = document.getElementById('pw-slider');
  const clock = graph.querySelector('.pw-controls output');
  const {startV, dipV, upV} = graph.dataset;
  const update = () => {
    const t = input.valueAsNumber;
    const voltage = t < dip ? startV : t < up ? dipV : upV;
    const state = t < cap ? '未限流' : t < lift ? '限流中' : '已解除';
    events.forEach((button, i) => button.setAttribute('aria-pressed', String(times[i] === t)));
    volts.textContent = voltage + ' V';
    reference.textContent = state;
    clock.value = t.toFixed(2) + ' s';
    cursor.style.left = (100 * t / Number(input.max)) + '%';
    input.setAttribute('aria-valuetext', t.toFixed(2) + ' 秒，电压 ' + voltage + ' 伏，参考解' + state + '，Opus 未限流');
  };
  events.forEach((button, i) => {
    button.disabled = false;
    button.addEventListener('click', () => {
      input.value = times[i];
      update();
    });
  });
  input.addEventListener('input', update);
  update();
  document.querySelectorAll('.pw-hint').forEach(el => { el.hidden = false; });
  graph.querySelector('.pw-controls').hidden = false;
})();
