# Working on Warptown

## About the project and the owner

Warptown is Matt's hard sci-fi browser game. Matt isn't a developer by background: explain changes plainly, say what you
verified and what you couldn't, and give honest trade-offs rather than polished summaries. He reviews by playing and sending
screenshots or "review sheets" (15 fixed views) and short recordings.

The design is in `docs/design.md`; the current project is in `docs/roadmap.md`; how the code is organised, and renderer lessons
learned the hard way, are in `docs/architecture.md`. Read architecture.md before touching rendering.

## Constraints

- **One file.** `index.html` is the whole game: vanilla JS, Babylon.js 8.0.0 as a UMD script from jsDelivr, no build step, no
  npm dependencies at runtime. It deploys as a single static HTML file. Keep it under 16 MB (it's about 9.7 MB) so it can still be
  published as a claude.ai artifact.
- **Hard sci-fi.** Real orbital mechanics, spin gravity and physical numbers; state the physics in code comments. Invented
  physics only where the design doc says so (wormholes, their fuel).
- **Travel is on rails for now.** No free flight. First-person walking and the hoverbike stay in bounded areas.

## Working in index.html

- The file is large and some lines are enormous (base64 data in the `window.WT_MODELS`, `window.WT_MOON_TEX` and
  `window.WT_REGOLITH` scripts). Never print or read those lines whole; search for section headers
  (`/* ---------- ... ---------- */`, `await perfMark('...')`) and read around them.
- Make targeted edits; don't rewrite large regions without need. Match the surrounding style: long lines, short comments that
  say why in plain English.
- After every change run `python3 tools/check.py` (Node.js needed). It catches syntax errors and broken data blocks; it doesn't
  render.
- Rendering can't be judged from code. Either capture screenshots headless (Playwright + Chromium with
  `--use-gl=swiftshader` or `--enable-unsafe-swiftshader`, load the page, wait for the sky to paint, click a `data-view` button,
  screenshot), or tell Matt exactly what to look at.
- Commit in small steps with clear messages; one feature or fix per commit.

## Assets

Raw downloads aren't in the repo (see `assets/SOURCES.md`). Processed textures are in `assets/processed/` and embedded in the
page. To add MegaKit pieces, use `tools/megakit_gltf_to_wt_models.py`; to rebuild moon textures, the two `bake_*` scripts.
Credit every new asset in the About section of the side panel and in `assets/SOURCES.md`.
