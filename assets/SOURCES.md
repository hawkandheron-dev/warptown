# Asset sources and licences

Everything below is already embedded in `index.html`. The files in `assets/processed/` are the processed versions, kept so
they can be rebuilt or reused. Raw downloads are large and are not in the repo; get them from the sources below.

| Asset | Source | Licence / credit | Used for |
| --- | --- | --- | --- |
| Horsehead Nebula | T.A. Rector (NOIRLab/NSF/AURA) and Hubble Heritage Team (STScI/AURA/NASA) | Credit required (see the in-game credits) | System one's featured sky |
| Milky Way | ESO/S. Brunier, eso0932a | CC BY 4.0 | All-sky backdrop |
| Moon surface | NASA's Scientific Visualization Studio, CGI Moon Kit (https://svs.gsfc.nasa.gov/4720): `lroc_color_16bit_srgb_4k.tif`, `ldem_4.tif` | NASA media; credit NASA SVS | The sky moon (`tools/bake_moon_texture.py`) |
| Moon regolith | Poly Haven Moon collection: moon_meteor_01, moon_meteor_02, moon_footprints_01 (2K) | CC0 | Moon base ground and trails (`tools/bake_regolith.py`) |
| Moon dust and tracks | Poly Haven Moon collection: moon_dusted_03 (4 m tile), moon_track_01 (tyre), moon_track_02 (crawler), 2K | CC0 | Eressea base dust patches, rover ruts, excavator treads (`tools/bake_regolith_layers.py`, `WT_REGOLITH.dust/track/tread`) |
| The study dome's carpet and walnut | ambientCG Carpet012, Wood084A (512-1024 px) | CC0 | The study dome on Eressea (`tools/bake_study_textures.py`, `window.WT_STUDY`) |
| Moon boulders | Poly Haven Moon collection: moon_rock_01, _02, _03, _04, _06 (simplified, 512 px) | CC0 | Eressea base boulders (`tools/bake_moon_rocks.py`, `window.WT_MOONROCKS`) |
| Modular Sci-Fi MegaKit | Quaternius (quaternius.com) | CC0 | Ring pod interiors; moon base doors, steps, windows, vents, lights, decals, pipes, crates |
| Gym and hospital models | Low Poly Gym and Hospital packs by reodesuxz | See pack licence | Tether habitat gym and clinic |
| Furniture, kitchen, food | Kenney (kenney.nl), KayKit by Kay Lousberg | CC0 | Library, dining hall, galley |
| Trees | Textured Stylized Trees by Quaternius | CC0 | The Mandjet |

## The asset library (`assets/library/`, not in the game yet)

A stock of open-licence assets to draw on; see `assets/library/README.md` for what's there, the per-asset list in
`assets/library/manifest.json`, and how to fetch or rebuild it. When something from it goes into `index.html`, add a row above
and a line in the About section.

| Asset | Source | Licence / credit |
| --- | --- | --- |
| Moon regolith textures and moon rocks; metal, interior and prop textures; props, lamps, pipes, plants | Poly Haven (polyhaven.com) | CC0 |
| Spacecraft, metal, interior and overlay textures | ambientCG (ambientcg.com) | CC0 |
| Spacesuits (EMU, Z2), astronaut, helmet, RASSOR, Space Exploration Vehicle, Robonaut 2, Apollo LM, Viking, habitat demo unit, DSN dish, Canadarm, EVA tools | NASA 3D Resources (github.com/nasa/NASA-3D-Resources), simplified | NASA media guidelines: credit NASA; no NASA insignia or implied endorsement |
| 27 people and 48 animation clips | Microsoft Rocketbox Avatar Library (github.com/microsoft/Microsoft-Rocketbox), converted to GLB | MIT: "Copyright (c) 2020 Microsoft" (licence in `assets/library/characters/rocketbox/LICENSE.md`) |
| Moon elevation (LOLA, 16 ppd) and colour (LROC, 8K) | NASA Scientific Visualization Studio, CGI Moon Kit (https://svs.gsfc.nasa.gov/4720) | NASA media; credit NASA SVS |

## Dreamscapes: Highland terrain

- **OS Terrain 50** (Ordnance Survey), ASCII grid download for GB, May 2026 release. Open Government Licence v3.0.
  Attribution: "Contains OS data © Crown copyright and database right 2026". Baked by `tools/bake_os_terrain.py` into
  `assets/processed/ds_terrain.js` (Stob Dearg of Buachaille Etive Mòr, and Sgùrr Alasdair in the Black Cuillin; 12 km at
  50 m and 64 km at 100 m around each summit) and embedded in `dreamscapes.html`. The credit is shown in the Arches panel.

## Dreamscapes: the rotunda and Jupiter

- **"Palace of Fine Arts - San Francisco, CA"** by Azad Balabanian, Sketchfab, CC BY 4.0 (photogrammetry, 711k triangles;
  downloaded as the 1K-texture GLB). Used only as a measuring reference: the rotunda in `dreamscapes.html` is modelled in
  code to its proportions (scaled so the dome's top is the published 162 ft). The scan itself is not in the repo. Credited
  in the Arches panel.
- **Jupiter, Cassini true-colour portrait** (PIA02873, December 2000), NASA/JPL/University of Arizona, public domain.
  The disc is cropped to 1024 px and Europa's shadow painted out (`assets/processed/jupiter_cassini_disc.jpg`), embedded in
  `dreamscapes.html` and mapped onto Jupiter's near face in the Amalthea and Europa vistas.

## Dreamscapes: images loaded beside the page (`assets/dreamscapes/`)

- `jupiter_map.jpg`: Cassini global map of Jupiter, PIA07782, NASA/JPL/Space Science Institute, public domain (resized to 4096 × 2048).
  Replaces the earlier disc crop of PIA02873, which is no longer used.
- `milkyway.jpg`, `horsehead.jpg`: the same images Warptown's sky uses (ESO/S. Brunier Milky Way panorama; Horsehead Nebula by
  T.A. Rector (NOIRLab/NSF/AURA) and the Hubble Heritage Team (STScI/AURA/NASA)), both CC BY 4.0; the Horsehead resized to 2048 px.
- `pano_*.jpg` and `panos.json`: 76 full-sphere panoramas fetched and resized to 4096 × 2048 by `tools/fetch_panoramas.py`:
  69 Poly Haven HDRIs (tonemapped JPGs, CC0; authors in `panos.json`) and 7 ESO panoramas (CC BY 4.0; credits such as
  ESO/P. Horálek, ESO/Y. Beletsky, ESO/S. Brunier in `panos.json`). Each credit is shown in Dreamscapes when you face the arch.
  Also the time-of-day sets (Poly Haven, CC0): kiara_1–9, qwantani (13 hours), rogland (4), aarfontein (4), lakeside (4).
- `mask_pano_*.png`: sky / water / plant masks made by `tools/make_pano_masks.py`, editable in `tools/pano_workshop.html`.
- `travertine_*.jpg` (Poly Haven "Marble 01") and `plaster_*.jpg` (Poly Haven "Beige Wall 001"): diffuse and OpenGL normal maps at 1K, CC0.
- `ilmaren_from_eressea.jpg`: Warptown's own finished Ilmaren, rendered by the game headless from Eressea's base
  (`tools/capture_ilmaren.js`), mapped onto the giant in Dreamscapes' Eressea vista.
