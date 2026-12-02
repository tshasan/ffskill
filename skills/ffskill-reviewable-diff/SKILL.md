---
name: ffskill-reviewable-diff
description: Clean up a Firefox patch for human review. Use when asked to remove unrelated churn, make a diff easier to review, or suggest how to split a patch while preserving its intended behavior.
license: MPL-2.0
---

# Make a Firefox diff easier to review

For a cleanup request, edit the patch and suggest a review order. For a request limited to advice or split suggestions, inspect the patch and return the proposed cuts.

## Establish the patch

- Record the intended behavior, target, and base. For a working tree, inspect `git status --short --untracked-files=all`, the staged diff, and the unstaged diff. Read new source, tests, and manifests that Git has yet to track. In jj, use `jj status` and `jj diff --git`. An untracked test can be the entire patch.
- For one commit, compare it with its parent. For a stack, use the base of the entire series. Include related changes across component boundaries. Retrieve a named Phabricator diff with `moz-phab patch D123456 --raw --skip-dependencies`, substituting the requested revision. For a supplied patch or revision, identify its base before applying it in a temporary checkout. Keep other working changes distinct from the selected patch.

## Clean the hunks

1. Trace the behavior through the caller, implementation, and tests. Identify which hunks a reviewer must see together. Keep the pref, registration, manifest, or fixture change that makes the behavior reachable.
2. Compare the remaining hunks against the base. Identify incidental rewrapping, quote changes, import movement, or comment rewrites **that add nothing to this change**. Check string values, evaluation order, whitespace-sensitive formats, and formatter requirements. If equivalence depends on execution, run the focused test now to establish a baseline. Keep an independent behavior change visible and suggest a separate patch for it.
3. Apply just the identified cleanup hunks. Preserve pre-existing edits and the staged/unstaged split, including when both touch the same file. Edit an unstaged hunk in the working tree. For a staged hunk, check its cleanup patch with `git apply --cached --check "$patch"`, apply it to the index, and reconcile that hunk in the working file if present. Leave ambiguous edits in place and name them. For a checked-out commit, put cleanup on top for inspection. For a detached target, return the cleaned patch against its original base.
4. Review the full result against the **same base**, including new files, and inspect the cleanup delta on its own. Repeat the baseline test and restore any cleanup hunk that changes the intended result. When delivering a replacement patch, stage the selected paths in the temporary checkout and use `git diff --cached --binary "$base"` so the patch carries additions, modes, and binary changes.

## Suggest the split

If one commit tells the story, say why. Otherwise give an ordered list of proposed subjects. For each, identify the actual files or hunks, what the reviewer should verify, and any dependency on an earlier piece. A mechanical move may stand alone. Pair a behavior change with its callers, test, and manifest so each proposed commit works on its own. If the user also requests the split, use the checkout’s `stack-split-commit` or `stack-reorganize` skill when available.

Report what you removed, which behavior and tests you checked, and the suggested split. On a large patch, the host may delegate independent read-only inspections by component. One agent reconciles the results and owns all edits.
