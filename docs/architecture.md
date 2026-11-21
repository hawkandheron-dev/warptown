# How index.html is put together

Everything lives in one HTML file: markup and CSS for the side panel, a few `<script>` blocks of embedded data, Babylon.js 8.0.0
from jsDelivr, and one large main script (one async function) that builds the scene in order. `await perfMark('...')` lines
mark the build phases; `/* ---------- Title ---------- */` comments mark sections. Search for those headers to navigate.

## Embedded data (`<script>` blocks before Babylon)

- `window.WT_MODELS` — furniture, equipment and MegaKit pieces: `{ meta, blob, tex }`. `meta[name]` describes each model's
  parts (offsets into the base64 `blob`); `tex` holds trim/decal textures as data URLs. Read by `templateMeshes(name, tag)`
  and `modelMatTex(key)`. Add pieces with `tools/megakit_gltf_to_wt_models.py`.
- `window.WT_MOON_TEX` — the sky moon's surface (NASA CGI Moon Kit, relief baked for its fixed sun).
- `window.WT_REGOLITH` — `{ near, far, steps }`: the moon base's ground textures (Poly Haven, relief baked).
- Earlier blocks hold other images (nebula, Milky Way, etc.).

## Main script, in build order (approximate)

| Section | What it does |
| --- | --- |
| Engine and scene | Engine, ArcRotateCamera `camera`, lights (`sun` is the star; `fill`, `rim`), DefaultRenderingPipeline (HDR, ACES, bloom), glow layer |
| Noise, textures, materials | `fbm3`, `hash3`, procedural textures, the material table `M` (PBR via `pbr()`, emissive via `glow()`) |
| Parts kit | `assemble(k => ..., rng(seed))` builds merged meshes from primitives: `k.seg`, `k.box`, `k.ball`, `k.ring`, `k.lathe`, `k.truss`, `k.radiator`, `k.dish`, `k.port`, `k.tank`, `k.module`, `k.engines`, `k.rcs`, `k.navLights`, `k.inFrame(pos, rot, fn)` |
| Ships | `ROLES` (shuttle, tug, hauler, ice hauler, scooper, lander, commuter...) built by `buildShip(roleKey, seed)` → `{ root, meshes, thr, burn() }` |
| Station, tether habitat, pods, Mandjet, wormhole, robots | The sector's structures and their interiors |
| Ships with scripted routes | `Mover` class: a cycle of legs (`from/to/dur`, `turn/face`, `jets`, `burn`, `status`, `onStart/onEnd`); `transit(a, b, label)` builds burn–coast–flip–brake legs |
| Labels, views | HTML labels over the scene; `VIEWS[name]` camera targets (`r/target`, or `eye/up/target` for tilted frames) wired to `data-view` buttons |
| First person | `fp` object: rooms (`rooms.deck`, pods, `rooms.cyl` the Mandjet, `rooms.aman`, `rooms.moon`), walking, jumping, spin gravity, hoverbike |
| Aman (mothballed) | The Titan-like moon's summit: a terrain tile far from the sector |
| The moon base | `MOON_O`, `moonFrame` (up = the site's vertical), `moonH(x, z)` terrain, `buildMoon()` (built on first visit), `updateMoon()` per frame, `skyEye` (how the sky is drawn from the base) |
| Sector as data | `SECTOR` pieces (built flags), `PARTS`, `CENTERS`, `PROJECTS` (campaign), `PIECE_ECON`, `TRIP_PAY`, `movers` |
| Ring rubble, ice works, helium-3 depot | World-space pieces near the sector; `DIVES` drive the scooper dive streaks |
| Loop, performance, review capture | Render loop, perf readout (P) and benchmark, the review-sheet capture (15 fixed views) |
| High-fidelity sky | Star field, nebula, the gas giant and its layers, rings, the sky moon (see below) |

## The sky stage (the gas giant, its layers, the rings, the sky moon)

Distant bodies "ride with the camera": each frame the giant is placed at the camera position plus a fixed offset
(`GG_DIR * GG_DIST - RING_N * skyRingH(cp)`, or `skyEye.off` at the moon base), sized so its angle on the sky is right.
In the giant's frame (`ringQuat`: X = RING_N × GG_DIR0, Y = RING_N, Z = GG_DIR0), latitude/longitude follow
`x = cos la cos lo, y = sin la, z = cos la sin lo`.

Layers over the giant, in draw order (`alphaIndex`), all `disableDepthWrite`, 1% of the radius above the cloud tops:
1 cloud deck (unlit, light painted in by `litS`), 2 the storm (PBR), 3 grey/white cloud streaks and cirrus bands (deck
material), 4 the ring shadow (filtered high-res patch), 5 limb darkening, 6 haze rim (both baked per vertex by `bakeRim` for the
current eye). Patches are painted progressively by `paintJobs` (5 ms a frame) through `makePatch(...)`.

## Hard-won lessons (read before changing rendering)

- **StandardMaterial clamps light to 1 before multiplying the texture.** With the star at intensity 4.2, a lit StandardMaterial
  surface goes flat white and loses its colour tint; dim textures go grey rather than darker colour. For controlled colour,
  use an unlit material and paint the light in, or keep `diffuseColor × light` under 1.
- **`disableLighting` StandardMaterial shows its texture only through the emissive term.** Set `emissiveColor` to white and
  `diffuseColor` to black, or it renders black.
- **`opacityFresnelParameters` adds to the material's alpha.** With alpha 0.8 and left white / right black it makes an 80% veil,
  not a rim. Bake rim alpha into vertex colours instead (`bakeRim`).
- **Depth precision.** Layers less than ~1% of the giant's radius above its surface z-fight (worse with a 0.05–0.2 m near plane
  while walking). Keep them 1% out.
- **Float precision.** Positions beyond ~100 km from the origin jitter (130 km gave ~1.5 cm steps). The moon base sits at
  30 km; while there, camera reach is cut to 20 km so the sector isn't drawn.
- **Winding.** Ground grids built as `I.push(a, b, c, b, d, c)` (b = +x neighbour, c = +z neighbour) face up in these frames;
  the other way is culled from above.
- **PBR on the sector's giant is overexposed** (albedo 0.32 under the 4.2 star); the visible look comes from the overlay deck.
- **glTF → Babylon:** mirror z and reverse winding (the converter does this).

## Verifying changes

`python3 tools/check.py` checks the main script parses and the data blocks are intact. It doesn't render. The project has relied on
screenshots and review sheets from the browser for visual checks; a headless Chromium (Playwright with SwiftShader WebGL) can load
the page and capture fixed views if you want automated screenshots.
