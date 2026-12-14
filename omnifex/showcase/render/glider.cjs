// Run from showcase/ with Playwright and Chrome.
// node render/glider.cjs [submissions directory] [output directory]
// KICAD_PYTHON selects the Python interpreter bundled with KiCad 10.0.7.
// When original submissions are available, export and verify both boards,
// then draw directly from that fresh export. Otherwise use the identical
// published coordinate set used by the interactive viewer.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const shared = path.join(root, '../glider-routing');
const output = process.argv[3] || path.join(root, 'assets/img/cases');

function geometry(source) {
  const published = fs.readFileSync(path.join(shared, 'maps.js'), 'utf8').trim();
  if (!source) return published;
  const raw = execFileSync(process.env.KICAD_PYTHON || 'python3', [
    '-B', path.join(__dirname, 'glider_extract.py'), source,
    path.join(shared, 'evidence.json')
  ], {encoding: 'utf8', maxBuffer: 4 * 1024 * 1024}).trim();
  assert.deepStrictEqual(JSON.parse(raw), JSON.parse(published.slice('const boards='.length, -1)),
    'KiCad export disagrees with interactive board coordinates.');
  return 'const boards=' + raw + ';';
}

const figures = [
  {name:'board', mode:'cover', width:1280, height:800, ids:['astra']},
  {name:'compare', mode:'bundle', width:1600, height:850, ids:['astra','opus']},
  {name:'thermal', mode:'thermal', width:1600, height:800, ids:['astra','opus']}
];

(async () => {
  const data = geometry(process.argv[2]);
  fs.mkdirSync(output, {recursive:true});
  const browser = await chromium.launch({channel: 'chrome'});
  try {
    const page = await browser.newPage();
    await page.addScriptTag({content: data});
    await page.addScriptTag({path: path.join(root, 'assets/glider-board.js')});
    for (const figure of figures) {
      const png = await page.evaluate(({mode, width, height, ids}) => {
        const sheet = document.createElement('canvas'), panel = document.createElement('canvas');
        sheet.width = width;
        panel.width = width / ids.length;
        sheet.height = panel.height = height;
        const ctx = sheet.getContext('2d');
        for (const [i, id] of ids.entries()) {
          gliderBoard.draw(panel, id, {mode, layer: mode === 'thermal' ? 0 : -1, print: true});
          ctx.drawImage(panel, i * panel.width, 0);
        }
        if (ids.length === 2) {
          ctx.fillStyle = '#f7f5ef';
          ctx.fillRect(panel.width - 3, 0, 6, height);
        }
        return sheet.toDataURL('image/png').split(',')[1];
      }, figure);
      fs.writeFileSync(path.join(output, 'glider-' + figure.name + '.png'), Buffer.from(png, 'base64'));
    }
  } finally {
    await browser.close();
  }
})();
