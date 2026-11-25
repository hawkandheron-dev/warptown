# Dreamscapes (working title)

A calmer companion to Warptown: a walkable copy of the Palace of Fine Arts rotunda (San Francisco, Bernard Maybeck, 1915) in
which each of the eight arches opens onto a different world, with a porch and a desk in each. It lives in `dreamscapes.html`,
separate from the game so `index.html` stays untouched. Same stack: one HTML file, Babylon.js 8.0.0 from jsDelivr, no build.

## How it works

- **The rotunda** is built in code to proportions measured from the CC BY photogrammetry scan (Azad Balabanian, Sketchfab),
  scaled so the dome's top is the published 162 ft (49.4 m): eight triangular piers (about 4 m wide at the inner tip, 11 m
  outside) with buttresses and paired red columns beyond; eight passages 6.8 m wide, about 10 m deep, with barrel vaults
  whose apex is 23.5 m up; an attic to 30 m, a drum to 37.7 m, a shallow coffered inner dome (springing at 27.9 m, apex
  36 m) and a taller outer shell. Measured by slicing the scan's mesh (plan cuts at several heights, radial sections through
  a passage and through a pier).
- **The arches** are stencil portals. Every world shares the rotunda's coordinates. Invisible arch-shaped masks write their
  arch's number into the stencil buffer; each world draws only where its number is. Step onto a porch and that world becomes
  the one you're in, and the rotunda is seen through the arch behind you. Worlds whose arch is off screen aren't drawn.
- **The worlds** are cheap on purpose: a sky shader, terrain with its light and haze baked into vertex colours, a porch, and a
  copy of the rotunda's shell. Motion comes from the shaders (twinkling stars, aurora, drifting clouds, the giant's bands).
- **Light** inside the rotunda comes from the eight worlds: a soft light outside each arch in that world's colour.
- **Choosing vistas.** Each vista is built in arch 0's frame and turned into place, so any vista can go in any arch. The
  Arches panel picks one per arch (by compass direction, north being the way you face at the start); the choice is kept in
  the browser's local storage. Candidate image-based vistas are listed in `docs/dreamscapes-vistas.md`.

## The worlds

The page loads its larger images from `assets/dreamscapes/` beside it (open it through a web server, e.g.
`python3 -m http.server`, or as the published artifact; browsers refuse WebGL textures from `file://`).

| Arch (default) | World | How it's made |
| --- | --- | --- |
| N | Eressea: Warptown's own sky (ESO Milky Way, the Horsehead photograph), green Ilmaren about 60° across, the rings as a disc opened into a tilted ellipse by lifting the eye above their plane (a dream liberty: Eressea sits in the plane) | Shader + Warptown's images |
| NE | Sahara at golden hour | Procedural |
| E | Amalthea: Jupiter 46° across (true size), Cassini map | Shader + Cassini map |
| SE | Europa, dreamed closer: Jupiter about 100° across with its bands upright, as the long lens in *Wanderers* makes it feel (true size from Europa is 12°) | Shader + Cassini map |
| S, SW, W, NW | Rogland (Milky Way), Table Mountain, misty pines, Lago d'Isola | Photographed 360° panoramas (Poly Haven) |
| picker only | Cape Hill, mossy forest, snowfield, Blouberg beach, Dikhololo night (panoramas); Buachaille Etive Mòr and the Black Cuillin (OS Terrain 50); Everest, aurora tundra, night sea, lagoon, misty forest, salt flat (procedural) | |

## Living panoramas (stage 1: no AI)

Each photographed panorama is drawn in layers by the sky shader:
- **Ground projection.** Below the horizon the photo is laid on a ground plane at the photographer's tripod height
  (1.7 m by default), seen from where the tripod stood (the porch's centre): the porch stands on the ground, with parallax.
- **Masks** (`mask_pano_*.png`, 1024 × 512: red sky, green water, blue plants). First passes come from
  `tools/make_pano_masks.py` (plain image analysis); correct them in the workshop.
- **Sky:** the photographed clouds sway a degree or so and change shape (bounded: hills and the sun stay put, since a
  clean sky plate to reveal behind travelling clouds needs AI inpainting); generated clouds drift, form and fade.
- **Water:** ripples sized in metres on the ground, the sky reflected with a Fresnel falloff, sun glitter.
- **Plants:** a slight stir. **Night:** the sky holds still.
- **Time of day:** scenes Poly Haven photographed at several hours from one spot (Kiara, Qwantani, Rogland, Aarfontein,
  Lakeside) cross-fade between their two nearest photos, with sun, light and masks following. The Arches panel's Time of
  day control follows your clock, runs a day in 20 minutes, or holds a fixed hour. `tools/fetch_panoramas.py` lines the
  photos up (Poly Haven turned each to keep the sun in one place; the tool cross-correlates the landscape to undo it) and
  anchors each set's highest sun at about 12:30, since some sets are stamped in local time and some in UTC.

## The Panorama Workshop (`tools/pano_workshop.html`)

On your computer, in the repo folder: `python3 -m http.server 8000`, then open
http://localhost:8000/tools/pano_workshop.html (Dreamscapes itself at http://localhost:8000/dreamscapes.html).
Pick a scene; paint the sky, water and plant masks (brush, eraser, fill-similar); click "Set facing" and then the part of the
view that should face out of the arch; tune cloud sway, new clouds, water ripples, plant sway and tripod height; Save.
In Chrome or Edge, "Choose repo folder" once and Save writes the mask and panos.json straight into assets/dreamscapes/;
other browsers download the two files instead. Commit them as usual.

## Later (stage 2, with AI on the Mac)

Depth maps (parallax, mist in valleys), automatic masks, clean sky plates so clouds can travel, filled tripod patches;
then an experiment turning one panorama into a 3D world (HunyuanWorld or World Labs Marble).

## The rotunda's surfaces and light

Triplanar-projected scanned textures with normal maps (travertine blocks on piers, walls and floor; smooth plaster in the
vaults, dome and columns). Light comes in through the arches in each world's colour, the floor bounces some back up, a
cheap ambient occlusion darkens corners and the tops of the vaults, the floor has a soft sheen, and a filmic tone curve
finishes it.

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
