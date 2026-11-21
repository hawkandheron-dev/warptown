# Warptown: game design

*Exported from the Claude Doc (https://claude.ai/artifact/X2cNBePBvtmj2Vxgvw9JVk) on Nov 20, 2026. Two embedded diagrams (the core loop and the tech tree) are not included. The "what exists today" table is out of date: see the README for the current build.*

## Premise and goal

The goal is to find an Earth-like planet or moon and found a colony there, by chaining wormhole jumps from system to system. Humanity can open wormholes but can only aim them loosely, and nothing large can pass through. So in every system the expedition must build, from local material, everything it needs: habitats, industry, and finally the generator that opens the next wormhole.

The game is a management sim, with an optional first-person mode for walking and flying through what you've built. Its tone is hard science fiction: real orbital mechanics and spin gravity, with one invented physics rule each for wormholes and their fuel, applied consistently.

## The core loop

Every system is played the same way: build up from almost nothing, find out what the system holds, then either settle it or leave.

A system without an Earth-like world is a stepping stone: its whole campaign builds toward the fuel and the generator for the next jump.

## Wormholes: the rules

A wormhole's far end can only be aimed roughly, falls toward the deepest gravity nearby, and carries a limited mass at a time. These five rules shape every system.

| Rule | In play | Grounding |
| --- | --- | --- |
| Coarse aiming | You choose a target star system and roughly how far from its star. You can't choose a point. | Invented, but consistent |
| Pulled toward mass | Left alone, the far end falls near the star. Aimed at a system's middle distances, it lands near a gas giant. | Fits gravity: the mouth settles into a deep gravity well |
| Spacing | A new wormhole can't open too near an existing one, or the two collapse into each other. Each jump means travelling well away from the last mouth. | Invented |
| Size limit | A wide throat runs away and collapses into a singularity. Throats stay narrow, so big ships and facilities can't pass. | Invented, consistent with the size of the generator |
| Mass per transfer | Too much mass at once destabilises the throat. Bulk material trickles through in loads. | Has a real basis: in general relativity, matter passing through moves mass from one mouth to the other |

The last two rules are why the Mandjet and every large facility is built where it stands, never launched or shipped.

## The wormhole generator

Each system's campaign ends with building the generator: a fusion reactor powering a throat projector, the largest structure in the system and impossible to ship. It replaces the earlier idea of a reactor and collider with something closer to the physics.

- **Why it looks like this.** In general relativity, a wormhole that can be crossed needs "exotic matter" with negative energy to hold its throat open. The nearest real-world effect is the Casimir effect: a tiny negative energy between metal plates very close together. The projector is a vast array that concentrates it, which explains the scale.
- **The fusion reactor** runs on deuterium and helium-3. That reaction gives off very few neutrons, so it suits a reactor built in a hurry, far from home.
- **Building it** is a chain of projects: the reactor, the Casimir array, the projector ring, then a fuelled test firing. Each step needs material, power and crew.
- **Opening the next wormhole** uses up a large charge of helium-3 and leaves the generator spent or in need of refit. Whether one can be reused is an open question.

## Fuel: helium-3

The generator burns helium-3, which can't be brought through the wormhole: near a throat, isotopes behave unpredictably and fuel arrives useless or dangerous. Every system's fuel must come from that system, and where it comes from shapes the system's puzzle.

| Source | How it's gathered | Notes |
| --- | --- | --- |
| Gas giants | Scooper ships dive into the upper atmosphere, then process the gas | The richest source; a long-standing real proposal. Giants differ: some are rich, some poor |
| Airless moons and planetoids | Mining and heating the surface soil | The star's wind has implanted helium-3 in the soil for billions of years (Earth's Moon is the real case). Needs a surface base |
| Some asteroids | Surface mining | Weaker than moons; useful in rubble-rich systems such as rings |
| Breeding (late tech) | Produced in reactors | A fallback for barren systems, slow and costly |

So each system answers "where is our fuel?" differently: a rich giant, a moon base, a ring of rubble, or none, forcing breeding.

## What can pass through

People, small modules and bulk material pass in limited loads; big structures and fuel never do. That split is the game's economy.

