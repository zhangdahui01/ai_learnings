---
name: qa-agent-team
description: Land an agent team with memory, guardrails and feedback loops in a QA / CI-CD repository - installs AGENTS.md, REVIEW.md, a module map, role files (Chief of Staff, Author, Verifier, Reviewer, Gate Triage, Farm Doctor, Gardener), dispatch and risk-tier rules, handoff and verify skills, a hop-by-hop end-to-end chain verifier that returns evidence and a diagnosis, a shared knowledge repo skeleton, and optional patent-pipeline roles. Use to onboard a test-platform, automation-framework or device-farm repository to agent-driven pull requests, to verify an end-to-end test chain after a change or a red gate, or to audit what a repository still lacks.
---

# QA agent team

A repository gets what an agent needs to work without being told the background each time, and what a
person needs to trust the result: memory in files, one job per role, hard checks before soft advice, and a
verifier that proves a run hop by hop. Method and sources: `references/method.md`.

```bash
cd skills/QA/qa-agent-team/scripts
python3 scaffold.py install --repo <repo> --one-line "<what it is>" --test-command "<its check command>"   # never overwrites
python3 scaffold.py install --repo <repo> --skills-dir .devin/skills --agents-dir agents --with-patent
python3 scaffold.py brain --dir <knowledge repo>          # index, system-map, runbooks, incidents, decisions, journal, evals, agents
python3 scaffold.py check --repo <repo> --brain <knowledge repo>   # what is still missing (exit 1 when something required is)
python3 -m unittest discover -s ../tests                  # the kit's own tests
```

## What lands in the repository

| file | job |
|---|---|
| `AGENTS.md` (+ `CLAUDE.md` pointer) | entry for every agent: session start, how to check work, conventions, limits. 100 lines at most |
| `REVIEW.md` | what a failure looks like here; rules for findings (file + line, 3 nits, 3 rounds) |
| `docs/map.md` | which directory owns what, where the repository sits in the chain, the ids that connect a run |
| `agents/*.md` | one page per role: trigger, reads, delivers, must not |
| `agents/dispatch.json` | event -> role, hop and round limits, risk tiers by path, the only allowed writes |
| `skills/handoff`, `skills/verify` | end-of-session handoff; real run + chain check with an evidence card |
| `scripts/chain_verify.py` | the chain verifier engine (stdlib only) |
| `.github/pull_request_template.md` | how it was tested, risk, how to revert |

Fill in the placeholders by reading the repository, not by guessing: its README, its test command, the bugs
its history shows. Add a convention to `AGENTS.md` only after an agent got it wrong.

## The chain verifier

Define the hops of the system once, in the repository, with read-only probes:

```python
from chain_verify import Chain, Hop, KnownFailure, ok, fail, wait, skip, main

def orchestrator_task(ctx):
    task = ctx["db"].task_of(ctx["run_id"])
    if not task:
        return wait("no task for run %s yet" % ctx["run_id"])
    return fail(task["error"], category="device") if task["error"] else ok("task %s" % task["id"], task=task)

CHAIN = Chain("app-e2e", [Hop("task", "Orchestrator occupied devices", "orchestrator", orchestrator_task), ...],
              known_failures=[KnownFailure(r"no idle .* device", "device", "no free registered device", "register the devices again")])
```

`python3 scripts/<chain>.py --run-id <id> --watch --card card.md --json evidence.json`

- The runner stops judging at the first hop that failed or has not happened: the answer is "intact" or "broke at hop N".
- `skip` (no credentials, source not reachable) never counts as a pass: the verdict becomes `PASS_UNVERIFIED` and names the hops.
- A failed hop is matched against the known failures and gets a category (product, case, environment, device, config), cause and fix.
- Tokens, passwords and JWTs are masked in every piece of evidence.
- Every new failure that was understood becomes a `KnownFailure` entry and a runbook page: that is the feedback loop.

## Roles and the order to switch them on

1. Week 1: Author, Verifier, Reviewer on one repository, at most three sessions at a time, the owner watching every step.
2. Week 2: risk tiers by path, round limit, first lint rules for comments that repeated.
3. Week 3: Chief of Staff with `dispatch.json`, Gate Triage on real red gates (read-only, result cards), Farm Doctor in dry run, Gardener at night.
4. Week 4: copy the same files to the next repository; compare against the baseline measured before week 1.

Writes are limited to three kinds: a pull request, a result card, an allowlisted farm action queued the way the
farm already takes work. An agent's approval never counts as a person's. Guardrail files are high risk.

## Device farm

Bring up the farm Mac first with `skills/QA/mobile-web-device-farm` (software, emulators, simulator, iPhones, one
Appium and one mitmproxy per device, report). The Farm Doctor role reads that skill's status and report; its
actions stay inside `farm_action_allowlist`.

## Patent pipeline (optional, `--with-patent`)

Scout -> Framer -> Searcher -> Drafter -> Examiner -> a person decides. It reads the same `decisions/`, merged
pull requests and `incidents/` of every project, so a new project joins by keeping the same structure. The
Searcher and the Examiner are never the Drafter's context. Practices learned from public talks and articles are
prior art; only the project's own concrete solution is a candidate. Ownership of work inventions and who can be
named inventor are questions for the employer's IP team or a patent attorney.

## Rules for this skill

- Keep company names, hosts, accounts and tokens out of this public skill; system-specific hops live in the target repository.
- The kit never overwrites a file and never commits or pushes in the target repository.
