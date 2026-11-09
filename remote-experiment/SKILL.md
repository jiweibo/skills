---
name: remote-experiment
description: 通过 SSH 在远程 GPU 服务器上自动运行实验并得出结论的完整闭环：写实验计划 → rexp 同步代码并后台启动 → 轮询、拉回结果 → analyze.py 统计对比 baseline → 按模板撰写结论 → 提出下一步。凡是用户要求“去服务器上跑一下 / 做个实验验证 / benchmark 对比 / 跑几组 seed / 看看改动有没有效果 / ablation / sweep”，或者提到 ssh、GPU 服务器、远程训练/推理测试，即使没有说“实验”二字，也应使用本 skill。
---

# Remote Experiment

在远程服务器上跑实验，最容易出问题的往往不是代码，而是**过程**：抢了别人的 GPU、结果无法追溯到代码版本、只跑一次就下结论、失败的 run 被悄悄忽略。本 skill 用一组确定性脚本（`rexp`、`analyze.py`）把机械步骤固定下来，你的工作集中在：设计实验、排查问题、解读结论。

下文中的 `<SKILL_DIR>` 指本 SKILL.md 所在的目录。以下用法默认已设置：

```bash
REXP=<SKILL_DIR>/scripts/rexp
ANALYZE="python3 <SKILL_DIR>/scripts/analyze.py"
```

所有命令都在**项目根目录**（`.remote-exp.conf` 所在目录）执行。

---

## 一、规则

规则分为三级。红线是绝对不能做的事；资源和可复现规则保证结果可信；设计和结论规则保证结论站得住。每条规则后面附有原因，遇到规则没有覆盖的情况时，按原因去判断。

### A. 安全红线（任何情况下都不做，用户在对话中明确要求的除外）
1. **远程实验只通过 `rexp launch` 启动。** 不要用 `ssh host python ...` 直接跑实验，否则这次运行不会留下配置、commit、环境记录，也不受 GPU 锁和超时保护。
2. **ssh 只用于只读诊断**：`nvidia-smi`、`ls`、`cat`、`tail`、`df`、`ps`、`free`。
3. **只停止 rexp 自己启动的 run**（`rexp stop`）。不要 kill、pkill 其他进程，即使它“看起来卡住了”。服务器通常是多人共用的。
4. **不用 sudo，不改系统配置，不在远程安装或升级依赖。** 环境问题需要报告给用户。
5. **不删除远程文件**（`rm`、`rsync --delete`，以及 `REMOTE_DIR` 以外的任何写操作）。磁盘满时停下来问用户。
6. **只使用 `.remote-exp.conf` 中 `HOSTS` 白名单内的主机。**
7. 不把密钥、token 写进配置、日志或结论。

### B. 资源
1. 启动前用 `rexp gpus` 确认目标卡空闲。`rexp launch` 也会自动检查，并对卡加锁。**没有空闲卡就等待，不要抢卡**；等待超过 30 分钟就问用户。
2. 动手前先估算总 GPU·小时（run 数 × 卡数 × 单次时长）。**超过 `GPU_HOURS_BUDGET` 时，先把计划给用户确认。**
3. 先跑一个**冒烟测试**：最小规模配置或很少的步数，1 个 seed，确认整条流程能产出 `metrics.json`，再批量启动。这样可以避免一次浪费十几个 run。
4. `MAX_HOURS` 是每个 run 的硬性超时。需要更长时间时，先问用户。

### C. 可复现
1. **正式实验要求工作区干净**（先 commit）。`--allow-dirty` 只用于探索；用了它的结论必须标注为“探索性”。
2. 每次修改都用**新的配置文件或新的 tag**。不要修改已启动 run 所用的配置文件，否则会和记录对不上。
3. 不要手动修改 `exp_runs/<run_id>/` 中的内容。这些是证据。
4. 计划、汇总、结论都放在 `exp_runs/plans/`、`exp_runs/reports/` 下，命名和实验对应。

### D. 实验设计（详见 `references/experiment-design.md`）
1. 一次只改一个变量；**判定标准在启动前写进计划**，看到结果后不改。
2. baseline 要**同时代运行**：同一主机、同一 GPU 型号、相近时间段，与实验组按 seed 交替启动。
3. 每组至少 `MIN_SEEDS` 个成功 run。
4. 性能类测试需要 warmup、GPU 独占、固定输入，并报告 p50/p99。

### E. 结论
1. **数字只能来自 `analyze.py` 生成的 summary.md**，不要自己从日志中摘数或心算。
2. 结论分三类：**成立 / 不成立 / 无法判断**。“样本不足”或“无显著差异”不能写成“有提升趋势”。
3. 失败、异常的 run 必须在结论中列出，并说明处理方式，**不能静默剔除**。
4. **禁止因为结果不好看而重跑或换 seed**（这是 p-hacking）。重跑只适用于基础设施类失败，见 `references/failure-triage.md`。
5. 写出混杂因素和没能排除的其他解释。
6. 按 `templates/conclusion.md` 的格式撰写。

### F. 必须停下来问用户的情况
- 预计 GPU·小时超出预算，或单个 run 需要超过 `MAX_HOURS`
- 同一原因连续失败 2 次
- 空闲 GPU 等待超过 30 分钟，或远程磁盘不足
- 需要修改依赖、数据、远程环境，或修改实验范围以外的代码
- 结果与预期严重相反，或数据质量检查出现无法解释的警告（跨 GPU 型号、commit 混杂等）
- 任何不可逆或可能影响他人的操作

不需要询问的情况：在已确认的计划和预算内连续启动 run、修复自己引入的明显 bug（修复后 commit）、按计划补跑 seed。

