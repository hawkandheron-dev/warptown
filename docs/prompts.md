# Prompts

## Claude Code: first session in this repo

This is Warptown, my hard sci-fi browser game: a single-file Babylon.js 8 app (`index.html`, about 9.7 MB with embedded models
and textures). Start by reading `CLAUDE.md`, `docs/architecture.md` and `docs/roadmap.md`. Don't read the huge base64 data lines
in `index.html`; navigate by the section headers.

First, set up verification. Run `python3 tools/check.py`. Then build a small headless screenshot harness with Playwright and
Chromium, using software WebGL (SwiftShader). It should load the page, wait for the sky to finish painting, report any console
errors, click a list of `data-view` buttons, and save a screenshot of each to `shots/`. Include at least: overview, the gas
giant, the moon base, and one walking view. Show me the screenshots and tell me what works and what doesn't in headless
rendering.

Then start step 1 of the roadmap: generalise the sky stage so the giant, the moon and the sector's lights are drawn correctly
from any eye position in the system. The current sector view and moon-base view should become special cases of that, with no
visible change to either. Make small commits, explain your plan before large edits, and tell me what you verified and what
needs my eyes.

## A new claude.ai chat

Continuing Warptown, my hard sci-fi browser game (single-file Babylon.js 8 on the bp-vibes template). Live build:
https://claude.ai/artifact/AMrsXjsK1Vr6SZqnWeHoiE. Read it from that link and edit it in place. Design doc:
https://claude.ai/artifact/X2cNBePBvtmj2Vxgvw9JVk. The project is also in a GitHub repo, with `CLAUDE.md`,
`docs/architecture.md` (including renderer lessons learned) and `docs/roadmap.md`. I can paste any of those if useful.

Current state:
- The gas giant is finished: sea-green unlit cloud deck with painted-in light, one blue-green storm, white streaks, a filtered
  ring shadow, and all layers 1% of the radius above the cloud tops.
- Ice works and ice haulers; helium-3 depot and scoopers.
- An airless 0.1 g moon (1,062 km radius, rocky) orbiting at 2.02 giant radii in a widened ring gap, surfaced with NASA
  LROC/LOLA data.
- A modular moon base built as a curved terrain patch at world (0, 30000, 0), with a coarse skirt out to 19.5 km. It has a
  habitat node and modules, an octagonal pad with a lander, a helium-3 plant, excavators, trails, and Quaternius MegaKit doors,
  steps, windows and decals. The `skyEye` object redraws the giant from the base's site, and the camera is leashed to 260 m
  there.

Next project, on rails (no free flight; walking and the hoverbike stay in bounded areas):
1. Generalise the sky stage so the giant, the moon and the sector are drawn correctly from any position in the system.
2. A ride-along lander trip from the depot to the moon pad, with time compression.
3. Whole-sphere LOD terrain for the moon, replacing the patch, so you can descend from orbit and zoom out from the base.
4. Return trip and polish.

Please rebuild a small startup test harness first, then start step 1. The sector view and the moon-base view should become
special cases of the new sky, with no visible change to either.
