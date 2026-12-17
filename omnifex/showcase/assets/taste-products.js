// Only change the view of a measured pair. Each pair keeps its own orientation.
(() => {
  const lab = document.querySelector('.tc-lab');
  if (!lab) return;
  const links = [...lab.querySelectorAll('nav a')];
  const panels = links.map(link => document.getElementById(link.hash.slice(1)));
  function show(index) {
    panels.forEach((panel, i) => {
      panel.hidden = i !== index;
      if (i === index) links[i].setAttribute('aria-current', 'true');
      else links[i].removeAttribute('aria-current');
    });
  }
  function fromHash(initial) {
    const index = links.findIndex(a => a.hash === location.hash);
    if (index >= 0) {
      show(index);
      requestAnimationFrame(() => lab.scrollIntoView({behavior:'instant'}));
    } else if (initial) show(0);
  }
  links.forEach((link, i) => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    show(i);
    history.replaceState(null, '', link.hash);
  }));
  panels.forEach(panel => {
    const button = panel.querySelector('[data-views]');
    const labels = button.dataset.views.split('|');
    const drawings = [...panel.querySelectorAll('.tc-art')];
    let alternate = false;
    function paint() {
      const next = labels[Number(alternate)];
      button.textContent = next;
      drawings.forEach((drawing,i) => {
        const [front, back] = drawing.querySelectorAll('img');
        front.hidden = alternate;
        back.hidden = !alternate;
        drawing.setAttribute('aria-label', (i ? 'B' : 'A') + ' · ' +
          (alternate ? back : front).alt + '。点击两版同步' + next);
      });
    }
    function flip() {
      alternate = !alternate;
      paint();
    }
    button.hidden = false;
    button.addEventListener('click', flip);
    drawings.forEach(drawing => {
      drawing.setAttribute('role','button');
      drawing.tabIndex = 0;
      drawing.addEventListener('click', flip);
      drawing.addEventListener('keydown', e => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          if (!e.repeat) flip();
        }
      });
    });
    paint();
  });
  fromHash(true);
  window.addEventListener('hashchange', () => fromHash(false));
})();