| Through the wormhole | Built or found locally |
| --- | --- |
| Crew and colonists | Habitats beyond module size: stations, the Mandjet |
| Station modules up to a size limit (today's Welcome Station modules) | Industry: mines, the foundry, scoopers |
| Raw materials and parts, in loads, over days | The fusion reactor and wormhole generator |
| Small ships: shuttles, tugs, probes | Helium-3, always |

Shipping costs time and credits and is capped per load, so the player keeps weighing "order it through" against "build it here". Local manufacturing, starting with the foundry, is how a system becomes self-sufficient enough to jump.

## Systems and vistas

Every jump lands in a new system with its own featured sky: a striking real nebula or galaxy, placed large behind the system's giant and planets. Each sky is built the way the Horsehead sky is today: an all-sky star field, one large featured image, and the system's own bodies drawn in front.

**Candidate vistas** (all from telescopes whose images can be reused with a credit):

| Featured object | Telescope | Why it works as a sky |
| --- | --- | --- |
| Horsehead Nebula | Ground-based (NOIRLab) | System one, already in the game |
| Carina Nebula, "Cosmic Cliffs" | Webb | A towering glowing cliff edge |
| Pillars of Creation | Webb and Hubble | Instantly recognisable |
| Tarantula Nebula | Webb | Dense, bright and colourful |
| Southern Ring Nebula | Webb | A dying star's shell: a smaller, eerie centrepiece |
| Orion Nebula | Hubble and ESO | Rich colour and depth |
| Andromeda Galaxy | Hubble | A whole galaxy across the sky, for a system far out |

**Image rights.** ESA/Hubble images are released under Creative Commons Attribution 4.0 and can be reproduced without fee if clearly credited ([ESA/Hubble usage](https://esahubble.org/copyright/)). ESA/Webb images are free to use without permission, provided each image's own credit line is included ([ESA/Webb usage](https://esawebb.org/copyright)). ESO images use the same licence, with the full credit kept unaltered ([ESO usage](https://www.eso.org/public/copyright/?lang=da)). Each sky's credit goes in the game's credits panel.

**Resolution and upscaling.** The originals are usually larger than a browser can use, so the work is downsizing, not upscaling. A featured object 60° across, on a screen about 2,400 pixels tall, needs a texture about 4,000 pixels across to look sharp; 8,000 is the practical ceiling, since a 4,000-pixel image already takes about 64 MB of graphics memory. Upscaling helps only where a source is small, or for zoomed-in telephoto views. AI upscalers such as Real-ESRGAN (open source) can enlarge an image two to four times, but they invent detail: fine for art, not for science. Any upscaling is done offline before upload.

## System one: the blue-green giant

The game starts at the outer edge of the rings of Ilmaren, a blue-green gas giant, with the Horsehead Nebula filling part of the sky, and the wormhole you arrived through nearby. That wormhole was opened from the previous system; it isn't yours to control. System one's campaign ends when its own wormhole generator fires.

What existed in the build when this was written (see the README for today):

| Piece | State |
| --- | --- |
| Welcome Station | Built from modules; modules can be ordered and docked |
| Main station | Pod ring and, on the same spine, the counter-rotating tether habitat |
| The Mandjet | A 4.8 km rotating habitat with farms, mills, trams, freight and elevators to its axis |
| Mine and foundry | Ore from the first asteroid, smelted at the foundry; the foundry also makes Welcome Station modules |
| Second asteroid | Relay line and a tunnel entrance |
| Ring rubble | 2,200 rocks around the sector; the asteroids are ring moonlets |
| Economy | Rent, upkeep and trip income; a campaign mode builds the sector over about 44 game days |
| Mothballed | The moon Aman and its space elevator; the cavern colony |
| Names | The gas giant is Ilmaren; the airless moon in its rings' gap, with the base, is Eressea |

Still to come in system one: ice haulers and helium-3 scoopers, a rebuilt foundry, the fusion reactor and generator, and probes to survey the system. A Ganymede-like moon sitting in a gap it has cleared in the rings is a planned expansion, with a surface base and tunnels.

## The endgame: the Earth-like world

The game ends by finding an Earth-like planet or moon, founding a colony, and opening the corridor colonists will come through. Only one such world needs building, and it can be fairly uniform: a highland world modelled on the Scottish Highlands.

- **From orbit:** a generated globe, painted the way the gas giant is: green, brown and heather tones, grey rock, lochs and cloud. A real Earth texture won't do, because its continents are recognisable.
- **On the ground:** one walkable valley, 5 to 10 km across, built from real Highlands elevation data, for example Glen Coe or the Cairngorms. Candidate free sources, licences to confirm before use: NASA's SRTM elevation data, the Copernicus DEM, and Ordnance Survey Terrain 50. A heightmap exported as a greyscale image is enough.
- **Surface look:** rock, moss, grass and peat textures from free libraries such as Poly Haven and ambientCG; low heather and grass generated the way the Mandjet's wheat is.
- **The colony:** a landing base, then a landing corridor (approach paths, a spaceport, perhaps the revived space elevator), then the routes that bring colonists through from home.

What ends the game, and whether play continues afterwards, is an open question.

## A rough tech tree

Three lanes run in parallel: living space for the people, industry for material and fuel, and the chain that ends in the jump.

Probes need the main station to launch from. Helium-3 breeding is a late-game alternative when a system has no fuel source, and synthesising other rare materials could join it.

## Open questions

- [ ] Can a wormhole generator be refitted and reused, or does each jump need a new one?
- [ ] When you jump, what comes along: crew and a seed of modules only? Does the old system keep running (and paying) behind you?
- [ ] How many systems before the Earth-like world: a fixed path, or generated?
- [ ] Probes: launched from the station, or built locally? How long does a survey take, and what does it reveal?
- [ ] What ends the game: founding the colony, a population target, or open-ended play?
- [ ] Crew: individuals with names and roles, or headcounts per installation?
- [ ] Does anything compete with you, or is the challenge purely logistics and physics?

## Build order from here

Next is system one's fuel and supply chain, then the generator that ends its campaign.

1. **Ice haulers and helium-3 scoopers.** Ice from the ring rubble for water, propellant and life support; scoopers diving into the giant for helium-3. A rebuilt foundry: mirror array, smelter hall, ore and ingot stores, docks.
2. **Fusion reactor and wormhole generator,** as the final campaign projects, each a chain of build steps.
3. **Probes and a survey screen:** the system's bodies, what each offers, and whether any is Earth-like.
4. **Farm ring redesign** for the Mandjet, so it no longer reads as rocket boosters.
5. **Functional interiors,** one installation at a time.
6. **Crew,** using the Microsoft Rocketbox characters (MIT licence) once a set is uploaded.
7. **System two:** a new vista, a new giant, a new fuel puzzle; the jump itself as the transition.
8. **The Earth-like world:** the generated globe, the Highlands valley and the colony.
