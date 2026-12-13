// From showcase/ with Playwright and Chrome installed: node render/glider.cjs
// Regenerate the two paired plates directly from the submitted KiCad geometries.
const {chromium} = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');

(async () => {
  const browser = await chromium.launch({channel: 'chrome'});
  try {
    const page = await browser.newPage();
    for (const src of ['../glider-routing/maps.js', 'assets/glider-board.js']) {
      await page.addScriptTag({path: path.join(root, src)});
    }
    for (const [name, mode, height] of [['compare', 'bundle', 850], ['thermal', 'thermal', 800]]) {
      const png = await page.evaluate(({mode, height}) => {
        const sheet = document.createElement('canvas'), panel = document.createElement('canvas');
        sheet.width = 1600;
        panel.width = 800;
        sheet.height = panel.height = height;
        const ctx = sheet.getContext('2d');
        for (const [i,id] of ['astra','opus'].entries()) {
          gliderBoard.draw(panel, id, {mode, layer: mode === 'thermal' ? 0 : -1, print: true});
          ctx.drawImage(panel, i*800, 0);
        }
        ctx.fillStyle = '#f7f5ef';
        ctx.fillRect(797,0,6,height);
        return sheet.toDataURL('image/png').split(',')[1];
      }, {mode, height});
      fs.writeFileSync(path.join(root, 'assets/img/cases/glider-'+name+'.png'), Buffer.from(png,'base64'));
    }
  } finally {
    await browser.close();
  }
})();
