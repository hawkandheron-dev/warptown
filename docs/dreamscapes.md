# Dreamscapes (working title)

A calmer companion to Warptown: a walkable copy of the Palace of Fine Arts rotunda (San Francisco, Bernard Maybeck, 1915) in
which each of the eight arches opens onto a different world, with a porch and a desk in each. It lives in `dreamscapes.html`,
separate from the game so `index.html` stays untouched. Same stack: one HTML file, Babylon.js 8.0.0 from jsDelivr, no build.

## How it works

- **The rotunda** is built in code from published figures (about 49 m to the top of the dome, about 49 m across, eight piers
  framing eight arches). Smaller proportions are by eye and should be checked against the scan below. The walls are 7 m
  thick, so each arch is a short coffered barrel-vaulted passage (the owner remembers them as "almost hallways"; with 7 m
  walls the outside comes to about 50 m across, which matches the published 160 ft).
- **The arches** are stencil portals. Every world shares the rotunda's coordinates. Invisible arch-shaped masks write their
  arch's number into the stencil buffer; each world draws only where its number is. Step onto a porch and that world becomes
  the one you're in, and the rotunda is seen through the arch behind you. Worlds whose arch is off screen aren't drawn.
- **The worlds** are cheap on purpose: a sky shader, terrain with its light and haze baked into vertex colours, a porch, and a
  copy of the rotunda's shell. Motion comes from the shaders (twinkling stars, aurora, drifting clouds, the giant's bands).
- **Light** inside the rotunda comes from the eight worlds: a soft light outside each arch in that world's colour.
- **Choosing vistas.** Each vista is built in arch 0's frame and turned into place, so any vista can go in any arch. The
  Arches panel picks one per arch (by compass direction, north being the way you face at the start); the choice is kept in
  the browser's local storage. Candidate image-based vistas are listed in `docs/dreamscapes-vistas.md`.

## The worlds (first pass)

| Arch | World | State |
| --- | --- | --- |
| 0 | Eressea: Ilmaren 2.02 radii away (about 60° of sky), the rings edge-on as a line because the moon sits in their gap, a nebula | First pass; replace with a panorama captured from the game |
| 1 | Sahara at golden hour | First pass |
| 2 | Amalthea: Jupiter 46° across from 2.54 of its radii, the Great Red Spot, Io's shadow; red rock, a horizon about 500 m away | First pass |
| 3 | Europa, after the "Europa View" scene in Erik Wernquist's *Wanderers*: Jupiter 12° across (true size), Io's shadow on it; ice with reddish cracks. Zoom (scroll, + / −) frames it as a long lens would | First pass |
| 4 | The lagoon at dusk (where the real Palace's own view would go) | Placeholder |
| 5 | Everest summit, above a cloud sea | First pass |
| 6 | The Black Cuillin: Sgùrr Alasdair, Skye, at sunset | Real terrain (OS Terrain 50) |
| 7 | Buachaille Etive Mòr: Stob Dearg over Rannoch Moor, a November afternoon | Real terrain (OS Terrain 50) |
| (spare) | Aurora tundra, night sea, misty forest, salt flat | Placeholders, still in the picker |

## Real terrain

The Highland vistas use Ordnance Survey's free 50 m elevation grid, baked by `tools/bake_os_terrain.py`. Each arch looks
along a chosen bearing (`faceAz`); the ground is levelled only within 60 m of the summit for the building, and the
Earth's curvature (with the usual refraction allowance) lowers the far hills. Lochs are found as flat patches in the grid.
The same bake works for any British hill; elsewhere, the free global Copernicus 30 m model would do the same job.

## Ideas noted for later

- One arch that opens onto more architecture instead of a landscape: corridors, stairs and bridges in the manner of
  Piranesi's *Carceri*.

## Next

1. Check proportions against the CC BY photogrammetry scan: "Palace of Fine Arts - San Francisco, CA" by Azad Balabanian on
   Sketchfab (711k triangles, 8K texture). It needs a Sketchfab account to download. Credit it if any of it is used.
2. Real materials (Poly Haven plaster and stone), Corinthian capitals, the frieze and the weeping-maiden planters.
3. Eressea from the game itself: render Warptown's moon base headless into a 360° panorama.
4. Earth panoramas (Poly Haven HDRIs where they exist) for the Sahara and others; Everest needs a sourced or painted one.

## Checking

`node tools/dream_shots.js` renders every view in the page's `VIEWS` to `shots/dream/` (headless Chromium, SwiftShader).
`--size 390x844 --out shots/dream-phone` for a phone.
