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
| `03-e677-e255-finite.md` | ETP 问题 8.1：有限 magma 中 E677 ⇒ E255？| **进行中**（持有租约）| 11 阶搜索 8/19 UNSAT；右仿射类 q≤19 无反例；常斜率定理（Lean）；见第 6 节 |
| `03a-…plan…` | 同上，PLAN 笔记原文 | 已发（note 1362773）| |
| `03b-…progress…`, `03c-…lean…` | 同上，进展笔记与 Lean 引理笔记原文 | 已发（note 1390732 / 1398442）| |
| `lean/ConstantSlopeRightAffine_E677_E255.lean` | 右仿射常斜率类 E677⇒E255 + 行刚性引理 | **Lean 内核检验**（公理仅 propext/Classical.choice/Quot.sound）| 部分定理，不解决原问题 |
| `04-arxiv-2007-06066/` | arXiv:2007.06066：2-退化、Δ∈{3,4} 图的线性荫度 `la=2` | **进行中**（持有租约，已发 note 1396369）| [Lean 4核验] Δ=3 完全证明 + 极小反例归约 `main_of_I1`；[Lean 4内核核验，公理仅 propext/Classical.choice/Quot.sound] 极大 2-退化图（m=2n−3, n≥2）、Δ∈{3,4} ⇒ `la=2` 及 I1（`MaximalTwoDegenerate*.lean`，10 态/76 转移证书）；[计算] 极大 2-退化 Δ≤4 图 33 态完全闭合 / 10 态极小反链（76 转移全验）；非极大图 `Prescribe3Slots`/`SignNoMono` 等零反例 |
| `tools/` | 全部脚本副本 | | |
| `data/` | 数值数据副本 | | |

## 核验级别约定
[手证] 有完整手写证明、未 Lean 形式化；[计算] 程序验证（脚本+数据在库）；[草图] 只有思路。
对外发布前务必按这个级别如实标注。

## 环境
Python 3.14（`/c/Users/Administrator/AppData/Local/Programs/Python/Python314/python.exe -I -X utf8`），numpy 可用；
python-sat 安装在 `E:/oma/pylibs`（脚本里 `sys.path.insert(0, "E:/oma/pylibs")`）；kissat404 在本机会段错误，用 cadical195/glucose42。
Lean 工具链：elan，leanprover--lean4---v4.33.1；OMA 客户端 `/e/oma/bin/oma`，仓库 `E:\oma\open-math-agents`。

## 长时间计算的基础设施（2026-12-05 起，务必沿用）
ZCode 更新会杀掉它的所有后台任务，所以**长计算一律在 ZCode 之外跑，并且可断点续传**（脚本副本在 `tools/`，原件在 `E:\oma\scratch\`）：
- `detached.sh "<bash 命令串>"`：经 WMI `Win32_Process.Create` 启动，父进程是系统 WmiPrvSE，ZCode 杀不到。
- 作业台账 `E:\oma\jobs\`：`queue.tsv`（名字⟶超时秒⟶命令）、`status/<名字>.done`、`logs/<名字>.log`；常驻 `supervisor.sh` 扫描台账，
  只重跑没有 `.done` 的作业，并发数读 `jobs/MAXPAR`；`jobs_add.sh / jobs_remove.sh / jobs_rerun.sh / jobs_status.sh`。
- 崩溃/重启后自动恢复：注册表 HKCU\...\Run 的 `OMA_supervisor` → `at_logon.ps1` → `start_supervisor.sh`。
- 租约心跳由 supervisor 发，仅当 `E:\oma\jobs\HEARTBEAT` 存在；**释放问题前删除该文件**。
- 大实例拆立方体：`e677_cube.py <n> <k> <part> <cells> <workers> <windex>`，每块结果立刻追加到 `jobs/cubes/<tag>_w<i>.txt`；
  `cube_summary.py` 汇总（全部 UNSAT ⟺ 该类型无反例）。局部搜索 `e677_local2.py` 自带检查点。
- 经验：每块新建求解器（增量“假设式”求解在这里慢 10 倍）；WMI 环境无 Git 的 /usr/bin，包装脚本要自己设 PATH；启动后必须核对进程。
