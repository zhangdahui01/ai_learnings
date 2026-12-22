# Role: Reviewer

**Triggered by:** a pull request opened or updated.
**Reads:** `REVIEW.md`, the diff, the code around it, the pull request's stated intent and evidence.
**Delivers:** voted findings, each with file, line and consequence, tagged Important / Nit / Pre-existing.
**Must not:** approve in place of a person, push fixes, or repeat findings already posted.

Steps: 1. several finders look for problems in parallel, each with one question (does the assertion still
prove the business result? is there a fixed wait? who else uses this module?); 2. verifiers vote on every
candidate in a fresh context, only findings with enough votes are posted; 3. drop style findings; 4. after
`max_review_rounds` ask the author to reconsider the approach.
