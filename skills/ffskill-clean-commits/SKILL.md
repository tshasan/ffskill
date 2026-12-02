---
name: ffskill-clean-commits
description: Reword local Firefox or Gecko commit messages into the author's Bug N and reviewer format. Use for cleaning up commit titles, descriptions, or a draft stack's messages before review.
license: MPL-2.0
---

# Clean up Firefox commit messages

Read each selected commit’s own diff and full message. A named commit selects that commit. For “my stack” or `local`, identify the draft range above its verified upstream base. With no target, use the current draft tip. In a jj checkout, select the mutable parent if the working-copy change is empty. Clarify an ambiguous target before a rewrite.

## Write the message

Use the author’s [commit-message checklist](../ffskill-style-review/references/hygiene.md#commit-message) when available. For a standalone installation, use the following house style.

```text
Bug NNNNNNN - <imperative description> r?<reviewer>
```

- Lead with the action and name the Firefox behavior or symbol it affects. Use a single line, no trailing period, and aim for 72 characters where it fits. Keep the exact symbol or reviewer list even when that takes more space.
- Take the bug and reviewers from the existing message or verified task context. Preserve spelling, comma-separated reviewers, group syntax such as `r?#group`, and existing approval or blocking markers such as `r=` or `!`. Retain an intentional `No bug` prefix. If a required value is missing, show the proposed wording and ask for that value before applying it.
- Drop generated summaries, test plans, and assistant boilerplate. Keep a short body only for a reason the title and diff cannot convey. Preserve human attribution, sign-offs, and release metadata. Keep an existing `Differential Revision:` line verbatim on its original commit so moz-phab updates the same review.

## Apply and verify

For a preview or wording request, return the proposed messages. For a cleanup request, reword the selected local drafts with a single writer. Record the original tip, commit order, trees, and review links first. An already formatted message needs no rewrite. Treat shared branch history or a signed commit that needs re-signing as a separate decision with the author.

- **Git tip.** Write the complete message to a temporary file. Confirm the saved tip is still checked out and use `git commit --amend --only -F "$message_file"` with no paths. The `--only` matters when the index holds other work. Check that the old and new commits have the same tree and that staged and unstaged changes still match their initial state.
- **Earlier Git commit or stack.** Use the [Git stack reword procedure](references/git-stack.md). A message change also gives its descendants new commit IDs.
- **Jujutsu.** Record each original commit ID and stable change ID. Use `jj describe "$change_id" --stdin < "$message_file"` for each new message, oldest first. Compare the old commit’s content with the resulting change and check descendants affected by the rebase.

Report the old and new subjects with the resulting commit or change IDs. Verify the same file tree, author, and revision link for each corresponding commit. Applying messages ends locally. A push or Phabricator submission requires its own request.
