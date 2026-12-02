# Wright Flight · 1930s farmland biplane

A flight console (1903 → 2026). Every era flies: PILOT / 1903 is an open-cockpit 1930s biplane, and BEGIN FLIGHT
at 1914 / 1947 / 1969 / 2026 starts a scout biplane, a piston fighter, a jet airliner or a lunar lander at that era's
cruise altitude, then a time-lapse descent into the same three-fault landing game. Scenes are procedural three.js
(farmland with cloud deck and Earth curvature, or the Moon with a lunar base); the HUD and caution panel are 2D overlays.

The app is the static folder `app/`: open `app/wright-flight.html` in a browser (three.js r160 loads from
jsDelivr). `personal-layer.html` is the 1903 newspaper page that BEGIN FLIGHT opens at 1903. The console
images, music and archive photos are the original author's assets.

Online preview (claude.ai artifact): https://claude.ai/artifact/4TbSw2sWRWMXUMSRUUd758

## BDD cases

Same layer as the other web suites in `projects/clientx-autopilot/automation/web`:
`specs/flight-*.md` are the source, `tests-flight/flight-*.spec.ts` implement them, `pages/flight.ts` is
the page object.

```bash
cd projects/clientx-autopilot/automation/web
npm run test:flight   # FLIGHT_DIR defaults to projects/wright-flight/app
```

- `hosted: true` in the page object adds the artifact host's media rule (`media-src data: blob:`), so the
  sound cases fail the way the published page did before the blob fallback was added.
- Cockpit cases open the page with `?test=1`: same rules, game time runs 6x and the scene draws at half
  resolution so software GL can finish a whole approach.

## Bugs found and fixed (2026-12-03)

| Case | Bug |
|---|---|
| flight-sound-on, flight-personal-sound | On the published page music never played ("Audio unavailable"): the host refuses media from its own files. Fixed: load the track as a blob and retry. |
| flight-sim-ignore-problems, flight-sim-safe-landing | Problem 3 (nose too high) counted as fixed the instant it appeared. Fixed: a problem must last 1 s before it can count as fixed. |
| flight-sim-no-prefix | Clicking repair buttons 1/2/3 before any problem pre-solved problems 1 and 2. Fixed: buttons only act on a problem that is happening. |
| flight-begin-other-era, flight-era-cockpits, flight-jet-landing, flight-moon-landing | BEGIN FLIGHT at 1914–2026 only showed a card, nothing to fly. Fixed: each era flies its own aircraft (cases added). |
| flight-begin-1903 | BEGIN FLIGHT at 1903 showed "content is not available" on the published page (top-level navigation blocked). Fixed: the newspaper page opens in-place. |
