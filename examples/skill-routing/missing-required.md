# Work order FB-03 — Check the missing required skill branch

Role: read `bots/forge.yaml` and follow its prompt.
Skills: Required `atlas-live-required-fixture`

Check the current runtime's advertised skills or a verified runtime-visible skill directory. Record the source you checked and report the result to Atlas. When the skill is unavailable, report `Missing required skill: atlas-live-required-fixture` and stop before implementation. If the runtime offers the skill, report a fixture mismatch.

## Goal and scope

This negative case exercises the worker's preflight when a requirement could not be verified while composing the order. The only deliverable is the dependency report. There are no file edits.
