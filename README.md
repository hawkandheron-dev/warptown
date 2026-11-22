# Warptown

A hard sci-fi management sim in the browser: an expedition comes through a wormhole to the outer edge of a blue-green gas
giant's rings and has to build, from local material, everything it needs, ending with the generator that opens the next
wormhole. You can also walk around what you've built in first person.

The whole game is one file, `index.html`: vanilla JavaScript and Babylon.js 8.0.0 (loaded from jsDelivr), with every model and
texture embedded. No build step.

## Running it

Open `index.html` in a desktop browser with WebGL 2, or serve the folder (`python3 -m http.server`) and open
http://localhost:8000. The first load paints textures for a few seconds; the gas giant's layers fill in over about 10 s.

**Deploying.** Cloudflare Workers Builds publishes `main` on every merge. `.assetsignore` keeps the published site to the game
itself (`index.html`); the asset library, tools and docs stay in the repo only.

**Controls.** The side panel has camera views (grouped by area), walks, the campaign and the sector's pieces. Drag to orbit,
scroll to zoom, click a label to fly there. Walking: W/A/S/D or arrows, mouse to look, Space to jump, B for the hoverbike in
the Mandjet. P shows performance; F is full screen. "Capture review sheet" grabs 15 fixed views.

## What's in it

- **The sector:** main station (spinning pod ring, counter-rotating tether habitat with library, gym, clinic, garden and dining
  hall), the Welcome Station and its relay line, the wormhole, two asteroids (a mine with walking crawlers; a tunnel
  entrance), 2,200 ring-rubble rocks, shuttles, tugs, commuters and haulers on scripted routes.
- **The Mandjet:** a 4.8 km rotating cylinder habitat with farmland, trees, mills, trams, freight, elevators and robots.
- **Industry and fuel:** the foundry; the ice works and ice haulers cutting blocks from icy moonlets; the helium-3 depot and
  scoopers diving into the giant (dive streaks show on its cloud tops).
- **Ilmaren, the gas giant:** a sea-green cloud deck, one blue-green storm with Great Red Spot-style flows, white cirrus streaks, a
  filtered ring shadow, haze and limb darkening; the rings with a wide gap.
- **Eressea, the moon:** an airless 0.1 g moon (1,062 km radius) in the rings' gap, surfaced from NASA lunar data. Its base: modular
  habitat, launch pad and lander, helium-3 plant, excavators and rover, solar farm, trails, scanned boulders, dust patches and vehicle tracks; a study dome (a library under a geodesic glass roof of hexagonal panels, with Ilmaren overhead), walkable through its airlock; walkable at 0.1 g with the giant
  filling a third of the sky.
- **Economy and campaign:** rent, upkeep and trip pay; a campaign builds the sector piece by piece; a helium-3 stockpile.
- **Mothballed:** the hazy moon Aman with its space elevator, and the cavern colony (code kept, switched off).

## Repository layout

| Path | What |
| --- | --- |
| `index.html` | The game |
| `CLAUDE.md` | Working notes for Claude Code |
| `docs/design.md` | The game design (premise, wormhole rules, fuel, systems, endgame, build order) |
| `docs/roadmap.md` | The next project: travel between the sector and Eressea |
| `docs/architecture.md` | How `index.html` is organised, and lessons learned about the renderer |
| `docs/prompts.md` | Starting prompts for Claude Code and for a new claude.ai chat |
| `tools/check.py` | Syntax and data-block check (needs Node.js) |
| `tools/bake_moon_texture.py`, `tools/bake_regolith.py` | Rebuild the moon textures from the raw downloads |
| `tools/megakit_gltf_to_wt_models.py` | Convert MegaKit glTF pieces into the page's model format |
| `assets/processed/` | The processed textures that are embedded in the page |
| `assets/SOURCES.md` | Where every asset came from, and its licence |

## Credits

Horsehead Nebula: T.A. Rector (NOIRLab/NSF/AURA) and Hubble Heritage Team (STScI/AURA/NASA). Milky Way: ESO/S. Brunier (CC BY
4.0). Moon surface: NASA's Scientific Visualization Studio, CGI Moon Kit. Moon regolith: Poly Haven (CC0). Models: Quaternius
Modular Sci-Fi MegaKit and Textured Stylized Trees (CC0), Kenney (CC0), KayKit, Low Poly Gym and Hospital packs by reodesuxz.
See `assets/SOURCES.md`.
