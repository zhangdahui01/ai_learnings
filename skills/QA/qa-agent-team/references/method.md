# Method behind the kit

Two public sources and one rule they share: **how many agents you can let go depends on the hard constraints in
the environment, not on the prompt.**

- Lauren Tan (poteto), "Lauren Tan workshop XAi Grokbot" and "How I Shipped 2000 PRs Last Month" (YouTube):
  trust is built step by step; first verification (the agent runs the product and collects evidence, with a CLI
  and a feature map), then skills that encode how engineers work, then an agent-friendly codebase. Five layers
  from hard to soft: codebase, static analysis, rules and automated review, skills, style guide. The codebase is
  the agent's memory: it extends the patterns it sees, good or bad.
- Claude Code team, "How the Claude Code team does code review" (claude.dev blog): review is spread over the
  whole line. Before the pull request the agent shows run output and a fresh-context subagent reads the diff;
  on the pull request finder agents look for bugs and verifier agents vote; risk tiers set by the change decide
  how many people approve; review rounds are capped; incidents become an eval set for the reviewer.

## Five kinds of memory

| kind | question it answers | where | written by | read when |
|---|---|---|---|---|
| project facts | what is this repository, how to run it | `AGENTS.md` | people, kept by the Gardener | start of every session |
| review standard | what counts as a failure here | `REVIEW.md` | code owners | every review |
| application map | where is a feature, how to reach it | feature map in the automation repository | generated, refreshed by a job | writing cases, reproducing bugs |
| run experience | what caused this kind of red gate before | knowledge repo `incidents/`, `runbooks/` | Gate Triage and Farm Doctor, corrected by people | a gate fails |
| handoff | where did the last session stop, why this design | knowledge repo `journal/`, `decisions/` | every session at its end | start of every session |

## Five feedback loops

1. Pull request (minutes): Author writes, Verifier runs, Reviewer reviews, Author fixes.
2. Landing a correction (days): the same comment twice becomes a lint rule, a `REVIEW.md` line or a skill.
3. Red gate (each failure): verdict with evidence, a person confirms or corrects, written to `incidents/`.
4. Evals (weekly): reverted pull requests and corrected verdicts score every change to a role, skill or model.
5. Night: old violations cleaned, memory files compressed, feature maps refreshed.

## What to measure

Lower: the owner's weekly time on review and triage. Must not rise: reverted pull requests, gates that blocked
wrongly or let a failure through. When a guardrail number gets worse, tighten the risk tiers one level.