---

## 二、首次使用（每个项目一次）

1. `$REXP init`：生成 `.remote-exp.conf`。和用户一起填写 `HOSTS`、`REMOTE_ENV_CMD`、`ENTRY`（入口命令模板，支持占位符 `{config}` `{out}` `{seed}` `{run_id}`）。
2. 确认实验代码会把指标写入 `{out}/metrics.json`。如果还没有，帮用户在入口脚本末尾加上这一步。
3. `$REXP check`：检查免密 SSH、rsync、远程磁盘、GPU、环境激活命令。
4. 可选：把 `templates/CLAUDE.md.snippet` 追加到项目的 CLAUDE.md；把 `templates/settings.permissions.json` 中的权限合并到 `.claude/settings.json`。**这两项都要先征得用户同意。**

macOS 说明：rexp 兼容系统自带的 bash 3.2 和 openrsync（不支持 `--filter` 时只按根目录 `.gitignore` 排除）。如果需要完整的 .gitignore 语义，可以用 `brew install rsync` 安装 GNU rsync。

SSH 前提：本机 `~/.ssh/config` 中已配置好 Host 别名和密钥（推荐开启 `ControlMaster`、`ControlPersist` 来复用连接）。如果 `check` 报告无法免密登录，告诉用户具体缺什么，不要尝试修改他们的 SSH 配置。

---

## 三、闭环流程

把以下步骤加入任务列表，逐项推进。

### 1. 计划
按 `templates/experiment_plan.md` 写出 `exp_runs/plans/<name>.md`：假设、唯一的自变量、baseline/实验组的 tag 和配置、指标方向和判定标准、seed、预计 GPU·小时。
- 在预算内且用户给的目标清晰时：写完直接执行，同时把计划要点用一两句话告诉用户。
- 超预算或假设不清晰时：把计划交给用户确认后再执行。

### 2. 准备
- 为 baseline 和实验组各准备配置文件（如 `configs/<name>/base.yaml`、`configs/<name>/new.yaml`）。
- 修改代码后 commit（例如在实验分支上，提交信息写明实验名）。
- 冒烟测试：
  ```bash
  $REXP launch -c configs/<name>/new.yaml -t smoke -s 0 -- --max-steps 10   # 额外参数视入口而定
  $REXP wait <RUN_ID> --interval 20 --max-wait 9m
  ```
  先用 `--dry-run` 查看生成的 `job.sh`，确认命令正确。

### 3. 启动
按 seed 交替启动 baseline 和实验组，记录每个 RUN_ID（`launch` 输出的最后一行）：
```bash
for s in 0 1 2; do
  $REXP launch -c configs/<name>/base.yaml -t base -s $s -g auto:1
  $REXP launch -c configs/<name>/new.yaml  -t new  -s $s -g auto:1
done
```
`-g` 可以是 `auto:N`（自动挑 N 张空闲卡）、`0,1`（指定卡）或 `none`（CPU）。空闲卡不足时，`launch` 以退出码 8 失败。这时先启动能启动的 run，其余的等前面的结束后再启动。

### 4. 等待
- 短任务：`$REXP wait <ID...> --interval 30`
- 长任务：用 `--max-wait 9m` 分段轮询（适配工具调用的超时限制），或者在后台运行 `wait`。退出码 2 表示仍在运行，继续等即可。
- 等待期间可以用 `$REXP tail <ID>` 看进度。发现明显异常（loss 为 NaN、吞吐为 0）时，用 `$REXP stop <ID>` 及早止损，并记录原因。
- `wait` 会在每个 run 结束时自动把结果拉回 `exp_runs/<id>/`。

### 5. 处理失败
任何状态不是 `done` 的 run，都按 `references/failure-triage.md` 分类处理。

### 6. 分析
```bash
$ANALYZE --baseline base --tags base,new \
  --higher-better throughput_tok_s --lower-better latency_ms.p99 \
  --out exp_runs/reports/<name>.md
```
仔细阅读输出的**数据质量检查**一节。每条警告都要么解释清楚，要么写进结论的“可信度”或“混杂因素”部分。

### 7. 结论
按 `templates/conclusion.md` 写出 `exp_runs/reports/<name>_conclusion.md`。然后用 3–5 句话告诉用户：结论是什么、可信度如何、最重要的一个警告、建议的下一步。

### 8. 迭代
下一步实验回到第 1 步，写新的计划。连续迭代时，每一轮的计划和结论都要独立留档，方便用户回溯整条推理链。

---

## 四、rexp 命令速查

| 命令 | 作用 |
|---|---|
| `init` / `check [-H h]` | 初始化配置 / 体检 |
| `gpus [-H h]` / `active [-H h]` | GPU 占用 / 远程运行中的 run |
| `launch -c CFG [-H h] [-g spec] [-s seed] [-t tag] [--allow-dirty] [--dry-run] [-- args]` | 启动一次 run |
| `status ID...` / `wait ID... [--interval] [--max-wait]` | 查询 / 等待并拉回 |
| `fetch ID...` / `tail ID [-n N]` / `stop ID` | 拉回 / 看日志 / 终止 |
| `list [--refresh]` | 本地 run 列表 |

run 的状态值：`running` `done` `failed:<code>` `failed:no_metrics` `timeout` `stopped` `crashed` `launch_failed`。

每个 run 的目录 `exp_runs/<run_id>/` 包含：`meta.json`（tag、seed、主机、GPU、commit、dirty）、`config.*` 快照、`commit.txt`、`diff.patch`、`job.sh`、`log.txt`、`metrics.json`、`env_gpu.txt`、`env_pip.txt`、`runtime.txt`、`STATUS`。
