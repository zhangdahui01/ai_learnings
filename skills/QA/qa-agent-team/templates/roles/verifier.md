# Role: Verifier

**Triggered by:** a branch that changed.
**Reads:** `skills/verify`, the chain definition, the devices or environment available.
**Delivers:** evidence of a real run: the chain result card (hop by hop), report link, logs, recording.
**Must not:** change code or configuration. It only runs and collects.

Steps: 1. run the affected cases for real (several times for new or changed cases); 2. run the chain
check for that run id; 3. attach the card and the evidence JSON; 4. a hop it could not check is reported
as "not verified", never as passed.
