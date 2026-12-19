# HUMAN.md

`ai-data/` 是给 AI 代理与自动化工具使用的项目上下文目录，**不参与页面渲染**，也不是站点数据源。

## 目录内容

| 文件 | 作用 |
| --- | --- |
| `ROBOT.md` | 给 AI 代理的操作手册：硬性规则、阅读顺序、命令、验证清单 |
| `HUMAN.md` | 本文件，只说明该目录的用途与维护方式 |
| `index.json` | AI 站点地图：页面、数据源、文档与排除项的机器可读清单 |

后续如需放入提示词、结构化上下文或索引文件，也统一放在这里；站点数据仍只放 `build/data/`，两者不要混用。

## 职责边界

这个目录**不重复**其他文档的内容，避免多处维护产生冲突：

- 项目介绍、页面列表、部署方式 → 根目录 [`README.md`](../README.md)
- 数据管线、生成脚本用法 → [`build/README.md`](../build/README.md)
- 数据字段规范 → `build/data/boss.txt`、`build/data/item.txt`

## 维护方式

- 新增或调整 AI 协作规则时，改 `ROBOT.md`；
- 新增、删除或重命名站点页面时，同步更新 `index.json` 的 `pages`；
- 任何对 `index.json` 的修改都要同步更新其顶层的 `updated`（`YYYY-MM-DD`）；
- 只有目录用途、文件清单变化时才改本文件；
- 若项目结构或流程发生大改，先更新 `README.md` / `build/README.md`，再回来检查 `ROBOT.md` 和 `index.json` 是否需要同步。

## 注意

- 该目录会随站点发布（未被 `.gitignore`、`.assetsignore` 或 `robots.txt` 排除）；
- 不要放密钥、玩家隐私或大体积资源；
- 内容面向机器阅读，优先短句、明确规则，不写宣传性文案。
