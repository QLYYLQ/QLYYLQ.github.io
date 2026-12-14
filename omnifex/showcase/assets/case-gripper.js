(() => {
  const controls = document.getElementById('controls');
  const slider = document.getElementById('pose');
  const gap = {
    neon: [2, 6.924, 12.853, 20.391, 28.224, 37.33, 46.919, 56.084, 66.062, 75.285, 85.022],
    ref: [4, 10.392, 18.284, 26.617, 34.073, 41.772, 50.983, 60.332, 68.35, 76.273, 85.258]
  };
  const views = Object.keys(gap);
  // Decode the pair before swapping so that both poses always match.
  const cache = new Map();
  const load = i => {
    if (!cache.has(i)) {
      cache.set(i, Promise.all(views.map(async tag => {
        const img = new Image();
        img.src = 'assets/img/cases/gripper-' + tag + '-' + i + '.webp';
        await img.decode();
        return img;
      })));
    }
    return cache.get(i);
  };
  const display = async i => {
    slider.value = i;
    const position = document.getElementById('position');
    try {
      const images = await load(i);
      if (Number(slider.value) !== i) return;
      views.forEach((tag, n) => {
        document.getElementById(tag + '-view').src = images[n].src;
        document.getElementById(tag + '-gap').textContent = gap[tag][i].toFixed(2) + ' mm';
      });
      position.textContent = '位置 ' + (i+1) + ' / 11';
      slider.setAttribute('aria-valuetext', position.textContent + '，Neon ' + gap.neon[i].toFixed(2) + ' 毫米，参考解 ' + gap.ref[i].toFixed(2) + ' 毫米');
    } catch {
      cache.delete(i);
      if (Number(slider.value) === i) position.textContent = '图像加载失败';
    }
  };
  controls.hidden = false;
  slider.addEventListener('input', () => display(Number(slider.value)));
  controls.querySelectorAll('button').forEach(button => {
    button.addEventListener('click', () => display(Number(button.dataset.pose)));
  });
  display(0);
})();
