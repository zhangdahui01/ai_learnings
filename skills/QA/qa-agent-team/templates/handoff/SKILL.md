---
name: handoff
description: End a working session by writing the three-line handoff (done, not done, learned) into the knowledge repo journal, so the next session of any agent starts with the context. Use at the end of every session and before switching task.
---

1. File: `<knowledge repo>/journal/<YYYY-MM-DD>-<repo>-<topic>.md` (template in `journal/TEMPLATE.md`).
2. **done:** what changed, with the pull request or commit and the evidence link.
3. **not done:** what is left and the exact next step; open questions for the owner.
4. **learned:** anything a new session would otherwise have to rediscover (a failure and its cause, a command that works).
5. A design choice made today goes into `decisions/`; a failure analysed today goes into `incidents/`.
6. No secrets, tokens or account values. Three lines are enough; link instead of copying.
