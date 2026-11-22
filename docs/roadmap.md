# Roadmap: travel between the sector and Eressea (agreed Nov 20, 2026)

Names: the gas giant is Ilmaren; the moon (in the rings' gap, with the base) is Eressea. In code they're still `GG_*` / `gg` and
`MOON_*` / `moon`.

Free flight is a much later feature. Travel is on rails; first-person walking and the hoverbike stay limited to bounded areas
within a stage. With rails, there's no need for a floating origin across the whole world: the game switches between stages at
moments it controls.

1. **A sky that works from anywhere.** Today the sky stage has two hard-coded viewpoints: the sector (the giant drawn at
   `GG_DIST` along `GG_DIR`) and the moon base (`skyEye.off` / `skyEye.eyeL`). Generalise it: keep the system's bodies in a
   double-precision system frame (km), and from any eye position draw the giant, the moon and the sector's lights at the right
   size, direction and phase (a scaled-space copy of the system behind the near scene). The limb and haze shells are rebaked
   for the eye (`skyEye.rebake`); the giant's overlay patches cover the face seen from the sector and from the moon.
2. **The trip stage.** Ride a lander on rails: depot, departure burn, a time-compressed coast, moon orbit, descent, landing
   on the pad. The lander is drawn near the origin, everything else through the step-1 sky; the sector stays real while near,
   then shrinks to lights. Chase camera and free look; no flight controls.
3. **A moon you can descend to.** Whole-sphere terrain: a cube sphere, quadtree LOD, patches generated in a worker, NASA LOLA
   elevation at range (about 4.6 km per sample at this moon's size) plus procedural craters and the regolith scans close up,
   positions kept relative to the camera inside the moon stage. Replaces today's patch and skirt; the overview camera can then
   zoom out until the base shrinks into the moon.
4. **Return trip and polish.** Background lander deliveries match real flights, the giant can eclipse the moon, landing dust.

Before step 1, rebuild a startup test harness (load the page headless, check for errors, take screenshots of fixed views).

Babylon's own Large World Rendering is in 9.0, still experimental, with known limits on shadows, billboard/infinite-distance
modes and parented cameras, so it doesn't suit this project yet (the sky sphere uses infinite distance and the Mandjet views
parent the camera to the drum).

## Later (requested, not yet scheduled)

- **A library / study in a habitat on Eressea:** well furnished and well textured. Done (Nov 2026) as the study dome: a geodesic
  glass roof of hexagonal panels (and pentagons) over a walnut floor, low bookcases round the knee wall, a reading circle facing
  Ilmaren, a desk, a reading table, plants and lamps. Next: better armchairs (Poly Haven's scanned armchair), varied shelves, a
  person reading, and the map of Eressea back on a wall (it hung in the first version, in the south module). Candidates in `assets/library/`: the leathers,
  carpet and acoustic foam; Poly Haven's armchair and desk lamp; a Rocketbox character reading at a desk (the seated and desk clips).
  The furniture models already in the page (Kenney, KayKit, MegaKit) can fill the shelves.
- **People:** a few Rocketbox crew in the dining hall and around the base, each re-converted at 512 px textures to fit the budget.
