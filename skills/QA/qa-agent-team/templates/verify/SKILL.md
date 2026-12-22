---
name: verify
description: Prove a change with a real run and a hop-by-hop check of the end-to-end chain, and return the evidence card. Use before opening a pull request, after a gate turns red, and after a device or environment change.
---

1. Run the affected cases for real with this repository's command (see `AGENTS.md`).
2. Run the chain check for that run: `python3 scripts/<chain file>.py --run-id <id> --watch --card card.md --json evidence.json`.
   The chain file defines the hops of this system with `scripts/chain_verify.py` (Hop, ok / fail / wait / skip).
3. Verdicts: `PASS` every hop proven; `FAIL` broken at one hop, with category, cause and fix when a known
   failure matches; `INCOMPLETE` a hop has not happened yet; `PASS_UNVERIFIED` some hops could not be checked here.
4. Attach `card.md` to the pull request or the result card. A hop that was skipped is reported as not verified.
5. A new failure and its fix become a `KnownFailure` entry in the chain file and a runbook page.
