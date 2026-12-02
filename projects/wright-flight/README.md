# Wright Flight · 1930s farmland biplane

A flight console (1903 → 2026) with a cockpit landing game over procedurally generated 1930s American
farmland (three.js, no image assets for the 3D scene).

The app itself is a folder of static files that is not committed here (its images and music belong to
its author). Put it at `projects/wright-flight/app/` or point `FLIGHT_DIR` at it.

## BDD cases

Same layer as the other web suites in `projects/clientx-autopilot/automation/web`:
`specs/flight-*.md` are the source, `tests-flight/flight-*.spec.ts` implement them, `pages/flight.ts` is
the page object.

```bash
cd projects/clientx-autopilot/automation/web
FLIGHT_DIR=/path/to/wright-flight-app npm run test:flight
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
| flight-begin-1903 | BEGIN FLIGHT at 1903 showed "content is not available" on the published page (top-level navigation blocked). Fixed: the newspaper page opens in-place. |
