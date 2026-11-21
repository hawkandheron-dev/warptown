#!/usr/bin/env node
// Headless screenshot harness for Warptown.
//
// Loads index.html in headless Chromium with software WebGL (SwiftShader), waits for the sky to finish painting, reports
// console errors, then takes one screenshot per shot into shots/ and writes shots/report.json.
//
//   node tools/shots.js                       the default set (see DEFAULT below)
//   node tools/shots.js overview moonbase     just these
//   node tools/shots.js --size 1600x900 --settle 4 --out shots/before giant
//
// A shot is one of:
//   <name>        a data-view button (overview, sector, moonbase, cylinder, ...)
//   walk:<name>   a data-walk button (walk:deck, walk:moon, walk:cyl, ...)
//   review:<n>    pose n (1-15) of the review sheet ("Capture review sheet" in the panel)
//   giant, giantTele   aliases for review:9 (the giant beyond the station) and review:10 (telephoto)
//   aim:<view>:giant   an orbit view, then the camera turned to look straight at the giant's centre (or :moon, the sky moon, or
//                      :sector, the sector's lights seen from afar)
//
// --page <file> loads another copy of the page (for example the last commit's, to compare against).
//
// The page's external files (Babylon.js from jsDelivr, Google Fonts) are fetched once with curl and cached in tools/.cache,
// then served to Chromium from there, so runs are repeatable and work offline after the first.
// Needs Node and Playwright with a Chromium build (no npm install in the repo: it uses the machine's global Playwright).

const path = require('path'), fs = require('fs'), crypto = require('crypto'), { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const DEFAULT = ['overview', 'giant', 'giantTele', 'sector', 'moonbase', 'walk:deck', 'walk:moon', 'aim:overview:moon', 'aim:moonbase:giant'];
const ALIAS = { giant: 'review:9', giantTele: 'review:10' };

const args = process.argv.slice(2), opt = { size: '1280x720', settle: 3, out: 'shots', timeout: 600, page: path.join(ROOT, 'index.html'), shots: [] };
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--size') opt.size = args[++i]; else if (a === '--settle') opt.settle = +args[++i]; else if (a === '--out') opt.out = args[++i];
  else if (a === '--timeout') opt.timeout = +args[++i]; else if (a === '--page') opt.page = path.resolve(args[++i]); else if (a === '--help' || a === '-h') { console.log(fs.readFileSync(__filename, 'utf8').split('\n').slice(1, 20).join('\n')); process.exit(0); }
  else opt.shots.push(a);
}
if (!opt.shots.length) opt.shots = DEFAULT;
const [VW, VH] = opt.size.split('x').map(Number), OUT = path.resolve(ROOT, opt.out), CACHE = path.join(__dirname, '.cache');
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(CACHE, { recursive: true });

const t0 = Date.now(), secs = () => ((Date.now() - t0) / 1000).toFixed(1) + ' s';
const log = (...m) => console.log(`[${secs()}]`, ...m);

// External files through a local cache (curl honours the environment's proxy and CA settings; Chromium may not)
function cached(url) {
  const key = crypto.createHash('sha1').update(url).digest('hex'), body = path.join(CACHE, key), meta = body + '.json';
  if (!fs.existsSync(body)) {
    const hdr = body + '.hdr';
    execFileSync('curl', ['-sSL', '--fail', '--max-time', '120', '-A', 'Mozilla/5.0 (X11; Linux x86_64) Chrome/130 Safari/537.36', '-D', hdr, '-o', body, url]);
    const ct = (fs.readFileSync(hdr, 'utf8').match(/^content-type:\s*(.+)$/gim) || []).pop();
    fs.writeFileSync(meta, JSON.stringify({ url, type: ct ? ct.split(':').slice(1).join(':').trim() : 'application/octet-stream' })); fs.unlinkSync(hdr);
  }
  return { body: fs.readFileSync(body), type: JSON.parse(fs.readFileSync(meta, 'utf8')).type };
}

