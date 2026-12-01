# 本仓维护约定

- 本仓以 Mathesis 的 standalone 入口维护独立证明工作区。维护者收到原始命题、完整假设和可固定的原文定位后，在 `lean/targets.json` 登记唯一目标，初始状态为开放。初始化保留空表。
- `books/` 保留两本上游参考书源码。`site.toml` 通过 `[books].hide` 将其从书库检查和出版中隐藏。作者样例使用 Mathesis 自带的 `note.tex` 和 `lean/demo/`。
- `README.md` 是本仓的工作区说明，由本仓维护。使用 `harness-setup` 安装证明工作区。Mathesis 的 `fill` 和 `front` 会生成论文仓库的 README，属于论文目录发布流程。
- 书库基线由 `template.toml` 和 `template-manifest.json` 记录，Mathesis 层的来源及清单由 `template.d/` 记录。工作区的目标、证明和独立工作流由本仓维护。书库的 `trureturing.lock.json` 仅由 `./tbook pin` 写入，Lean 工作区环境由 Mathesis 安装器固定。
