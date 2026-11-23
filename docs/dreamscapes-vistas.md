# Dreamscapes: candidate vistas

A working list of high-resolution images and 360° environments that could sit behind an arch. Licences were checked on the
source pages in November 2026 where noted; re-check each one before shipping it, and credit every image in the page's About
text and in `assets/SOURCES.md`.

## How a flat image becomes a vista

The arch helps here. You only ever see a world through a 10 m opening, or from its porch, so a flat image doesn't need to
cover the whole sky: a curved backdrop filling roughly 120° × 70° in front of the porch is enough, with the procedural star
field and sky shader carrying on behind and around it so its edges never show. Options, cheapest first:

1. **Backdrop.** The image on a large curved panel a few kilometres out, behind a procedural foreground (moon rock, a
   balcony in space, a crystal plain). No depth, but from a fixed porch it reads as sky.
2. **Layers for parallax.** Separate the stars from the nebula (star removal, as astrophotographers do), put the stars on a
   far layer and the gas on one or more nearer layers, so the view shifts slightly as you walk across the porch.
3. **Depth from the image.** A depth-estimation model (Depth Anything and similar) turns brightness and structure into a
   rough depth map; the nebula becomes a displaced mesh you can lean around. Plausible, not scientific.
4. **Volumetric.** Treat the image as density and ray-march it as glowing gas. The most convincing up close, and the most
   expensive in a browser; one arch at a time at most.

Upscaling is mostly unnecessary: the Webb and Hubble images below are 9,000–70,000 px wide, far more than an arch needs.
The problem is size. A published page is capped at 16 MB, with up to 15 MB per extra image file, so each vista would ship
as its own file (a downsampled 8K JPEG is about 5–10 MB), loaded only when its arch is shown.

## Space: James Webb Space Telescope

Source pages on [esawebb.org](https://esawebb.org/images/archive/top100/). ESA/Webb images may be reused without charge with
the credit kept as given (licence stated as CC BY 4.0). Largest originals via the page's "Fullsize Original" link.

| Image | ID | Size (px) | Credit | Why |
| --- | --- | --- | --- | --- |
| "Cosmic Cliffs" in the Carina Nebula | weic2205a | 14,575 × 8,441 | NASA, ESA, CSA, and STScI | The obvious first choice: a mountain range of gas with a horizon of its own; landscape format suits an arch |
| Tarantula Nebula | weic2212a | 14,557 × 8,418 | NASA, ESA, CSA, and STScI | Dense, colourful, a cavern-like centre |
| Pillars of Creation (full view, NIRCam) | weic2216b | 8,423 × 14,589 | NASA, ESA, CSA, STScI; J. DePasquale, A. Koekemoer, A. Pagan (STScI) | Tall format fits a tall arch exactly |
| Pillars of Creation (MIRI) | weic2218a | see page | NASA, ESA, CSA, STScI | A ghostly, dusty version of the same scene: a "night" variant |
| Helix Nebula (NIRCam) | weic2601a | 11,124 × 8,064 | NASA, ESA, CSA, STScI, A. Pagan (STScI) | An eye in the sky: a strong single centrepiece |
| Southern Ring Nebula | weic2207a | see page | NASA, ESA, CSA, and STScI | The design doc already names it for a later system |
| Star-forming region IC 348 | weic2619a | see page | see page | Current #1 of ESA/Webb's top 100 |
| Lion Nebula | weic2616a | 3,505 × 3,505 | NASA, ESA, CSA, STScI; A. Pagan (STScI) | Smaller; fine as a far layer |
| Carina Nebula jets | carinanebula3 | see page | see page | Alternative Carina view |
| Webb's First Deep Field | weic2209a | see page | NASA, ESA, CSA, and STScI | Thousands of galaxies: a "void" vista |

## Space: Hubble Space Telescope

Source pages on [esahubble.org](https://esahubble.org/images/archive/top100/). ESA/Hubble images are released under
[CC BY 4.0](https://esahubble.org/copyright/) with clear credit.

| Image | ID | Size (px) | Credit | Why |
| --- | --- | --- | --- | --- |
| Andromeda Galaxy, PHAT mosaic | heic1502a | 69,536 × 22,230 | see page | A galaxy spread across the sky; panoramic format |
| Andromeda, panoramic view (2025) | heic2501a | 42,208 × 9,870 | see page | Same, newer and wider |
| Carina Nebula mosaic, "Star birth in the extreme" | heic0707a | 29,566 × 14,321 | see page | Huge, 2:1, close to panorama shape already |
| Orion Nebula | heic0601a | 18,000 × 18,000 | NASA, ESA, M. Robberto (STScI/ESA), … (full line on page) | Classic; square, very large |
| "Tapestry of Blazing Starbirth" (NGC 2014/2020) | heic2007a | 17,043 × 11,710 | NASA, ESA, and STScI | Reef-like; the 30th-anniversary image |
| Westerlund 2 | heic1509a | 8,919 × 6,683 | NASA, ESA, the Hubble Heritage Team (STScI/AURA), A. Nota (ESA/STScI), … (full line on page) | Fireworks of stars over gas |
| Pillars of Creation (2015, visible) | heic1501a | 6,780 × 7,071 | NASA, ESA/Hubble and the Hubble Heritage Team | Pairs with the Webb version: same place, two eyes |
| Lagoon Nebula | heic1808a | 4,782 × 6,028 | NASA, ESA, STScI | Tall format |
| Whirlpool Galaxy (M51) | heic0506a | 11,477 × 7,965 | see page | A face-on spiral hanging in the sky |
| Horsehead Nebula (infrared) | heic1307a | 2,704 × 2,826 | NASA, ESA, and the Hubble Heritage Team (AURA/STScI) | Warptown's own system-one sky; small, so a far layer |
| "Mystic Mountain" (Carina) | heic1007a | 2,104 × 1,937 | NASA, ESA, M. Livio and the Hubble 20th Anniversary Team (STScI) | Small but iconic |

## The whole sky

| Source | Size | Licence | Use |
| --- | --- | --- | --- |
| [NASA SVS Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851) | 4K to 64K equirectangular (EXR; 64K is 3.8 GB) | NASA; credit requested, check the page | The real star field behind any space vista, in true positions (1.7 billion stars from Hipparcos, Tycho and Gaia) |
| [ESO: Panoramic Paranal perspective](https://www.eso.org/public/images/jml_pna_eso_21-cc_eq/) | up to about 26,000 × 13,000 equirectangular (several Paranal spheres; check which) | ESO images are normally CC BY 4.0; check the page | A complete Earth night vista: the Atacama under the Milky Way |
| [ESO: ALMA under the Milky Way](https://www.eso.org/public/images/uhd-img2534pv2-cc-eq-extended/) | 19,370 × 9,685 equirectangular | as above | High desert at 5,000 m with the galactic centre overhead |
| [ESO: Immersive Paranal world](https://eso.org/public/images/uhd_vlt_circular_cc_eq) | 20,778 × 5,483 (360° × 95°) | as above | |

## Other worlds

| Source | Size | Licence | Use |
| --- | --- | --- | --- |
| [Perseverance at Airey Hill, Mars](https://www.jpl.nasa.gov/images/pia26080-perseverances-360-degree-view-from-airey-hill/) (PIA26080) | 94,000 × 25,328, 360° | NASA/JPL-Caltech, public domain | A Mars arch, standing in Jezero Crater |
| [Perseverance at Bright Angel](https://www.jpl.nasa.gov/images/pia26369-perseverance-captures-bright-angel-in-360-degrees/) (PIA26369) | 53,970 × 13,199, 360° | NASA/JPL-Caltech/ASU/MSSS | |
| [Curiosity at Nevado Sajama](https://www.jpl.nasa.gov/images/pia26696-curiosity-captures-a-360-degree-view-at-nevado-sajama/) (PIA26696) | about 1.8 GB | NASA/JPL-Caltech/MSSS | |
| Apollo surface panoramas ([Apollo Lunar Surface Journal](https://www.nasa.gov/history/alsj/)) | varies | NASA, public domain | The real Moon, with Earth in the sky (Apollo 17's Taurus-Littrow is the most dramatic). Not yet checked |

Rover panoramas are stitched cylinders, usually not full spheres: the sky above the top edge is missing and would be filled
by the sky shader (Mars's butterscotch sky is easy to paint).

## Earth: 360° HDRIs

[Poly Haven](https://polyhaven.com/hdris): every asset is CC0 (no credit required, though we'll credit anyway). These are
full spheres with real light, so they can also light the porch.

| HDRI | Max size | For |
| --- | --- | --- |
| `goegap`, `goegap_road` | 16K, 24K | Desert (Namaqualand); stand-in for the Sahara |
| `klippad_dawn_1`, `klippad_sunrise_1` | 24K | Desert mountains at dawn |
| `nowhere_road` | 24K | Empty desert plain |
| `lago_disola` | 20K | Alpine lake, ice and snow: the closest free stand-in for a summit |
| `horn-koppe_snow`, `pisztyk`, `passendorf_snow` | 30K | Snowfields |
| `drakensberg_solitary_mountain`, `fouriesburg_mountain_lookout`, `qwantani_dusk_2` | 24K | Mountain lookouts |
| `kloppenheim_02_puresky`, `kloppenheim_07_puresky` | 24K | Clear night skies (good under an aurora layer) |
| `blue_lagoon_night`, `blouberg_sunrise_1`, `pink_sunrise` | 16K | Sea at night, sea at sunrise |

No free summit-of-Everest sphere has turned up yet, and the mountain needn't be Everest. Poly Haven has nothing from
Scotland (its nearest are the Dublin hills: `ticknock_02`, a moorland hilltop). Wikimedia Commons has wide Scottish strips
but no full spheres found so far: "Glen Coe Panorama.png" (30,000 × 7,765) and Stefan Krause's "Isle Of Skye A863 The
Cuillins.jpg" (9,968 × 4,571); licences not yet checked.

The stronger route for a Highland arch is real terrain: [OS Terrain 50](https://docs.os.uk/os-downloads/height-and-imagery/os-terrain-50)
is Ordnance Survey's free 50 m elevation grid of Great Britain (Open Government Licence, about 157 MB for the whole
country, no registration). Built with the existing terrain renderer, a porch could stand on a real summit with the real
glens, lochs and ridges around it. Candidates: Buachaille Etive Mòr over Rannoch Moor and Glen Coe; Ben Nevis
(1,345 m, often above a cloud inversion); Sgùrr Alasdair in the Black Cuillin of Skye, with the sea and the Small Isles.
The same approach works anywhere with the free global Copernicus 30 m elevation model.

## Not yet searched

- Piranesi's *Carceri d'invenzione* plates (public domain, 1761) as reference for an arch that opens onto more corridors.
- The real view from the Palace of Fine Arts (the lagoon and colonnade): Poly Haven has no San Francisco HDRI; a
  photographer's CC-licensed sphere, or one we shoot.
- Undersea, cloud-top (a gas giant's atmosphere from inside) and aurora-from-orbit (ISS photography is public domain).