(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
  const page = await browser.newPage({ viewport: { width: VW, height: VH } });
  const report = { started: new Date().toISOString(), size: opt.size, errors: [], warnings: [], failedRequests: [], shots: [] };
  page.on('console', m => { const t = m.type(), line = m.text(); if (t === 'error') { report.errors.push(line); log('console error:', line); } else if (t === 'warning') { report.warnings.push(line); log('console warning:', line); } else if (/Starfield|WebGL|GPU/i.test(line)) log('console:', line); });
  page.on('pageerror', e => { report.errors.push('page error: ' + (e.stack || e.message)); log('page error:', e.message); });
  page.on('requestfailed', r => { if (!r.url().startsWith('data:')) report.failedRequests.push(r.url() + ' ' + (r.failure() || {}).errorText); });
  await page.route(/^https?:\/\//, async route => {
    try { const { body, type } = cached(route.request().url()); await route.fulfill({ status: 200, body, headers: { 'content-type': type, 'access-control-allow-origin': '*' } }); }
    catch (e) { log('could not fetch', route.request().url(), e.message); await route.abort(); }
  });

  log(`loading index.html at ${opt.size}`);
  await page.goto('file://' + opt.page, { waitUntil: 'load', timeout: 180000 });
  report.gl = await page.evaluate(() => { try { const g = document.createElement('canvas').getContext('webgl2'), e = g && g.getExtension('WEBGL_debug_renderer_info'); return g ? (e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)) : 'no WebGL 2'; } catch (e) { return String(e); } });
  log('WebGL renderer:', report.gl);

  // Wait for the sky: skyReady (stars, nebula, giant, rings built) and every paint queue empty (giant passes, overlay patches, moon texture).
  // The page paints its textures a few milliseconds per frame, and software WebGL makes each frame slow, so while waiting the harness
  // draws at 1/8 resolution (cheap frames, so the paint jobs get more of them), then restores full resolution for the shots.
  // Resolution is set to Full through the panel's own control (Auto would step quality down headless, so shots would vary run to run);
  // re-selecting Full afterwards puts back the page's own full-quality settings.
  const lowRes = on => page.evaluate(on => { const D = window.WT_DEBUG, sel = document.getElementById('res-mode'); sel.value = 'full'; sel.dispatchEvent(new Event('change'));
    if (on) D.scene.getEngine().setHardwareScalingLevel(8); }, on);
  await page.waitForFunction(() => window.WT_DEBUG, null, { timeout: 300000 }); await lowRes(true);
  let last = '';
  for (;;) {
    const st = await page.evaluate(() => { const D = window.WT_DEBUG; const m = document.getElementById('msg'); return D ? { ready: D.skyReady(), left: D.paintLeft(), msg: m ? m.textContent : '', fps: D.scene.getEngine().getFps() } : { ready: false, left: -1, msg: (document.getElementById('msg') || {}).textContent || '', fps: 0 }; });
    const line = `sky ready: ${st.ready}, paint jobs left: ${st.left}, ${st.fps.toFixed(1)} fps${st.msg ? ', "' + st.msg + '"' : ''}`;
    if (line.replace(/[\d.]+ fps/, '') !== last.replace(/[\d.]+ fps/, '')) { log(line); last = line; }
    if (st.ready && st.left === 0) break;
    if ((Date.now() - t0) / 1000 > opt.timeout) { log('timed out waiting for the sky'); report.errors.push('timed out waiting for the sky to paint'); break; }
    // Run the page's own painters for a couple of seconds between frames (they'd otherwise get ~8 ms a frame at ~1 frame a second)
    await page.evaluate(() => { const D = window.WT_DEBUG, t = performance.now(); if (!D.painters.length) return; while (performance.now() - t < 2000 && D.paintLeft() > 0) for (const f of D.painters) f(); });
    await page.waitForTimeout(300);
  }
  report.skyPaintedAfter = secs();
  await lowRes(false);
  report.perf = await page.evaluate(() => window.WT_DEBUG ? { phases: WT_DEBUG.perf.phases.map(([n, t]) => [n, Math.round(t)]), events: Object.fromEntries(Object.entries(WT_DEBUG.perf.events).map(([k, v]) => [k, Math.round(v)])) } : null);
  // Hide the panel's pressed-state focus ring and the cursor-follow hints so they don't vary between runs
  await page.addStyleTag({ content: '*:focus { outline: none !important; }' });

  const frames = n => page.evaluate(n => new Promise(r => { let k = 0; const s = WT_DEBUG.scene, o = s.onAfterRenderObservable.add(() => { if (++k >= n) { s.onAfterRenderObservable.remove(o); r(); } }); }), n);
  for (const spec0 of opt.shots) {
    let spec = ALIAS[spec0] || spec0, aim = null;
    if (spec.startsWith('aim:')) { const p = spec.split(':'); aim = p.pop(); spec = p.slice(1).join(':'); spec = ALIAS[spec] || spec; }
    const file = spec0.replace(/[^a-z0-9_-]+/gi, '_') + '.png', rec = { shot: spec0, file };
    try {
      // Leave first person between shots
      await page.evaluate(() => { const b = document.getElementById('fp-leave'); if (b && b.offsetParent !== null) b.click(); });
      if (spec.startsWith('walk:')) {
        const sel = `button[data-walk="${spec.slice(5)}"]`;
        if (!(await page.$(sel))) throw new Error('no walk button ' + spec);
        await page.evaluate(sel => document.querySelector(sel).click(), sel);
      } else if (spec.startsWith('review:')) {
        const n = +spec.slice(7);
        rec.name = await page.evaluate(n => { // the same posing the review-sheet capture uses
          const D = window.WT_DEBUG, SH = D.shots[n - 1], cam = D.camera, B = BABYLON; if (!SH) throw new Error('no review shot ' + n);
          document.querySelector('.views button[data-view="overview"]').click(); // world frame, no parent, auto-spin off below
          D.freeView();
          if (SH.eye) { cam.upVector = SH.up ? SH.up() : new B.Vector3(0, 1, 0); cam.target = SH.target(); cam.setPosition(SH.eye()); }
          else { cam.upVector = new B.Vector3(0, 1, 0); const [a, b, r, t] = SH.pose(); cam.target = t; cam.alpha = a; cam.beta = b; cam.radius = r; }
          cam.fov = SH.fov || 0.8; D.__pose = SH; return SH.name; }, n);
      } else {
        const sel = `.views button[data-view="${spec}"]`;
        if (!(await page.$(sel))) throw new Error('no view button ' + spec);
        await page.evaluate(() => { WT_DEBUG.camera.fov = 0.8; });
        await page.evaluate(sel => document.querySelector(sel).click(), sel);
      }
      await frames(3);
      await page.waitForTimeout(opt.settle * 1000);
      if (aim) { // turn the camera to face the body's centre, from where it stands (an orbit camera keeps its position, a walking one its place)
        rec.aim = await page.evaluate(aim => { const D = window.WT_DEBUG, cam = D.scene.activeCamera, B = BABYLON, k = D.skyProbe(), o = aim === 'moon' ? k.moon : aim === 'sector' ? (D.sectorLights ? D.sectorLights.position.subtract(cam.globalPosition || cam.position).asArray() : null) : k.gg;
          if (!o) throw new Error('no sky probe'); const dir = new B.Vector3(...o).normalize(), eye = (cam.globalPosition || cam.position).clone();
          cam.fov = 1.2; if (cam.setTarget && cam instanceof B.ArcRotateCamera) { D.freeView(); cam.lowerBetaLimit = 0; cam.upperBetaLimit = Math.PI; cam.setTarget(eye.add(dir.scale(50))); cam.setPosition(eye); }
          else if (cam.setTarget) cam.setTarget(eye.add(dir.scale(50))); return dir.asArray(); }, aim);
        await frames(2);
      }
      await frames(3); // the paint queue may have new work (the moon base builds on first visit); let a few frames through
      for (let k = 0; k < 120 && await page.evaluate(() => WT_DEBUG.paintLeft()) > 0; k++) { await page.evaluate(() => { const t = performance.now(); while (performance.now() - t < 1500 && WT_DEBUG.paintLeft() > 0) for (const f of WT_DEBUG.painters) f(); }); await page.waitForTimeout(300); }
      rec.sky = await page.evaluate(() => WT_DEBUG.skyProbe ? WT_DEBUG.skyProbe() : null);
      rec.fps = await page.evaluate(() => WT_DEBUG.scene.getEngine().getFps());
      await page.screenshot({ path: path.join(OUT, file) });
      log(`shot ${spec0}${rec.name ? ' (' + rec.name + ')' : ''} -> ${path.relative(ROOT, path.join(OUT, file))}`);
    } catch (e) { rec.error = e.message; report.errors.push(`shot ${spec0}: ${e.message}`); log(`shot ${spec0} failed:`, e.message); }
    report.shots.push(rec);
  }
  report.finished = secs();
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 2));
  log(`done: ${report.shots.filter(s => !s.error).length} of ${report.shots.length} shots, ${report.errors.length} errors, ${report.warnings.length} warnings; report in ${path.relative(ROOT, path.join(OUT, 'report.json'))}`);
  await browser.close();
  process.exit(report.errors.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });
