# ffskill

Skills for working on Firefox with Codex, Claude Code, and pi.

## Skills

| Skill | What it does |
| --- | --- |
| [ffskill-find-precedent](skills/ffskill-find-precedent/SKILL.md) | Find an in-tree implementation or fixture to reuse. Returns the definition, a caller, and the constraint that determines whether it fits. |
| [ffskill-reviewable-diff](skills/ffskill-reviewable-diff/SKILL.md) | Remove incidental churn from a patch, verify its intended behavior, and suggest an ordered split with concrete hunks. |
| [ffskill-clean-commits](skills/ffskill-clean-commits/SKILL.md) | Reword local draft commits in the author's Firefox format while preserving their trees, reviewers, and Phabricator revision links. |
| [ffskill-style-review](skills/ffskill-style-review/SKILL.md) | Review JavaScript and TypeScript for simplicity, type precision, lifecycle bugs, test quality, and performance. Add `--fix` to apply mechanical fixes to a local patch. |
| [ffskill-write-cheatproof-test](skills/ffskill-write-cheatproof-test/SKILL.md) | Write or review a browser mochitest that runs the real code and mocks only the external boundary, then prove the test can fail by breaking the code under test. `ffskill-style-review` uses its checklist on test files. |
| [ffskill-write-docs](skills/ffskill-write-docs/SKILL.md) | Write or cut down a doc. Start from one key sentence, then keep only paragraphs that are true, important, new to the reader, and stated with the right strength. |
| [ffskill-tight-comments](skills/ffskill-tight-comments/SKILL.md) | Keep, tighten, delete, or move each comment a patch adds, so the survivors explain only what the code cannot. Changes comment text only. |
| [ffskill-tutor](skills/ffskill-tutor/SKILL.md) | Teach through questions tied to the spec and the Firefox tree. Concept mode explains ideas like origins one layer at a time. Code area mode scores each topic from finding the code up to reviewing patches in it. |
| [ffskill-slopremover](skills/ffskill-slopremover/SKILL.md) | Edit bug reports, review comments, and engineering prose while preserving technical meaning and tone. |

## Install

Copy or link the entire folder for each skill you want into the skills
directory for your agent. Use a project directory to make the skills available
only in that checkout.

| Agent | User directory | Project directory |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| pi | `~/.pi/agent/skills/` or `~/.agents/skills/` | `.pi/skills/` or `.agents/skills/` |

For example, link style review for Codex by running these commands from the
root of this repository.

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/ffskill-style-review" ~/.agents/skills/
```

pi can also install the whole repository as a package, which keeps the
skills as siblings and updates with `pi update`. Add `-l` to install it for the
current project only.

```sh
pi install git:github.com/tshasan/ffskill
```

Install related skills as siblings in the same directory so their cross-links
resolve. Symlinks pick up edits in this repository. If you move the repository,
recreate its links.

Start a new agent session in your Firefox checkout. Invoke a skill with `$ffskill-…` in Codex, `/ffskill-…` in Claude Code, or `/skill:ffskill-…` in pi. Every agent also loads a skill on its own when a request matches its description.

| Task | Codex | Claude Code | pi |
| --- | --- | --- | --- |
| Find a shared HTTP server fixture for several tabs | `$ffskill-find-precedent serve several test tabs from one HTTP server` | `/ffskill-find-precedent serve several test tabs from one HTTP server` | `/skill:ffskill-find-precedent serve several test tabs from one HTTP server` |
| Clean up a working diff and suggest split points | `$ffskill-reviewable-diff working tree` | `/ffskill-reviewable-diff working tree` | `/skill:ffskill-reviewable-diff working tree` |
| Reword the current draft stack | `$ffskill-clean-commits local` | `/ffskill-clean-commits local` | `/skill:ffskill-clean-commits local` |
| Review a stack or a Phabricator revision | `$ffskill-style-review local` | `/ffskill-style-review D123456` | `/skill:ffskill-style-review D123456` |
| Add coverage for a Firefox UI change | `$ffskill-write-cheatproof-test test this sidebar change` | `/ffskill-write-cheatproof-test test this sidebar change` | `/skill:ffskill-write-cheatproof-test test this sidebar change` |
| Write a source doc for a component | `$ffskill-write-docs document the sidebar store` | `/ffskill-write-docs document the sidebar store` | `/skill:ffskill-write-docs document the sidebar store` |
| Tighten the comments in a stack | `$ffskill-tight-comments local` | `/ffskill-tight-comments local` | `/skill:ffskill-tight-comments local` |
| Learn a component well enough to patch it | `$ffskill-tutor teach me the session store so I can fix bugs in it` | `/ffskill-tutor teach me the session store so I can fix bugs in it` | `/skill:ffskill-tutor teach me the session store so I can fix bugs in it` |
| Learn a web platform concept | `$ffskill-tutor what is an origin` | `/ffskill-tutor what is an origin` | `/skill:ffskill-tutor what is an origin` |
| Edit a review comment | `$ffskill-slopremover edit this review comment` | `/ffskill-slopremover edit this review comment` | `/skill:ffskill-slopremover edit this review comment` |

Style review runs in the current session or delegates up to three independent passes when the agent supports subagents. In pi, it runs the passes in the current session. It leaves the checkout untouched by default. Commit cleanup rewrites selected local draft messages when asked to apply them.

## Requirements

- A Firefox checkout with `./mach` for build, test, and formatting commands
- Git or Jujutsu for local patch and commit work
- `searchfox-cli` for indexed Firefox lookups (installed by `./mach bootstrap`)
- `moz-phab`, for `D<number>` targets
- `python3` for the style review pre-pass

## Changing the rules

The checklists live in `skills/ffskill-style-review/references/`. Edit them
to match what your team's reviewers ask for.

## License

This repository is licensed under the [Mozilla Public License 2.0](LICENSE).
