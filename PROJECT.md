# Maintaining the proof workspace

**English** · [简体中文](#简体中文)

- English is the default for documentation maintained in this repository. When editing the README or this guide, update its Chinese section and keep both language links working. The site language order is set in `site.toml`.
- The template ships with an empty `lean/targets.json`. In each downstream repository, a maintainer supplies one proposition, all its hypotheses and a precise source location that can be pinned. The maintainer registers that target `P` through Mathesis. The solution can start empty. Contributors may prove `P` or `¬ P`.
- The two upstream reference books live under `books/`. The `[books].hide` setting in `site.toml` excludes them from checks and publication. Authors can start with the Mathesis manuscript or the standalone Lean demo. [Sample manuscript](docs/layer-mathesis/manuscript/note.tex) · [Lean demo](lean/demo/)
- This repository maintains the workspace README. Use `harness-setup` to install the proof workspace. The Mathesis `fill` and `front` commands generate the README for a paper repository as part of paper publication.
- `template.toml` and `template-manifest.json` record the installed Books template. The Mathesis source and manifest are in `template.d/`. This repository maintains its targets, proofs and independent decision workflow. Use `./tbook pin` to write `trureturing.lock.json`. The Mathesis installer pins the Lean workspace environment.

The workspace was originally installed from [Books v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) and [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180).

## Merge rules for proof PRs

After using GitHub's **Use this template**, set the repository identity in the empty `lean/targets.json` and in both copies of `.chrono-harness/template-answers.yml` (at the root and under `lean/engineering/`). Run the setup command with the new repository name. This initialization applies to a fresh repository with no targets, solutions or credentials. Verify the repository and target ownership before opening proof submissions. [Setup commands](README.md#set-up-a-workspace)

Pin one `ready` target. Register it as `written-result` if the source states the result or `open-question` if the source asks the question. Reserve its proof paths in the same protected admission PR. Then enable the required workflow for the target repository's `main` branch. Keep a separate maintenance process available during installation and subsequent updates. [Proof file registration](#register-future-proof-files)

| Required-workflow setting | Value |
| --- | --- |
| Target repository ID | The numeric ID of the repository accepting proofs |
| Workflow source repository ID | `1479728351` in `the-omega-institute`. If the target's organization runs the workflow from its own policy mirror, use that mirror's numeric ID and verify it contains the pinned commit. |
| Source path | `.github/workflows/paper-proof-decision.yml` |
| Source commit | `6df31967dfebf20d8e49712febbe92b029928e78` |

The workflow takes the registry, target and toolchain from the pinned baseline and checks the solution in the current PR. A verified result appears as `proved` or `disproved` in the run summary. Use `plan.json`, `receipt.json` and `kernel.log` from that run to check the PR, commit, target digest and verdict. The proposition stays undecided until a valid result exists. [Pinned workflow](https://github.com/the-omega-institute/lean4human-prover-template/blob/6df31967dfebf20d8e49712febbe92b029928e78/.github/workflows/paper-proof-decision.yml) · [Workflow registration and validation command](lean/engineering/proof-gate.json)

Submit changes to the source statement, definitions, assumptions or dependencies in a separate maintenance PR. In the A008365 workflow repair, the maintenance rule admitted the specific PR's base, head and merge tree. The maintainers restored the proof rule after merging. Each earlier receipt still identifies the baseline, target digest and solution digest that were checked. The pinned checker also rejects replacement of a proposition with a retained solution. [Maintenance PR](https://github.com/the-omega-institute/lean4human-prover-example-a008365/pull/6) · [Published receipt](https://github.com/the-omega-institute/lean4human-prover-example-a008365/releases/tag/paper-proof-pr-4-bf0d8f8e5c27235e68877a78d4a7d2500accb6fd)

### Register future proof files

Use this procedure with a template release whose pinned file checks support reservations with native verification classification. In the target repository, add the `reserved_files` member below to the root `.chrono-harness/FILEMAP.json`. Replace `TARGET_ID` in both selectors with the exact key in that repository's `lean/targets.json`. Register the new target, source and admission evidence as ordinary file rows where needed. Keep the solution absent on `main` when merging the admission PR. The portal creates the repository first. Merge both reservations with the fixed target on protected `main` before opening proof submissions.

```json
{
  "reserved_files": [
    {
      "selector": {"path": "lean/proofs/TARGET_ID/Solution.lean"},
      "owner": "verification",
      "surface": "product",
      "cost": "unmeasured",
      "verification": {"role": "data", "roots": []},
      "edges": [{"kind": "runtime-input", "to": "file:.github/workflows/paper-proof.yml"}]
    },
    {
      "selector": {"directory": "lean/proofs/TARGET_ID/Modules", "suffix": ".lean"},
      "owner": "verification",
      "surface": "product",
      "cost": "unmeasured",
      "verification": {"role": "data", "roots": []},
      "edges": [{"kind": "runtime-input", "to": "file:.github/workflows/paper-proof.yml"}]
    }
  ]
}
```

The native **Template file checks** form concrete rows for regular tracked files at each Git endpoint. For example, the first contribution can add `Solution.lean` and `Modules/Helpers/Bounds.lean` for that target in a proof-only PR. The rows carry the owner, workflow dependency and native classification. The Lean files are input data for the native checker. The independent **Mathesis proof decision** runs Lean and produces the mathematical receipt. Keep both reservations in the root FILEMAP through template upgrades. [Proof submission guide](lean/PROOF_SUBMISSION.md)

## Contributing

For a proof or disproof of a ready target, follow the proof submission guide. For a change to the target, toolchain or decision workflow, use the maintainer instructions. The Books template supplies the shared contribution conventions. [Submit a proof](lean/PROOF_SUBMISSION.md) · [Maintain a target](#merge-rules-for-proof-prs) · [Shared conventions in Chinese](CONTRIBUTING.md)

### Issues and research

Search existing issues before filing a bug, feature request or content correction. Use a title such as `fix(epub): keep tables within the page`. Describe the location, current behavior, expected result and evidence needed to verify the change. For a chapter, include the book, edition, chapter path and environment ID. For a tool, give the command, version and relevant diagnostics. Link cross-repository work in both repositories.

Before undertaking extended research, such as developing a proof or searching for counterexamples, look for an existing issue and open PR on the same question. Record your scope and expected result in the appropriate issue, opening one if needed. Agree on a division of work when scopes overlap. Record the result or handoff there, and close the issue when the work it tracks is complete. Submit requests to formalize book results in English using the Books template's request format. [Formalization request instructions](docs/FORMALIZATION-REQUESTS.md) · [Request tracker](https://github.com/the-omega-institute/trureturing-requests/issues)

### Branches and pull requests

Create a branch from the latest `origin/main`. Use `<type>/<topic>`, with lowercase letters, digits and single hyphens in the topic. For example, `docs/17-proof-guide` is a documentation branch. The regular types are `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` and `revert`. Dependabot uses `dependabot/`. Template updates use `template-update/<version>` or `template-update/<layer>/<version>`, and trureturing pin updates use `trureturing-bump/<sha12>`.

Use `type(scope): summary` for commits and the PR title. The scope is optional. A breaking change can add `!` before the colon and explain the migration in the body. Open the PR against `main` with a title of at most 100 characters. Describe the problem, changes, checks run and migration. Link the issue with `Closes #123` when merging completes it. Use `Refs` and the full URL for work in another repository. A small fix can explain in the PR why it has no issue.

For book edits, place the material where it belongs in the argument, align the editions and explain the position of new sections or chapters. Follow the book's limits on page length and nesting. Long technical developments belong in topic-specific appendices. [Authoring manual in Chinese](docs/AUTHORING.md)

Preview the affected checks with `./tbook test --list`, then run the selected tests with `./tbook test`. For chapter-text-only edits, run `./tbook check --book <slug>` locally and report which selected suites CI will run. For output changes, build the affected formats. Broad browser suites run in the CI matrix. Record the actual results and any checks still pending.

Wait for the applicable CI checks and reviews. Use squash merge for ordinary changes. Template updates that must preserve upstream-owned deletions in history use a merge commit. [Template upgrade instructions in Chinese](docs/UPGRADING.md)

### Repository settings

Each repository configures its own branch protection and variables. Protect `main`, require PRs for administrators as well, keep the bypass list empty, and disable force-pushes and branch deletion. Once installed, require **Check**, **PR conventions** and **Harness setup**. Enable **Allow auto-merge** for eligible Dependabot PRs. The PR conventions check reads the title and branch name. To grandfather existing PR names, set `PR_CONVENTIONS_SINCE` once to the UTC cutoff. New repositories can leave it unset.

The independent proof decision workflow has its own setup procedure and evidence requirements. [Merge rules for proof PRs](#merge-rules-for-proof-prs)

## 简体中文

[English](#maintaining-the-proof-workspace) · **简体中文**

- 本仓维护的文档以英文为默认语言。修改 README 或维护约定时，同步对应的中文章节并保留语言切换链接。站点的语言顺序在 `site.toml` 中设置。
- 模板随空的 `lean/targets.json` 发布。每个下游实例由维护者提供一个命题、完整假设和可固定的原文定位，并通过 Mathesis 在该实例登记唯一目标 `P`。解答初始可空，贡献者可以证明 `P` 或 `¬ P`。
- `books/` 保留两本上游参考书源码。`site.toml` 通过 `[books].hide` 将其从书库检查和出版中隐藏。作者样例使用 Mathesis 自带的 `note.tex` 和 `lean/demo/`。
- `README.md` 是本仓的工作区说明，由本仓维护。使用 `harness-setup` 安装证明工作区。Mathesis 的 `fill` 和 `front` 会生成论文仓库的 README，属于论文目录发布流程。
- 书库基线由 `template.toml` 和 `template-manifest.json` 记录，Mathesis 层的来源及清单由 `template.d/` 记录。工作区的目标、证明和独立工作流由本仓维护。书库的 `trureturing.lock.json` 仅由 `./tbook pin` 写入，Lean 工作区环境由 Mathesis 安装器固定。

工作区最初安装时采用 [书库 v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) 与 [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180)。

### 命题 PR 的合并规则

维护者先固定唯一的 `ready` 目标。原文给出结论时登记为 `written-result`，原文提出开放问题时登记为 `open-question`。随后为该项目的 `main` 启用必需工作流。在 `the-omega-institute` 组织中，规则使用模板源仓库 ID `1479728351`。若题仓所在组织从自己的策略镜像运行工作流，请填写该镜像的数字仓库 ID，并确认镜像包含同一固定提交。两种配置均使用源路径 `.github/workflows/paper-proof-decision.yml`，源提交 `6df31967dfebf20d8e49712febbe92b029928e78`。组织规则的目标仓库 ID 应是接收证明的仓库。首次安装及维护时应保留独立的维护流程。空模板可直接用于生成新项目。[工作流源码](https://github.com/the-omega-institute/lean4human-prover-template/blob/6df31967dfebf20d8e49712febbe92b029928e78/.github/workflows/paper-proof-decision.yml)

该工作流读取基线登记、固定的目标与工具链，检查当前 PR 的解答。Lean 验证通过后，运行摘要会显示 `proved` 或 `disproved`。随运行保留的 `plan.json`、`receipt.json`、`kernel.log` 可核对 PR、提交、目标摘要和结论。未取得有效结果时，命题仍为待定。固定工作流及其验证命令登记在 [proof-gate.json](lean/engineering/proof-gate.json)。

从 GitHub 的「Use this template」生成新仓后，维护者须在首次登记命题前将空的 `lean/targets.json`、根目录与 `lean/engineering/` 下的两个 `.chrono-harness/template-answers.yml` 中的仓库身份改为新仓，并用新仓名运行[中文 README 中的安装命令](README.md#初始化与本地检查)。这项初始化只适用于尚无目标、解答和凭据的新仓。核对完仓库与目标的归属后再开放证明 PR。

模板固定的文件检查支持带原生验证分类的预留登记后，在受保护的目标准入 PR 中，按示例向根目录的 `.chrono-harness/FILEMAP.json` 添加 `reserved_files`，将两处 `TARGET_ID` 替换为本仓 `lean/targets.json` 中的实际目标键。新增的命题、原文和准入证据按需用普通文件行登记。准入时保持 `main` 上没有解答。确认两条预留已合入受保护的 `main` 后，再开放证明提交或公开题目。首次证明 PR 可新增该目标的 `Solution.lean` 及 `Modules/` 内任意层级的 Lean 辅助文件。**Template file checks** 校验登记，独立的 **Mathesis proof decision** 用 Lean 校验证明并出具回执。升级模板时保留根登记表中的预留条目。[登记示例](#register-future-proof-files)

维护者通过单独的维护 PR 提交命题原文、定义、假设或依赖的变更。在 A008365 的一次工作流修复中，维护规则只放行指定 PR 的固定基线、候选提交和合并树；修复合入后恢复了证明规则。既有数学回执中的基线、目标摘要与解答摘要都指向受验的原版本。固定判官还会拒绝替换已经保留了解答的命题。[维护 PR](https://github.com/the-omega-institute/lean4human-prover-example-a008365/pull/6) · [公开回执](https://github.com/the-omega-institute/lean4human-prover-example-a008365/releases/tag/paper-proof-pr-4-bf0d8f8e5c27235e68877a78d4a7d2500accb6fd)

贡献者可查阅[中文贡献规范](CONTRIBUTING.md)或[英文贡献说明](#contributing)。
