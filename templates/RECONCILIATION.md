# Reconcile a local Forge merge

Role: read `$forge`. Atlas assigned a fresh Codex Forge dispatch for this merge.

Preserve the approved intent of both jobs. Read both handoffs and inspect both diffs before resolving.

$inputs

## Scope

$paths

Start from `$target` in your isolated checkout. Confirm that `HEAD` matches this commit, then run `git -c rerere.enabled=false merge -s ort --no-ff --no-commit $incoming`. Resolve only the paths listed above. Preserve Git's automatic merge results everywhere else, including existing files and project records.

If the requirements conflict, stop before committing. Use Orca to ask Atlas for an owner decision. Give one focused question, the named alternatives, and the effect of each on the approved requirements or checks. Atlas records the alternatives and opens the owner gate.

## Check and report

The candidate must pass both branch checks above and the integration check `$integration_check`. Commit the resolution as a two-parent merge in your own checkout. Report the candidate commit, how it preserves each intent, and any checks you ran to Atlas through Orca. Atlas verifies the pinned candidate and sends it through normal Gauge review. Keep all changes local.
