#!/usr/bin/env python3
"""Quick checks for index.html: the main game script parses (node --check), and the embedded data blocks are intact.

Usage: python3 tools/check.py [index.html]
Needs Node.js on the PATH. This catches syntax errors only; it does not run the game. For visual checks, open the page in a
browser (or drive it with Playwright, see CLAUDE.md)."""
import json, re, subprocess, sys, tempfile

path = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
html = open(path, encoding='utf8').read()
scripts = re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', html, re.S)
main = [s for s in scripts if 'runRenderLoop' in s]
if not main: sys.exit('Could not find the main game script (the one that calls runRenderLoop).')
with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf8') as f: f.write(main[0]); tmp = f.name
r = subprocess.run(['node', '--check', tmp], capture_output=True, text=True)
print('main script:', 'OK' if r.returncode == 0 else 'SYNTAX ERROR\n' + r.stderr[:2000])
ok = r.returncode == 0
# The embedded data: models (meta + base64 blob + textures), the moon map, the regolith textures
i = html.find('window.WT_MODELS = ')
if i >= 0:
    j = html.index('</script>', i); src = html[i + len('window.WT_MODELS = '):j]; d = json.loads(src[:src.rfind('}') + 1])
    print(f"WT_MODELS: {len(d['meta'])} models, blob {len(d['blob']) // 1024} KB (base64), textures {sorted(d['tex'])}")
else: print('WT_MODELS: missing'); ok = False
for name in ['WT_MOON_TEX', 'WT_REGOLITH']: print(f'{name}:', 'present' if f'window.{name} = ' in html else 'MISSING')
i = html.find('window.WT_MOONROCKS = ')  # optional: the base falls back to faceted stones without it
if i >= 0:
    j = html.index('</script>', i); src = html[i + len('window.WT_MOONROCKS = '):j]; d = json.loads(src[:src.rfind('};') + 1])
    print(f"WT_MOONROCKS: {len(d['rocks'])} rocks, {sum(r['ni'] // 3 for r in d['rocks'])} triangles in all")
else: print('WT_MOONROCKS: not present (faceted stones are used)')
print('WT_STUDY:', 'present' if 'window.WT_STUDY = ' in html else 'not present (the study uses plain colours)')
print(f'page size: {len(html.encode("utf8")) / 1e6:.2f} MB')
sys.exit(0 if ok else 1)
