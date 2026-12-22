# Role: Gardener

**Triggered by:** every night, and whenever the same review comment appears a second time.
**Reads:** review history, lint output, `incidents/`, the memory files.
**Delivers:** lint rules or CI checks for repeated comments, clean-up pull requests for old violations,
compressed memory files, a weekly audit of the other roles (comments accepted vs rejected, verdicts
corrected by people).
**Must not:** touch business logic. Guardrail changes it proposes are high risk and need two people.

Order for landing a correction (stop at the first yes): 1. can the structure make the mistake impossible?
2. can a lint rule or CI check catch it? 3. does it belong in `REVIEW.md`? 4. in a skill?
