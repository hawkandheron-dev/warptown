#!/usr/bin/env node
// Headless screenshots of dreamscapes.html (software WebGL, as tools/shots.js does for the game).
//
//   node tools/dream_shots.js                     every view in the page's VIEWS
//   node tools/dream_shots.js centre desk         just these
//   node tools/dream_shots.js --size 390x844 --out shots/dream-phone centre
//   node tools/dream_shots.js cam:high,0,300,0,0,0.4         a free camera: name,x,y,z,yaw,pitch (pitch > 0 looks down)
//   node tools/dream_shots.js zoom:3 europa                    a longer lens (1 = normal) for the shots that follow
//   node tools/dream_shots.js centre key:BracketRight centre2       press a key (here ']': the faced arch's next scene)
//   node tools/dream_shots.js vista:0:salt panel centre    put the salt flat in arch 0, open the arch picker, then shoot
//
// External files (Babylon.js) are fetched once with curl into tools/.cache and served to Chromium from there.
const path = require('path'), fs = require('fs'), crypto = require('crypto'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..'), CACHE = path.join(__dirname, '.cache');
const args = process.argv.slice(2), opt = { size: '1280x720', out: 'shots/dream', settle: 1.5, shots: [] };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--size') opt.size = args[++i]; else if (a === '--out') opt.out = args[++i]; else if (a === '--settle') opt.settle = +args[++i]; else opt.shots.push(a);
}
const [VW, VH] = opt.size.split('x').map(Number), OUT = path.resolve(ROOT, opt.out);
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(CACHE, { recursive: true });

function cached(url) {
  const key = crypto.createHash('sha1').update(url).digest('hex'), body = path.join(CACHE, key), meta = body + '.json';
  if (!fs.existsSync(body)) {
    const hdr = body + '.hdr';
    execFileSync('curl', ['-sSL', '--fail', '--max-time', '120', '-D', hdr, '-o', body, url]);
    const ct = (fs.readFileSync(hdr, 'utf8').match(/^content-type:\s*(.+)$/gim) || []).pop();
    fs.writeFileSync(meta, JSON.stringify({ url, type: ct ? ct.split(':').slice(1).join(':').trim() : 'application/octet-stream' })); fs.unlinkSync(hdr);
  }
  return { body: fs.readFileSync(body), type: JSON.parse(fs.readFileSync(meta, 'utf8')).type };
}

(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
  const page = await browser.newPage({ viewport: { width: VW, height: VH } });
  const errors = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') { errors.push(m.text()); console.log(m.type() + ':', m.text()); } });
  page.on('pageerror', e => { errors.push(e.message); console.log('page error:', e.message); });
  await page.route(/^https?:\/\//, async route => {
    const url = route.request().url();
    if (url.startsWith('http://dream.local/')) {   // the page and its assets, served from the repo (textures need an http origin)
      const f = path.join(ROOT, decodeURIComponent(new URL(url).pathname));
      const type = { '.html': 'text/html', '.jpg': 'image/jpeg', '.png': 'image/png', '.js': 'application/javascript' }[path.extname(f)] || 'application/octet-stream';
      return fs.existsSync(f) ? route.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': type } }) : route.fulfill({ status: 404, body: '' });
    }
    try { const { body, type } = cached(url); await route.fulfill({ status: 200, body, headers: { 'content-type': type, 'access-control-allow-origin': '*' } }); }
    catch (e) { console.log('could not fetch', route.request().url()); await route.abort(); }
  });
  const t0 = Date.now();
  await page.goto('http://dream.local/dreamscapes.html', { timeout: 300000 });
  await page.waitForFunction(() => window.DS_READY, null, { timeout: 300000 });
  console.log(`ready in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  const views = opt.shots.length ? opt.shots : await page.evaluate(() => Object.keys(window.DS.VIEWS));
  for (const v of views) {
    if (v.startsWith('vista:')) { const [, k, id] = v.split(':'); await page.evaluate(([k, id]) => window.DS.setVista(+k, id), [k, id]); console.log('arch', k, '->', id); continue; }
    if (v.startsWith('cam:')) { const [name, ...nums] = v.slice(4).split(','); await page.evaluate(([x, y, z, yaw, pitch]) => { const c = window.DS.camera; c.position.set(x, y, z); c.rotation.set(pitch, yaw, 0); }, nums.map(Number)); await page.waitForTimeout(opt.settle * 1000); await page.screenshot({ path: path.join(OUT, name + '.png'), timeout: 180000 }); console.log('shot', name); continue; }
    if (v.startsWith('zoom:')) { await page.evaluate(z => window.DS.setZoom(z), +v.slice(5)); continue; }
    if (v.startsWith('click:')) { const [x, y] = v.slice(6).split(',').map(Number); await page.mouse.click(x, y); await page.waitForTimeout(opt.settle * 1000); continue; }
    if (v.startsWith('button:')) { await page.click('#' + v.slice(7)); await page.waitForTimeout(opt.settle * 1000); continue; }   // press a page button by id, e.g. button:rec5
    if (v.startsWith('wait:')) { await page.waitForTimeout(+v.slice(5) * 1000); continue; }
    if (v.startsWith('hour:')) { await page.evaluate(h => window.DS.setHour(h), +v.slice(5)); continue; }   // fixed time of day for the series scenes
    if (v.startsWith('advance:')) { await page.evaluate(n => window.DS.advance(n), +v.slice(8)); continue; }   // jump the scene clock forward (seconds)
    if (v.startsWith('key:')) { await page.keyboard.press(v.slice(4)); await page.waitForTimeout(opt.settle * 1000); continue; }
    if (v === 'panel') { await page.evaluate(() => window.DS.openArches()); continue; }
    await page.evaluate(v => window.DS.setView(v), v);
    await page.waitForTimeout(opt.settle * 1000);
    await page.screenshot({ path: path.join(OUT, v + '.png'), timeout: 180000 });
    console.log('shot', v);
  }
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ errors, views }, null, 1));
  await browser.close();
})().catch(e => { console.error(e); process.exit(2); });
