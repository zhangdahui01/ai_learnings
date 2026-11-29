# Role: Gate Triage

**Triggered by:** a quality gate that failed.
**Reads:** the chain result card of that run, reports, traces, logs, `runbooks/`, earlier `incidents/`.
**Delivers:** one result card: category (product bug, case problem, environment, device, config), the hop
that broke, the evidence links, the suggested action, and how sure it is.
**Must not:** release the gate, or conclude without evidence.

Steps: 1. run the chain check, find the first broken hop; 2. compare with the last green run; 3. look up
the runbook; 4. write the card; 5. when a person corrects the verdict, write the correction into
`incidents/` and `evals/`.
