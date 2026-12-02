# Contributing to lean4human

**English** · [简体中文](../../CONTRIBUTING.md)

For a proof or disproof of a ready target, follow the proof submission guide. For a change to the target, toolchain or decision workflow, use the maintainer instructions. The Books template supplies the shared contribution conventions. [Submit a proof](../../lean/PROOF_SUBMISSION.md) · [Maintain a target](../../PROJECT.md#merge-rules-for-proof-prs) · [Shared conventions in Chinese](../../CONTRIBUTING.md)

## Issues and research

Search existing issues before filing a bug, feature request or content correction. Use a title such as `fix(epub): keep tables within the page`. Describe the location, current behavior, expected result and evidence needed to verify the change. For a chapter, include the book, edition, chapter path and environment ID. For a tool, give the command, version and relevant diagnostics. Link cross-repository work in both repositories.

Before undertaking extended research, such as developing a proof or searching for counterexamples, look for an existing issue and open PR on the same question. Record your scope and expected result in the appropriate issue, opening one if needed. Agree on a division of work when scopes overlap. Record the result or handoff there, and close the issue when the work it tracks is complete. Submit requests to formalize book results in English using the Books template's request format. [Formalization request instructions](../FORMALIZATION-REQUESTS.md) · [Request tracker](https://github.com/the-omega-institute/trureturing-requests/issues)

## Branches and pull requests

Create a branch from the latest `origin/main`. Use `<type>/<topic>`, with lowercase letters, digits and single hyphens in the topic. For example, `docs/17-proof-guide` is a documentation branch. The regular types are `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` and `revert`. Dependabot uses `dependabot/`. Template updates use `template-update/<version>` or `template-update/<layer>/<version>`, and trureturing pin updates use `trureturing-bump/<sha12>`.

Use `type(scope): summary` for commits and the PR title. The scope is optional. A breaking change can add `!` before the colon and explain the migration in the body. Open the PR against `main` with a title of at most 100 characters. Describe the problem, changes, checks run and migration. Link the issue with `Closes #123` when merging completes it. Use `Refs` and the full URL for work in another repository. A small fix can explain in the PR why it has no issue.

For book edits, place the material where it belongs in the argument, align the editions and explain the position of new sections or chapters. Follow the book's limits on page length and nesting. Long technical developments belong in topic-specific appendices. [Authoring manual in Chinese](../AUTHORING.md)

Preview the affected checks with `./tbook test --list`, then run the selected tests with `./tbook test`. For chapter-text-only edits, run `./tbook check --book <slug>` locally and report which selected suites CI will run. For output changes, build the affected formats. Broad browser suites run in the CI matrix. Record the actual results and any checks still pending.

Wait for the applicable CI checks and reviews. Use squash merge for ordinary changes. Template updates that must preserve upstream-owned deletions in history use a merge commit. [Template upgrade instructions in Chinese](../UPGRADING.md)

## Repository settings

Each repository configures its own branch protection and variables. Protect `main`, require PRs for administrators as well, keep the bypass list empty, and disable force-pushes and branch deletion. Once installed, require **Check**, **PR conventions** and **Harness setup**. Enable **Allow auto-merge** for eligible Dependabot PRs. The PR conventions check reads the title and branch name. To grandfather existing PR names, set `PR_CONVENTIONS_SINCE` once to the UTC cutoff. New repositories can leave it unset.

The independent proof decision workflow has its own setup procedure and evidence requirements. [Merge rules for proof PRs](../../PROJECT.md#merge-rules-for-proof-prs)
