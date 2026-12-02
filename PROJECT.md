# 本书库的项目规则

本文件归本书库所有，模板更新不会覆盖它；`CLAUDE.md` 会引入它。在这里写只适用于本书库的约定，例如：

- 目标读者与文风；
- 术语表与译名约定；
- 本书库额外的发布或评审流程。

（模板仓库自身没有额外规则。）

## #4 / #17 固定命题判定

Mathesis 布局将 `.github/workflows/paper-proof.yml` 和
`paper-publish.yml` 标为论文工作区的工作流。组织规则从独立来源提交读取
`.github/workflows/paper-proof-decision.yml`。论文的 `main` 保存本指南和
检查登记，来源提交保存工作流 YAML。
[Chrono Harness 检查登记](lean/engineering/proof-gate.json)

GitHub 的普通 PR 运行提供 PR 合并引用和测试合并 SHA。检查从目标仓库的 API 读取
base 和 head，取回 `refs/pull/<number>/merge`，核对提交及其两个父提交，只检出 base。
同一入口适用于 fork PR。固定 checker 从 base 读取唯一 `ready` 的 `open-question`
或 `written-result`、原文与固定环境，并从 head 的 Git 对象读取解答。它在 Mathesis 离线沙箱执行
`paper-verify`，由 `paper-aggregate PLAN RECEIPT` 核对回执的身份、输入和内核证据。
Lean 核验 `wishpool_solution : wishpool_target_prop` 时，回执和聚合结果都是 `proved`。
核验 `wishpool_disproof : ¬ wishpool_target_prop` 时，回执为 `disproved`。
开放问题的聚合结果为 `disproved`，书面结论的聚合结果为 `source-conflict`，
两种情况对固定命题的判定方向均为 `disproved`。
检查核对受保护目标、计划和回执的 kind，以及原始回执的 verdict 和内核日志摘要。
通过前重新读取 PR，核对当前 base、head 和测试合并 SHA，并在运行摘要记录方向和原始聚合结果。

固定的核心版本为 `55048672a6a06975ea8b588e2d4e93f374581cda`。上游贡献工作流
独立产生 `paper-proof-<PR>-<attempt>` 回执，回执发布器异步消费它。上游工作流
没有 `workflow_call` 或同步回执交付入口。判定检查在同一次必需工作流运行内取得
自己的原始回执，因此两个工作流同时运行时，各构建一次环境并执行一次内核检查。

### 生效顺序

1. 使用发布版安装 #2 的空工作区，再走既有受控维护入口完成 #3 的原文与命题登记。
   将本指南和检查登记合入 `main`。通过 Mathesis 布局检查，核对
   `docs/layer-mathesis/harness/harness.lock.json`、`lean/targets.json`、
   固定环境和两份上游工作流。checker 固定版本变化时，更新规则源并重做验收。
2. 发布可被 GitHub Actions 读取的独立规则源。组织规则的 `workflows` 项填写规则
   源的 `repository_id`、工作流 `path` 和完整 `sha`，核对规则回读和实际运行来源。
   生产规则只覆盖仓库 ID `1479728351` 的 `refs/heads/main`。待安装和登记合入后
   再启用。检查只接受唯一的就绪目标和对应的解答 PR。启用后的维护走既有受控入口。
   工作流使用普通 PR 合并。组织规则触发 `pull_request` 的 `opened`、`synchronize`
   和 `reopened`，按规则的目标范围和运行时事件校验限定仓库和分支。
3. 核实规则强制检查当前测试合并提交，并对更新 head 或 base 后的旧运行判为失效。
   如平台仍认可旧基线上的结果，部署时使用仓库已有的严格时效规则并实测。
   核对普通贡献者的合并约束，以及 fork PR 的运行、缺失或取消检查。GitHub 可能根据目标仓库
   的 fork 设置要求先批准运行。规则加入时已打开的 PR 需要新的受支持事件才会运行检查。
   [GitHub 规则工作流说明](https://docs.github.com/en/enterprise-cloud@latest/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets#require-workflows-to-pass-before-merging)

### 独立 PR 验收

在两个隔离验收仓库安装同一发布版，使用各自的默认分支 `main`。各仓库将一个验收用
等式写成提问，提交对应原文、准备材料及独立审计，按正常维护入口登记为唯一的
`ready`、`open-question` 目标，基线保持无解答。为各仓库的 `main` 应用规则，
指向与生产部署相同的工作流源路径和完整 SHA。
[固定的数学样例](https://github.com/the-omega-institute/mathesis/tree/55048672a6a06975ea8b588e2d4e93f374581cda/sdk/proof-harness/tests/fixtures/paper)

- 正证 PR 只添加 `lean/proofs/add-zero/Solution.lean`，以 `Nat.add_zero` 证明
  `∀ n : Nat, n + 0 = n`。核对内核日志、原始回执、`proved` 和规则的合并判定。
- 否证 PR 只添加 `lean/proofs/zero-equals-one/Solution.lean`，以 `Nat.zero_ne_one`
  证明 `¬ ((0 : Nat) = 1)`。核对内核日志、原始回执、`disproved` 和规则的合并判定。
- 对已登记的书面结论执行相同的正证和否证检查。否证通过时，核对摘要同时记录
  `disproved` 和 `source-conflict`，制品内的回执仍记载 `disproved`。
- 在保留的验收基线上验证同时变更目标与解答的 PR 被 `paper-plan` 拒绝。
  核对没有有效解答的 PR、缺失或取消的运行都无法通过规则。保留基线至相应结果取得。
- 记录每次 PR 的 base、head、测试合并 SHA、工作流来源 SHA、run ID、attempt 和
  规则判定。两个方向完成后检查实际合并范围与相应 SHA。正式命题的待证状态以生产
  清单和证明目录为准。
