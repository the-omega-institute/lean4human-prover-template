# Maintaining the proof workspace

**English** · [简体中文](#简体中文)

- English is the default for documentation maintained in this repository. When editing the README or this guide, update its Chinese section and keep both language links working. The site language order is set in `site.toml`.
- The template ships with an empty `lean/targets.json`. In each downstream repository, a maintainer supplies one proposition, all its hypotheses and a precise source location that can be pinned. The maintainer registers that target `P` through Mathesis. The solution can start empty. Contributors may prove `P` or `¬ P`.
- The two upstream reference books live under `books/`. The `[books].hide` setting in `site.toml` excludes them from checks and publication. Authors can start with the Mathesis manuscript or the standalone Lean demo. [Sample manuscript](docs/layer-mathesis/manuscript/note.tex) · [Lean demo](lean/demo/)
- This repository maintains the workspace README. Use `harness-setup` to install the proof workspace. The Mathesis `fill` and `front` commands generate the README for a paper repository as part of paper publication.
- `template.toml` and `template-manifest.json` record the installed Books template. The Mathesis source and manifest are in `template.d/`. Each topic repository holds its target and proof. Use `./tbook pin` to write `trureturing.lock.json`. The Mathesis installer pins the Lean workspace environment.

The workspace was originally installed from [Books v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) and [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180).

## Formalization and collaboration

The shared Books instructions govern book publication. In a Lean4Human workspace, the protocol below governs Lean target preparation and proof contributions under `lean/`.

For Lean formalization, proofs, disproofs and proof repair, load `local-lean4human-formalize` by default. Codex can discover it in `.agents/skills/`. Claude Code can discover it through `.claude/skills`. Agents that read this project guide can open the same file directly. The skill pins the TrureTuring instructions it reads and applies the topic repository’s Mathesis entry points. [Formalization skill](.agents/skills/local-lean4human-formalize/SKILL.md)

| Work | Repository and acceptance |
| --- | --- |
| Shared skill or contribution protocol | Open a PR against the Lean4Human prover template’s `main`. Explain how a newly generated topic uses the change and link the selected checks. Shared Books convention changes belong in the Books template. |
| Admit or revise a proposition | Use the topic maintainer’s target workflow. Record the original source, exact statement, assumptions and Mathesis admission evidence. [Proposition worksheet](lean/PROPOSITION.md) |
| Prove or disprove an admitted proposition | Check existing issues and PRs before extended work. Coordinate overlapping proof approaches in the existing issue. Fork the topic repository and submit a PR from its protected default branch with the target’s solution and allowed Lean helpers. Report the target, direction, checks and original Mathesis receipt when available. [Proof submission](lean/PROOF_SUBMISSION.md) |

The first verified proof PR merged by the portal App assigns topic maintainership by the PR author’s GitHub user ID. Later proof updates come from that maintainer and require a fresh receipt. The template itself uses its ordinary contribution checks. [Topic merge rules](#merge-rules-for-proof-prs)

### Content contribution terms

Contributors license their original proof or disproof, Lean helpers and accompanying original explanation submitted in a proof PR under Creative Commons Attribution 4.0 International (CC BY 4.0). Anyone may share or adapt those contributions, including commercially. When sharing, give appropriate credit, include a link to the license, and indicate if changes were made. Proof credit in Lean4Human follows the original verified PR and receipt. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The PR author confirms the license in the PR body. Cite external papers, proofs and code. If the PR incorporates material from someone else, identify the source and applicable license, include any required notices and confirm that the terms allow its inclusion. Each contributor grants the license for the rights they control. [Proof PR instructions](lean/PROOF_SUBMISSION.md#copy-to-the-proof-pr-description)

## Merge rules for proof PRs

After using GitHub's **Use this template**, set the repository identity in the empty `lean/targets.json` and in both copies of `.chrono-harness/template-answers.yml` (at the root and under `lean/engineering/`). Run the setup command with the new repository name. This initialization applies to a fresh repository with no targets, solutions or credentials. Verify the repository and target ownership before opening proof submissions. [Setup commands](README.md#set-up-a-workspace)

Register one target as `written-result` for a result asserted by the source or `open-question` for a question posed by the source. Complete the Mathesis source review and target elaboration before marking it `ready`. The Lean4Human portal creates each topic directly from this template's `main` and checks that its initial tree matches that revision.

The topic's `.github/workflows/paper-proof.yml` runs from the protected default branch. It reads the registered proposition and environment at the base revision and verifies the submitted solution and Lean helpers. The original run preserves `plan.json`, `proof-output/receipt.json` and `proof-output/kernel.log`. The raw receipt gives the mathematical verdict for the fixed proposition. [Proof workflow](.github/workflows/paper-proof.yml) · [Submission guide](lean/PROOF_SUBMISSION.md)

For a Lean4Human topic, keep two active GitHub rulesets on `main`. **Lean4Human proof-only main** requires merge commits through pull requests and the strict **Lean4Human proof-only merge** status from the portal App. Its bypass list is empty. **Lean4Human App-only topic merges** restricts updates to `main` and grants the portal App bypass only for pull request merges.

A portal publishing administrator sends `POST /api/v1/admin/problems/{problemId}/proof-attempts/{run}/{attempt}/merge` with an empty body to merge the PR bound to an archived proof run. The App checks the PR against the archived receipt and the current protected base. The response returns `mergeCommitSha` after GitHub confirms both parents and the verified tree on `main`. [Portal merge procedure](https://github.com/the-omega-institute/lean4human/issues/88)

The first verified proof PR merged into protected `main` makes its author the topic maintainer, identified by GitHub’s numeric user ID. After that merge, the App accepts proof updates only from the maintainer. Start each update from current protected `main` and change `lean/proofs/<id>/Solution.lean` or Lean helper modules under `lean/proofs/<id>/Modules/`. The workflow reruns Lean against the same admitted proposition. The replacement proof needs its own original receipt. A workflow run that only elaborates the target yields no proof receipt. [Proof gate registration](lean/engineering/proof-gate.json)

The protected registry sets `allow_solution_updates` for Lean4Human topics. New repositories get that setting and the pinned proof and publication workflows from this template. For an existing topic, keep the App's required status enabled throughout migration. The older checker rejects the new registry field. Update the checker pin and both matching workflows before enabling `allow_solution_updates` in the protected registry. Each migration PR needs the portal App's required status. Retain the existing target, toolchain and original receipt links. Verify the workflow on the landed `main`.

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

The native **Template file checks** form concrete rows for regular tracked files at each Git endpoint. For example, the first contribution can add `Solution.lean` and `Modules/Helpers/Bounds.lean` for that target in a proof-only PR. The rows carry the owner, workflow dependency and native classification. The Lean files are input data for the native checker. The topic’s **Paper target contribution** workflow runs Lean and preserves the mathematical receipt. Keep both reservations in the root FILEMAP through template upgrades. [Proof submission guide](lean/PROOF_SUBMISSION.md)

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

For Lean4Human topics, the proof merge rule takes effect after the proposition is admitted. [Merge rules for proof PRs](#merge-rules-for-proof-prs)

## 简体中文

[English](#maintaining-the-proof-workspace) · **简体中文**

- 本仓维护的文档以英文为默认语言。修改 README 或维护约定时，同步对应的中文章节并保留语言切换链接。站点的语言顺序在 `site.toml` 中设置。
- 模板随空的 `lean/targets.json` 发布。每个下游实例由维护者提供一个命题、完整假设和可固定的原文定位，并通过 Mathesis 在该实例登记唯一目标 `P`。解答初始可空，贡献者可以证明 `P` 或 `¬ P`。
- `books/` 保留两本上游参考书源码。`site.toml` 通过 `[books].hide` 将其从书库检查和出版中隐藏。作者样例使用 Mathesis 自带的 `note.tex` 和 `lean/demo/`。
- `README.md` 是本仓的工作区说明，由本仓维护。使用 `harness-setup` 安装证明工作区。Mathesis 的 `fill` 和 `front` 会生成论文仓库的 README，属于论文目录发布流程。
- 书库基线由 `template.toml` 和 `template-manifest.json` 记录，Mathesis 层的来源及清单由 `template.d/` 记录。每个题仓维护自己的命题和证明。书库的 `trureturing.lock.json` 仅由 `./tbook pin` 写入，Lean 工作区环境由 Mathesis 安装器固定。

工作区最初安装时采用 [书库 v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) 与 [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180)。

### 形式化与共创协议

书库的共享规则用于出版。本节适用于 Lean4Human 工作区 `lean/` 下的目标准备与证明贡献。

做 Lean 形式化、证明、否证或修复证明时，默认加载 `local-lean4human-formalize`。Codex 从 `.agents/skills/` 发现，Claude Code 通过 `.claude/skills` 发现，其他 Agent 可从本指南直接打开同一份技能。技能从固定的 TrureTuring 提交读取方法，并使用题仓的 Mathesis 入口验证。[形式化技能](.agents/skills/local-lean4human-formalize/SKILL.md)

| 工作 | 负责仓与验收 |
| --- | --- |
| 共享技能或共创协议 | 向 Lean4Human 题仓模板的 `main` 提 PR，说明新生成的题仓如何使用改动，并附适用检查。共享书库约定在 Books 模板修改。 |
| 准入或修订命题 | 走题仓维护者的目标准入流程，登记原文、精确陈述、假设和 Mathesis 准入证据。[命题准备指南](lean/PROPOSITION.md) |
| 证明或否证已准入命题 | 开展长推理前先查现有 Issue 和 PR。范围重叠时在原 Issue 分工。Fork 题仓，从受保护的默认分支创建工作分支，向题仓提交只含本题解答及允许的 Lean 辅助文件的 PR。注明目标、证明方向、实际检查及已取得的 Mathesis 原始回执。[解答提交指南](lean/PROOF_SUBMISSION.md) |

门户 App 合入首个通过验证的证明 PR 后，按作者的 GitHub 数字 ID 确认题仓维护者。后续证明由该维护者更新，每次更新需取得新回执。模板仓自身沿用普通贡献检查。[题仓合并规则](#命题-pr-的合并规则)

#### 内容共创协议

证明 PR 中提交的原创证明或否证、Lean 辅助文件和原创说明采用知识共享署名 4.0 国际许可（CC BY 4.0）。任何人都可以复制、修改和再分发，也可用于商业用途。再分发时须适当署名、附上许可链接，并注明有无修改。Lean4Human 按原 PR 和验证回执记录贡献归属。[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

PR 作者在正文确认授权。引用外部论文、证明和代码时注明来源。提交中纳入他人材料时，标明来源及适用许可，附上许可要求的声明，并确认许可允许纳入。每位贡献者就自己有权许可的内容授予该许可。[证明 PR 提交说明](lean/PROOF_SUBMISSION.md#copy-to-the-proof-pr-description)

### 命题 PR 的合并规则

Lean4Human 门户直接使用本模板的 `main` 生成新题仓，并核对新仓的初始文件树。手动使用 GitHub 的「Use this template」时，先将空的 `lean/targets.json` 和两份 `.chrono-harness/template-answers.yml`（分别位于根目录和 `lean/engineering/`）绑定到新仓，再用新仓名运行[安装命令](README.md#初始化与本地检查)。

每个题仓登记一个命题。原文给出结论时登记为 `written-result`，原文提出问题时登记为 `open-question`。完成 Mathesis 来源审核与 Lean 命题检查后标记为 `ready`。题仓从受保护的默认分支执行 `.github/workflows/paper-proof.yml`，读取基线上的命题、环境以及贡献者提交的 Lean 证明。原始运行中的 `plan.json`、`proof-output/receipt.json` 和 `proof-output/kernel.log` 对应受验的 PR、提交和数学结论。[题仓证明工作流](.github/workflows/paper-proof.yml) · [解答提交指南](lean/PROOF_SUBMISSION.md)

Lean4Human 题仓在 `main` 上启用两条 GitHub 规则集。**Lean4Human proof-only main** 要求通过 PR 生成合并提交，启用严格检查，并要求门户 App 签发 **Lean4Human proof-only merge** 状态。这条规则的绕过名单为空。**Lean4Human App-only topic merges** 限定 `main` 的更新权限，仅允许门户 App 在合并 PR 时绕过更新限制。

门户发布管理员使用空请求体调用 `POST /api/v1/admin/problems/{problemId}/proof-attempts/{run}/{attempt}/merge`，合并已归档证明运行对应的 PR。App 用存档回执和当前受保护基线复核这个 PR。GitHub 确认落地提交的两个父提交和受验文件树后，接口返回 `mergeCommitSha`。[门户合并流程](https://github.com/the-omega-institute/lean4human/issues/88)

首个通过验证并合入受保护 `main` 的证明 PR 决定题仓维护者。门户以该 PR 作者的 GitHub 数字 ID 为准。之后，门户只受理该维护者提交的证明更新。每次从当前受保护的 `main` 开始，可更新本题的 `lean/proofs/<id>/Solution.lean` 或 `lean/proofs/<id>/Modules/` 下的 Lean 辅助文件。工作流会用 Lean 重验同一个已准入命题，并为这次更新保存原始回执。仅执行命题演绎的运行不会产生证明回执。[证明准入登记](lean/engineering/proof-gate.json)

Lean4Human 题仓在受保护的登记表设置 `allow_solution_updates`。新题仓从本模板取得该设置及固定的证明与发布工作流。现有题仓迁移时始终保留 App 必需状态。旧检查器拒绝新的登记字段，所以要先升级检查器版本及匹配的两份工作流，再在受保护的登记表启用 `allow_solution_updates`。每次迁移 PR 都需要门户 App 签发必需状态。保留已有命题、工具链及历史回执链接，在落地后的 `main` 核验工作流。

模板固定的文件检查支持带原生验证分类的预留登记后，在受保护的目标准入 PR 中，按示例向根目录的 `.chrono-harness/FILEMAP.json` 添加 `reserved_files`，将两处 `TARGET_ID` 替换为本仓 `lean/targets.json` 中的实际目标键。新增的命题、原文和准入证据按需用普通文件行登记。准入时保持 `main` 上没有解答。确认两条预留已合入受保护的 `main` 后，再开放证明提交或公开题目。首次证明 PR 可新增该目标的 `Solution.lean` 及 `Modules/` 内任意层级的 Lean 辅助文件。**Template file checks** 校验登记，题仓的 **Paper target contribution** 工作流用 Lean 校验证明并保存回执。升级模板时保留根登记表中的预留条目。[登记示例](#register-future-proof-files)

贡献者可查阅[中文贡献规范](CONTRIBUTING.md)或[英文贡献说明](#contributing)。
