# Asset library

A curated stock of open-licence textures, models, characters, animations and moon data for Warptown, gathered so the game can
draw on it later. Nothing here is in the game yet. All of it loads in Babylon.js 8 (checked headless: every model and character
in this folder loads and renders without errors).

**Read this first: the 16 MB budget.** The game is one HTML file with everything embedded as base64 (a third bigger than the
file itself), and it must stay under 16 MB to publish as a claude.ai artifact; it's 9.7 MB now. This library is about 360 MB. It
is a menu, not something to embed wholesale: one character is 2-3 MB (about 3.5 MB embedded), a 2K texture set 2-4 MB. For the
game, pick a few things and shrink them: 1K or 512 px textures for most surfaces (a 1K set is about a quarter the size of a 2K
one), and one or two characters re-converted at 512 px for crowds (see "Characters" below).

| Folder | What | Size | Licence |
| --- | --- | --- | --- |
| `textures/` | 64 PBR materials at 2K: 15 moon regolith sets, 32 spacecraft and metal, 17 interior and wear overlays | 168 MB | CC0 (Poly Haven, ambientCG) |
| `models/` | 36 Poly Haven models (7 photoscanned moon rocks, industrial props, lamps, plants) and 16 NASA models (spacesuits, RASSOR, a crew rover, Robonaut, landers) | 81 MB | CC0 (Poly Haven); NASA media guidelines (NASA) |
| `characters/rocketbox/` | 27 rigged people and two animation packs (24 clips each, female and male) | 82 MB | MIT (Microsoft Rocketbox), see its `LICENSE.md` |
| `moon/` | LOLA elevation at 16 pixels per degree, LROC colour at 8K | 28 MB | NASA (credit NASA SVS) |
| `previews/` | Contact sheets of everything (open these first) | | |

