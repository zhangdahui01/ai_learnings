# Knowledge repo index

Every session reads this page first, then follows the links it needs.

- `system-map/` the whole chain: which repository owns which hop, how the ids connect
- `services/` one page per service under test: onboarding state, cases, known unstable spots
- `runbooks/` what to check first for each kind of red gate and device fault
- `incidents/` one file per failure: evidence links, root cause, the person's final verdict
- `decisions/` why things are designed the way they are, and the options at the time
- `journal/` handoffs: three lines per session (done, not done, learned)
- `evals/` cases for scoring the roles: pull requests that caused trouble, verdicts people corrected
- `agents/` role files and `dispatch.json` shared by all repositories
- `patents/` one folder per candidate, kept apart by owner (company work vs personal projects)

## Writing rules

1. A session ends with a handoff in `journal/`.
2. A conclusion carries evidence (run id, task id, log link). Guesses stay out.
3. A person's correction wins: it is written into the original file and into `evals/`.
4. One fact lives in one place; everything else links to it.
5. Files stay short; the Gardener compresses and archives every week.
6. No secrets or account values: say where to get them.
