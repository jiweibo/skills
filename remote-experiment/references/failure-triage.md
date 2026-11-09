# 失败排查手册

当 `rexp wait` 返回非 0，或 run 的状态不是 `done` 时，先读 `exp_runs/<run_id>/log.txt` 的末尾（`rexp tail <id> -n 100`，或者在拉回结果后直接读本地文件），按下表分类处理。**每次失败都在 conclusion 的“与计划的偏差”中记录。**

| 状态 / 现象 | 可能原因 | 处理 |
|---|---|---|
| `launch_failed` + “GPU x 已被占用 / 空闲 GPU 不足” | 别人或自己的 run 正在使用 | 换卡（`-g auto:N`）或等待；**不要抢卡**。等待超过 30 分钟就问用户 |
| `launch_failed` + “磁盘剩余 …” | 远程磁盘满 | 停下来问用户，不要自行删除文件 |
| `launch_failed` + “活跃 run 达到上限” | 并发数到达上限 | 等前面的 run 结束 |
| `failed:1` + `CUDA out of memory` | 显存不足 | 优先减小 batch / 序列长度，或用更多卡；注意这会改变实验条件，baseline 要同步调整 |
| `failed:1` + Python Traceback（ImportError、KeyError…） | 代码 bug / 配置错误 | 本地修复 → commit → 重新 launch。同一原因连续失败 2 次就停下来问用户 |
| `failed:1` + `ModuleNotFoundError` / 版本冲突 | 远程环境问题 | **不要**自行 pip install 或升级依赖，报告给用户 |
| `failed:no_metrics` | 程序正常退出，但没有写 `metrics.json` | 检查实验代码中写 `{out}/metrics.json` 的逻辑 |
| `timeout` | 超过 MAX_HOURS | 先确认是不是卡住了（看日志最后的时间戳）。如果确实需要更长时间，问用户是否调大 MAX_HOURS |
| `crashed` | 进程被外部杀掉（OOM killer、机器重启、他人 kill） | 查看 `dmesg` 需要权限，一般无法查看；可以重试 1 次，再失败就报告 |
| `stopped` | 被 `rexp stop` 终止 | 预期行为 |
| `wait` 显示 unreachable | 网络或 SSH 问题 | run 在远程不受影响，稍后重新执行 `rexp wait` |

## 重跑原则
- 只有**基础设施类失败**（crashed、网络、他人抢卡）可以直接重跑 1 次。
- 代码类失败要先修复并 commit；修复后整组（包括已经成功的 seed）是否需要重跑，取决于修改是否影响结果。如果影响，必须整组重跑。
- **禁止**因为结果“不好看”而重跑或换 seed。结果不符合预期时，应当分析原因、写入结论，并询问用户。
