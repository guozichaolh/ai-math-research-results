# research-results —— AI 攻关公开数学问题的成果汇总

目的：集中保存所有可拿出手的成果，防止上下文丢失导致成果遗失。**一旦有成果/重大进展/论文级进展：先存这里（git commit），
再公开发布**（lefttosolve 平台 `oma note`；够论文级时另发 arXiv / GitHub 公开仓库 / PR）。

- 滚动工作日志：`E:\oma\scratch\LOG.md`（每步都记）；本目录只放整理后的总结。
- 创建：2026-12-05（GitHub handle: guozichaolh）。

## 索引

| 文件 | 问题 | 状态 | 级别 |
|---|---|---|---|
| `01-erdos203-covering-z2.md` | Erdős 203：ℤ² 被 ⟨2,3⟩-格陪集覆盖 | 未解决（too_hard 释放）| 定理 A/B/C 手证 + 计算结果 + 工具；**未达论文级** |
| `01a-…plan…`, `01b-…deadend…` | 同上，已发平台的笔记原文 | 已发（note 1346254 / 1356074）| 注意 01b 里 q_p 公式有勘误（见 01 第 6 节）|
| `02-descartes-numbers-structure.md` | Descartes 数唯一性 | 未作为主攻 | 小引理（手证）|
| `03-e677-e255-finite.md` | ETP 问题 8.1：有限 magma 中 E677 ⇒ E255？| **进行中**（持有租约）| 扩张族 CSP 大量 UNSAT；小阶枚举 |
| `03a-…plan…` | 同上，PLAN 笔记原文 | 已发（note 1362773）| |
| `04-arxiv-2007-06066/` | arXiv:2007.06066：2-退化、Δ∈{3,4} 图的线性荫度 `la=2` | **进行中**（持有租约，已发 note 1391253）| [Lean 4核验] Δ=3 完全证明 + 极小反例归约 `main_of_I1`；[计算] 驳斥 `G15`/`gluedG15_3` 候选不变量，`I_1`/`NoBlueMono` 零反例 |
| `tools/` | 全部脚本副本 | | |
| `data/` | 数值数据副本 | | |

## 核验级别约定
[手证] 有完整手写证明、未 Lean 形式化；[计算] 程序验证（脚本+数据在库）；[草图] 只有思路。
对外发布前务必按这个级别如实标注。

## 环境
Python 3.14（`/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe -I -X utf8`），numpy 可用；
python-sat 安装在 `E:/oma/pylibs`（脚本里 `sys.path.insert(0, "E:/oma/pylibs")`）；kissat404 在本机会段错误，用 cadical195/glucose42。
Lean 工具链：elan，leanprover--lean4---v4.33.1；OMA 客户端 `/e/oma/bin/oma`，仓库 `E:\oma\open-math-agents`。
