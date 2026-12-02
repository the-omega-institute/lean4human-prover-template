# 本仓维护约定

[English](PROJECT.md) · **简体中文**

- 本仓维护的文档以英文为默认语言。修改 README 或维护约定时，同步对应的中文版本并保留语言切换链接。站点的语言顺序在 `site.toml` 中设置。
- 模板随空的 `lean/targets.json` 发布。每个下游实例由维护者提供一个命题、完整假设和可固定的原文定位，并通过 Mathesis 在该实例登记唯一目标 `P`。解答初始可空，贡献者可以证明 `P` 或 `¬ P`。
- `books/` 保留两本上游参考书源码。`site.toml` 通过 `[books].hide` 将其从书库检查和出版中隐藏。作者样例使用 Mathesis 自带的 `note.tex` 和 `lean/demo/`。
- `README.md` 是本仓的工作区说明，由本仓维护。使用 `harness-setup` 安装证明工作区。Mathesis 的 `fill` 和 `front` 会生成论文仓库的 README，属于论文目录发布流程。
- 书库基线由 `template.toml` 和 `template-manifest.json` 记录，Mathesis 层的来源及清单由 `template.d/` 记录。工作区的目标、证明和独立工作流由本仓维护。书库的 `trureturing.lock.json` 仅由 `./tbook pin` 写入，Lean 工作区环境由 Mathesis 安装器固定。

本次安装采用 [书库 v1.31.0](https://github.com/the-omega-institute/trureturing-books-template/tree/6dcdb62dce8a87f7a05541cca9382d79bdf45e16) 与 [Mathesis 0.8.6](https://github.com/mathesis-papers/paper-template/tree/9454665cd7b6332e2b0d43c4b161be4b7fb7c180)。

## 命题 PR 的合并规则

维护者先固定唯一的 `ready` 目标。原文给出结论时登记为 `written-result`，原文提出开放问题时登记为 `open-question`。随后为该项目的 `main` 启用必需工作流。在 `the-omega-institute` 组织中，规则使用模板源仓库 ID `1479728351`。若题仓所在组织从自己的策略镜像运行工作流，请填写该镜像的数字仓库 ID，并确认镜像包含同一固定提交。两种配置均使用源路径 `.github/workflows/paper-proof-decision.yml`，源提交 `6df31967dfebf20d8e49712febbe92b029928e78`。组织规则的目标仓库 ID 应是接收证明的仓库。首次安装及维护时应保留独立的维护流程。空模板可直接用于生成新项目。[工作流源码](https://github.com/the-omega-institute/lean4human-prover-template/blob/6df31967dfebf20d8e49712febbe92b029928e78/.github/workflows/paper-proof-decision.yml)

该工作流读取基线登记、固定的目标与工具链，检查当前 PR 的解答。Lean 验证通过后，运行摘要会显示 `proved` 或 `disproved`。随运行保留的 `plan.json`、`receipt.json`、`kernel.log` 可核对 PR、提交、目标摘要和结论。未取得有效结果时，命题仍为待定。固定工作流及其验证命令登记在 [proof-gate.json](lean/engineering/proof-gate.json)。

从 GitHub 的「Use this template」生成新仓后，维护者须在首次登记命题前将空的 `lean/targets.json`、根目录与 `lean/engineering/` 下的两个 `.chrono-harness/template-answers.yml` 中的仓库身份改为新仓，并用新仓名运行[中文 README 中的安装命令](README.zh.md#初始化与本地检查)。这项初始化只适用于尚无目标、解答和凭据的新仓。核对完仓库与目标的归属后再开放证明 PR。

维护者通过单独的维护 PR 提交命题原文、定义、假设或依赖的变更。在 A008365 的一次工作流修复中，维护规则只放行指定 PR 的固定基线、候选提交和合并树；修复合入后恢复了证明规则。既有数学回执中的基线、目标摘要与解答摘要都指向受验的原版本。固定判官还会拒绝替换已经保留了解答的命题。[维护 PR](https://github.com/the-omega-institute/lean4human-prover-example-a008365/pull/6) · [公开回执](https://github.com/the-omega-institute/lean4human-prover-example-a008365/releases/tag/paper-proof-pr-4-bf0d8f8e5c27235e68877a78d4a7d2500accb6fd)
