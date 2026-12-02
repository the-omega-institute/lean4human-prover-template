# Maintaining the proof workspace

**English** · [简体中文](PROJECT.zh.md)

- English is the default for documentation maintained in this repository. When editing the README or this guide, update its Chinese edition and keep the language links in both directions. The site language order is set in `site.toml`.
- The template ships with an empty `lean/targets.json`. In each downstream repository, a maintainer supplies one proposition, all its hypotheses and a precise source location that can be pinned. The maintainer registers that target `P` through Mathesis. The solution can start empty. Contributors may prove `P` or `¬ P`.
- The two upstream reference books live under `books/`. The `[books].hide` setting in `site.toml` excludes them from checks and publication. Authors can start with the Mathesis manuscript or the standalone Lean demo. [Sample manuscript](docs/layer-mathesis/manuscript/note.tex) · [Lean demo](lean/demo/)
- This repository maintains the workspace README. Use `harness-setup` to install the proof workspace. The Mathesis `fill` and `front` commands generate the README for a paper repository as part of paper publication.
- `template.toml` and `template-manifest.json` record the installed Books template. The Mathesis source and manifest are in `template.d/`. This repository maintains its targets, proofs and independent decision workflow. Use `./tbook pin` to write `trureturing.lock.json`. The Mathesis installer pins the Lean workspace environment.

The workspace was originally installed from [Books v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) and [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180).

<a id="命题-pr-的合并规则"></a>

## Merge rules for proof PRs

After using GitHub's **Use this template**, set the repository identity in the empty `lean/targets.json` and in both copies of `.chrono-harness/template-answers.yml` (at the root and under `lean/engineering/`). Run the setup command with the new repository name. This initialization applies to a fresh repository with no targets, solutions or credentials. Verify the repository and target ownership before opening proof submissions. [Setup commands](README.md#set-up-a-workspace)

Pin one `ready` target. Register it as `written-result` if the source states the result or `open-question` if the source asks the question. Then enable the required workflow for the target repository's `main` branch. Keep a separate maintenance process available during installation and subsequent updates.

| Required-workflow setting | Value |
| --- | --- |
| Target repository ID | The numeric ID of the repository accepting proofs |
| Workflow source repository ID | `1479728351` in `the-omega-institute`. If the target's organization runs the workflow from its own policy mirror, use that mirror's numeric ID and verify it contains the pinned commit. |
| Source path | `.github/workflows/paper-proof-decision.yml` |
| Source commit | `6df31967dfebf20d8e49712febbe92b029928e78` |

The workflow takes the registry, target and toolchain from the pinned baseline and checks the solution in the current PR. A verified result appears as `proved` or `disproved` in the run summary. Use `plan.json`, `receipt.json` and `kernel.log` from that run to check the PR, commit, target digest and verdict. The proposition stays undecided until a valid result exists. [Pinned workflow](https://github.com/the-omega-institute/lean4human-prover-template/blob/6df31967dfebf20d8e49712febbe92b029928e78/.github/workflows/paper-proof-decision.yml) · [Workflow registration and validation command](lean/engineering/proof-gate.json)

Submit changes to the source statement, definitions, assumptions or dependencies in a separate maintenance PR. In the A008365 workflow repair, the maintenance rule admitted the specific PR's base, head and merge tree. The maintainers restored the proof rule after merging. Each earlier receipt still identifies the baseline, target digest and solution digest that were checked. The pinned checker also rejects replacement of a proposition with a retained solution. [Maintenance PR](https://github.com/the-omega-institute/lean4human-prover-example-a008365/pull/6) · [Published receipt](https://github.com/the-omega-institute/lean4human-prover-example-a008365/releases/tag/paper-proof-pr-4-bf0d8f8e5c27235e68877a78d4a7d2500accb6fd)