`manifest.json` lists every texture and model with its source and what it was picked for; `tools/fetch_library.py` downloads
them again (or at another resolution: change `res` and run with `--force`). The characters are rebuilt with
`tools/rocketbox_to_glb.py` and `tools/rocketbox_anims_to_glb.py` (Blender's Python; instructions at the top of each).

**Crediting.** When anything from here goes into `index.html`, add it to the About section of the side panel and to
`assets/SOURCES.md` (CC0 needs no credit, but the project credits everything). Rocketbox's MIT licence requires its notice:
"Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT licence". NASA: credit "NASA", and don't use NASA's
insignia or suggest NASA endorses the game.

## Textures

Every material has the same files, so any of them loads the same way:

| File | Contents |
| --- | --- |
| `<id>_color.jpg` | Base colour (sRGB) |
| `<id>_normal.jpg` | Tangent-space normal map, OpenGL convention (+Y), as glTF and Babylon expect |
| `<id>_arm.jpg` | Packed: red = ambient occlusion, green = roughness, blue = metalness (glTF's layout) |
| `<id>_disp.jpg` | Height (most sets): parallax mapping, or terrain displacement |
| `<id>_opacity.png` | Alpha, where the surface has holes (walkways, grates) |

In Babylon:

```js
const t = (id, k) => new BABYLON.Texture(`assets/library/textures/${id}/${id}_${k}`, scene); // or a data URL once embedded
const m = new BABYLON.PBRMaterial(id, scene);
m.albedoTexture = t(id, 'color.jpg'); m.bumpTexture = t(id, 'normal.jpg');
m.metallicTexture = t(id, 'arm.jpg'); m.useAmbientOcclusionFromMetallicTextureRed = true;
m.useRoughnessFromMetallicTextureGreen = true; m.useMetallnessFromMetallicTextureBlue = true; m.metallic = 1; m.roughness = 1;
```

(The architecture notes apply: PBR under the 4.2-intensity star overexposes; expect to tune `albedoColor` or exposure.)

**Moon** (`previews/textures_moon.jpg`): Poly Haven's whole Moon collection that suits the base, made from scans of a lunar
regolith simulant. Today's ground uses three (`moon_meteor_01/02`, `moon_footprints_01`, baked). For a less samey surface: mix
two or three at different scales by distance (`moon_flat_macro_01` / `moon_macro_01` right underfoot, `moon_01`-`04` and the
`dusted` sets in the middle distance, the `meteor` sets for craterlets), and use the tracks (`moon_track_01` wheels,
`moon_track_02` crawler treads, `moon_track_04` narrow tyres) and footprints along routes.

**Spacecraft and metal** (`previews/textures_spacecraft_and_metal.jpg`): the MLI insulation blankets (`Foil001` silver,
`Foil002` gold Kapton) are the most "real spacecraft" surfaces there are; solar cells; clean riveted and seamed hull plates;
hexagonal and octagonal deck plates; walkway gratings with cut-out alpha; perforated sheet; tread plate; eleven bare metals
(brushed, anodised, gold, copper, galvanised, polished, worn). Two painted metals for hazard parts. Rust is left out on purpose:
it needs oxygen and water, so it's wrong outside (it might suit a damp corner of a habitat).

**Interior and overlays** (`previews/textures_interior_and_overlays.jpg`): white and grey plastics, rubber, acoustic foam,
ceiling panels, carpet, seat leathers, pipe, and concrete standing in for sintered-regolith blocks. The scratches,
fingerprints, smears and grime are overlays: multiply them into a clean material's roughness (or use them as a detail map) so
surfaces stop looking computer-new.

## Models

All are single `.glb` files in metres, Y up (`previews/models_polyhaven.jpg`, `previews/models_nasa.jpg`).

**Poly Haven** (CC0, photoscanned or modelled from real objects): seven **moon rocks** (scanned lunar-simulant rocks, 0.1-0.2 m
as shipped: scale them up freely, 1 m to 10 m boulders read well), a boulder and a rock; modular **pipes, air ducts and cable
runs**; shelving, tool chest, power and utility cabinets, floodlights, wall and hanging lamps, a security camera, drill press,
vice, ladder, drum, boxes; a desk lamp and armchair; plants and planter boxes for the garden; and a vintage spacecraft
instrument. `potted_plant_01` is 176,000 triangles (close-ups only); the rest are 2,000-95,000.

**NASA 3D Resources** (github.com/nasa/NASA-3D-Resources): NASA's files are CAD-level (RASSOR was 2 million triangles) and
Draco-compressed (Babylon would need a decoder from Babylon's own CDN, which the game doesn't load), so `fetch_library.py`
decodes, simplifies and caps textures at 2,048 px with glTF-Transform. Fixes applied, all recorded in the manifest:

- Several came in inches or feet; they're scaled to metres (a `scale_to_metres` node at the root).
- NASA's exports mark opaque surfaces as fully transmissive (clear glass), which renders them dark; that is removed.
  Partial transmission (real glass) is kept.

Known quirks:

- `nasa_emu_spacesuit`: a flat brown card stands beside the suit (it's in NASA's file, a solid textured piece). Hide the piece
  whose material is `EMU:emusuit21_emusuit5_jetpack2SG`.
- `nasa_habitat_demo_unit_1`: carries the NASA logo and a US flag; repaint those before use.
- `nasa_apollo_lunar_module` is about two-thirds real size (scale 1.46 for true size); `nasa_orbital_replacement_unit`'s units
  are unclear (scale to suit).
- `nasa_rassor_excavator` is still 145,000 triangles (CAD parts resist simplifying): fine for one hero machine, too heavy for a
  fleet without a lower-detail version.
- Left out: Gateway (66 MB), the ISS interior (a large multi-part archive), the full-detail ISS.

## Characters (Microsoft Rocketbox, MIT)

27 people (`previews/characters_rocketbox.jpg`): engineers in coveralls and hi-vis, medical staff in scrubs and coats, two
pilots, a chef (dining hall), a gardener (garden), sportswear (gym), security, and a dozen everyday adults, of mixed ages and
ethnicities. Each is about 8,000 triangles on an 80-bone skeleton with 1K textures (body, head, and a hair/eyelash layer cut out
with alpha), 1.4-3.3 MB. That's about Half-Life 2 / early-2010s game quality, with good faces. Left out: military camouflage,
police, fire, children and swimwear; add any with `tools/rocketbox_to_glb.py` (the full library is 115 people).

For crowds, re-convert at 512 px (`... <out.glb> 512`, about a third of the size); for a close-up hero, 2048.

**Animations** (`animations_female.glb`, `animations_male.glb`): idles, talking, listening, looking around, walking (slow,
normal, fast), running, starting and stopping, 90° turns, sitting down and standing up, seated idles at a chair and a table,
working at a bench and a desk, checking documents, drinking, waving, crouching. Walks and runs are in place (the game moves the
character). Only bone rotations are kept (plus the hips' position), so any clip fits any character. Rocketbox has 417 clips in
all; `tools/rocketbox_anims_to_glb.py` packs any of them.

Playing a clip on a character in Babylon (by node name):

```js
const pack = await BABYLON.SceneLoader.LoadAssetContainerAsync('', 'animations_female.glb', scene); // load once
const who = await BABYLON.SceneLoader.ImportMeshAsync('', '', 'Medical_Female_01.glb', scene);
const nodes = {}; who.meshes[0].getDescendants(false).forEach(n => { nodes[n.name] = n; });
const src = pack.animationGroups.find(g => g.name === 'f_walk_neutral_01'), clip = new BABYLON.AnimationGroup('walk', scene);
for (const ta of src.targetedAnimations) if (nodes[ta.target.name]) clip.addTargetedAnimation(ta.animation, nodes[ta.target.name]);
clip.start(true);
```

Hard sci-fi note: these are motion-captured at 1 g. At the moon base (0.1 g) people would walk slowly and lope; slowing a walk
down and adding a bounce, or using the run at half speed, gets closer. Spacesuits for EVA come from the NASA models (the EMU,
the Z2 prototype, and a suited astronaut figure); Rocketbox has none.

## Moon data

- `moon/lola_ldem_16ppd_halfmetres.png`: LOLA elevation, 5,760 × 2,880 (16 pixels per degree), 16-bit greyscale. Each value is
  height in half-metres above a radius of 1,727.4 km (metres = value ÷ 2; the reference radius is the real Moon's 1,737.4 km
  less 10 km). On Warptown's moon (1,062 km radius) one pixel is about 1.2 km. For roadmap step 3 (whole-sphere terrain at range);
  the 64 ppd version (500 MB) is too big to keep here and can be fetched from NASA SVS 4720 for a region if needed.
- `moon/lroc_color_8k.jpg`: the LROC colour mosaic at 8,192 × 4,096, for the moon seen from orbit and on the way down (the sky
  moon uses a 2K bake today).

Both from NASA's Scientific Visualization Studio, CGI Moon Kit (https://svs.gsfc.nasa.gov/4720).
