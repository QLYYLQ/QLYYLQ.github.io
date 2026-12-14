(() => {
  const root = document.querySelector('[data-pf-models]');
  if (!root) return;
  const toolbar = root.querySelector('.pf-views');
  const images = [...root.querySelectorAll('[data-pf-part]')];
  const buttons = [...toolbar.querySelectorAll('button')];
  const note = root.querySelector('[data-pf-note]');
  const views = {
    assembly: {
      label: '装配正面',
      text: note.textContent
    },
    exploded: {
      label: '拆开看三件零件',
      text: '把遮光罩和底座分别向上、向下移开 23 毫米，就能看清安装孔和壳内的支柱。图里的间距只为展示零件。'
    },
    base: {
      label: '翻到背面看铝底座',
      text: '从底下看，Neon 的散热片排得更密。它的铝底座用了 116.8 cm³ 铝，参考解用的是 62.5 cm³。'
    }
  };
  const source = (image, key) => 'assets/img/cases/pifinder-' + image.dataset.pfPart + '-' + key + '.webp';
  let activeRequest = 0;
  async function show(button) {
    const key = button.dataset.view;
    const current = ++activeRequest;
    const preload = images.map(image => {
      const next = new Image();
      next.src = source(image, key);
      return next;
    });
    try {
      await Promise.all(preload.map(image => image.decode()));
    } catch {
      if (current === activeRequest) note.textContent = '视图加载失败。请再试一次。';
      return;
    }
    if (current !== activeRequest) return;
    images.forEach((image, index) => {
      image.src = preload[index].src;
      image.alt = image.dataset.name + ' · ' + views[key].label;
    });
    buttons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    note.textContent = views[key].text;
  }
  buttons.forEach(button => button.addEventListener('click', () => show(button)));
  toolbar.hidden = false;
})();
