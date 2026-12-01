# lean4human 证明工作区

本仓使用 Mathesis 为一个由维护者登记的原文命题收集 Lean 证明。克隆后，在仓库根目录用 `./tbook template status` 查看书库和 Mathesis 两层的安装状态。

## 初始化与本地检查

仓库已安装 Mathesis 工作区。新检出可直接运行布局检查。维护者需要重建安装文件时，可重跑同一条初始化命令。

```sh
bash docs/layer-mathesis/mathesis harness-setup --repository the-omega-institute/lean4human-prover-template --branch main
bash docs/layer-mathesis/mathesis check --layout-only
```

初始化生成 `lean/targets.json` 并固定 Lean 和 Mathlib 环境。登记表为空时，安装报告为 `workspace-installed`、`research_ready: false`。维护者登记并开放唯一命题后才接受证明。命题经固定检查验证并有对应的证明凭据时，才记为已证明。

## 本地样稿与 Lean demo

- `docs/layer-mathesis/manuscript/note.tex` 是 Mathesis 的 LaTeX 样稿。复制到自己的写作目录，填写实际作者、陈述和参考文献。
- `lean/demo/` 是初始化安装的独立 Lean 练习。已安装 Lean 的贡献者可以在该目录运行 `lake exe cache get && lake build Solution`，编译示例解答。练习中的命题和解答只用于演示。

## 提交证明

1. 从 `lean/targets.json` 找到已开放的命题 ID 与原文定位，并阅读 `lean/targets/<id>/Target.lean`。
2. 可在仓库根目录运行 `bash docs/layer-mathesis/mathesis harness paper-prepare . <id>` 生成供编辑器使用的 Lake 工作区。将 `<id>` 换成登记表中的 ID。
3. 在 `lean/proofs/<id>/Solution.lean` 导入 `Target`，证明 `wishpool_solution : wishpool_target_prop`。需要辅助模块时放在 `lean/proofs/<id>/Modules/`。
4. 向 `main` 发起仅含解答及所需辅助模块的 PR，并查看当前提交的 **Mathesis paper proof** 检查结果。

提交前可查阅仓库的 [贡献与协作规范](CONTRIBUTING.md)。
