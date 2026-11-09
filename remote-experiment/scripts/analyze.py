#!/usr/bin/env python3
"""analyze.py —— 汇总 rexp 实验结果，与 baseline 对比，输出 summary.md / summary.json。

只做确定性的统计，不下结论；结论由人或 Agent 依据 summary.md 撰写。

用法示例：
  python3 analyze.py --baseline base --tags base,new_sched
  python3 analyze.py --baseline base --tags base,k4,k8 --higher-better throughput \
      --lower-better p50_latency,p99_latency --out exp_runs/reports/k_sweep.md

约定：每个成功的 run 目录下有 metrics.json（扁平或嵌套的数值字典，嵌套键用 . 连接）。
"""
import argparse
import json
import math
import os
import random
import statistics
import sys
from collections import defaultdict
from difflib import unified_diff
from pathlib import Path

FINAL_OK = "done"


def load_conf_value(key, default):
    """从项目根的 .remote-exp.conf 读取简单的 KEY=VALUE。"""
    p = Path.cwd()
    for d in [p, *p.parents]:
        f = d / ".remote-exp.conf"
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line.startswith(key + "="):
                    v = line.split("=", 1)[1].split("#")[0].strip().strip("\"'")
                    return v or default
            break
    return default


def flatten(d, prefix=""):
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(flatten(v, f"{prefix}{k}."))
    elif isinstance(d, bool):
        pass
    elif isinstance(d, (int, float)) and math.isfinite(d):
        out[prefix[:-1]] = float(d)
    return out


def read(p, default=None):
    try:
        return Path(p).read_text().strip()
    except OSError:
        return default


def load_runs(runs_dir, tags, run_ids):
    runs = []
    for d in sorted(Path(runs_dir).iterdir()) if Path(runs_dir).is_dir() else []:
        meta_f = d / "meta.json"
        if not meta_f.exists():
            continue
        meta = json.loads(meta_f.read_text())
        if tags and meta.get("tag") not in tags:
            continue
        if run_ids and meta.get("run_id") not in run_ids:
            continue
        status = read(d / "STATUS", "unknown(未拉回?)")
        metrics = {}
        mf = d / "metrics.json"
        if mf.exists():
            try:
                metrics = flatten(json.loads(mf.read_text()))
            except json.JSONDecodeError as e:
                status = f"bad_metrics_json({e})"
        cfg_files = sorted(d.glob("config.*"))
        runs.append({
            "dir": str(d), "meta": meta, "status": status, "metrics": metrics,
            "gpu_name": read(d / "gpu_name.txt", ""),
            "config_text": cfg_files[0].read_text() if cfg_files else "",
            "log_tail": "\n".join((read(d / "log.txt", "") or "").splitlines()[-15:]),
        })
    return runs


def mean_std(xs):
    if not xs:
        return float("nan"), float("nan")
    m = statistics.fmean(xs)
    s = statistics.stdev(xs) if len(xs) > 1 else float("nan")
    return m, s


def bootstrap_delta_pct(a, b, iters=5000, seed=0):
    """b 相对 a 的均值变化百分比，返回 95% percentile bootstrap CI。"""
    if len(a) < 2 or len(b) < 2:
        return None
    rng = random.Random(seed)
    vals = []
    for _ in range(iters):
        ma = statistics.fmean(rng.choices(a, k=len(a)))
        mb = statistics.fmean(rng.choices(b, k=len(b)))
        if ma != 0:
            vals.append((mb - ma) / abs(ma) * 100)
    if len(vals) < iters * 0.9:
        return None
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def welch_p(a, b):
    if len(a) < 2 or len(b) < 2:
        return None
    try:
        from scipy import stats  # type: ignore
        r = stats.ttest_ind(a, b, equal_var=False)
        return float(r.pvalue)
    except Exception:
        return None


def outliers(xs):
    if len(xs) < 5:
        return []
    med = statistics.median(xs)
    mad = statistics.median([abs(x - med) for x in xs])
    if mad == 0:
        return []
    return [i for i, x in enumerate(xs) if abs(x - med) / (1.4826 * mad) > 3.5]


def fmt(x, nd=4):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "–"
    if abs(x) >= 1000 or (abs(x) < 1e-3 and x != 0):
        return f"{x:.4g}"
    return f"{x:.{nd}g}" if abs(x) >= 1 else f"{x:.{nd}f}".rstrip("0").rstrip(".")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", default=load_conf_value("RUNS_DIR", "exp_runs"))
    ap.add_argument("--baseline", required=True, help="baseline 组的 tag")
    ap.add_argument("--tags", default="", help="要比较的 tag，逗号分隔（默认全部）")
    ap.add_argument("--run-ids", default="", help="只分析这些 run_id，逗号分隔")
    ap.add_argument("--metrics", default="", help="只看这些指标，逗号分隔（默认全部）")
    ap.add_argument("--higher-better", default="")
    ap.add_argument("--lower-better", default="")
    ap.add_argument("--min-seeds", type=int, default=int(load_conf_value("MIN_SEEDS", "3")))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    tags = [t for t in args.tags.split(",") if t]
    if tags and args.baseline not in tags:
        tags.insert(0, args.baseline)
    run_ids = [r for r in args.run_ids.split(",") if r]
    hb = set(filter(None, args.higher_better.split(",")))
    lb = set(filter(None, args.lower_better.split(",")))

    runs = load_runs(args.runs_dir, set(tags), set(run_ids))
    if not runs:
        sys.exit(f"在 {args.runs_dir} 中没有找到匹配的 run")

    groups = defaultdict(list)
    for r in runs:
        groups[r["meta"]["tag"]].append(r)
    if args.baseline not in groups:
        sys.exit(f"没有找到 baseline 组 '{args.baseline}'，可用的 tag：{sorted(groups)}")
    order = [args.baseline] + sorted(t for t in groups if t != args.baseline)

    warnings, failed, outlier_notes = [], [], []
    ok = {t: [r for r in groups[t] if r["status"] == FINAL_OK and r["metrics"]] for t in order}

    # ---------- 数据质量检查
    for t in order:
        rs = groups[t]
        for r in rs:
            if r["status"] != FINAL_OK or not r["metrics"]:
                failed.append(r)
        n_ok = len(ok[t])
        if n_ok < args.min_seeds:
            warnings.append(f"组 `{t}` 只有 {n_ok} 个成功 run，少于 MIN_SEEDS={args.min_seeds}，结论只能算初步。")
        seeds = [r["meta"]["seed"] for r in ok[t]]
        if len(seeds) != len(set(seeds)):
            warnings.append(f"组 `{t}` 存在重复 seed：{sorted(seeds)}（重复测量不等于独立样本）。")
        commits = {r["meta"]["commit"][:10] for r in rs}
        if len(commits) > 1:
            warnings.append(f"组 `{t}` 内 commit 不一致：{sorted(commits)}。")
        if any(r["meta"].get("dirty") for r in rs):
            warnings.append(f"组 `{t}` 含未提交改动的 run（--allow-dirty），结论应标记为**探索性**。")
        hosts = {r["meta"]["host"] for r in rs}
        gnames = {r["gpu_name"] for r in rs if r["gpu_name"]}
        if len(hosts) > 1 or len(gnames) > 1:
            warnings.append(f"组 `{t}` 跨多台主机/GPU 型号：hosts={sorted(hosts)} gpu={sorted(gnames)}。")
    all_hosts = {r["meta"]["host"] for r in runs}
    all_g = {r["gpu_name"] for r in runs if r["gpu_name"]}
    if len(all_hosts) > 1 or len(all_g) > 1:
        warnings.append(f"各组之间主机/GPU 不一致（hosts={sorted(all_hosts)}, gpu={sorted(all_g)}），性能指标对比可能有混杂因素。")
    base_commit = {r["meta"]["commit"] for r in groups[args.baseline]}
    for t in order[1:]:
        if {r["meta"]["commit"] for r in groups[t]} != base_commit:
            warnings.append(f"组 `{t}` 与 baseline 的 commit 不同 —— 若改的是代码，这是预期的；否则请确认。")

    # ---------- 指标
    metric_names = sorted({k for t in order for r in ok[t] for k in r["metrics"]})
    if args.metrics:
        want = [m for m in args.metrics.split(",") if m]
        missing = [m for m in want if m not in metric_names]
        if missing:
            warnings.append(f"以下指标在结果中不存在：{missing}")
        metric_names = [m for m in want if m in metric_names]

    result = {"baseline": args.baseline, "groups": {}, "comparisons": [], "warnings": warnings}
    for t in order:
        g = {"n_total": len(groups[t]), "n_ok": len(ok[t]), "metrics": {}}
        for m in metric_names:
            xs = [r["metrics"][m] for r in ok[t] if m in r["metrics"]]
            mu, sd = mean_std(xs)
            g["metrics"][m] = {"n": len(xs), "mean": mu, "std": sd, "min": min(xs) if xs else None,
                               "max": max(xs) if xs else None, "values": xs}
            for i in outliers(xs):
                rid = [r for r in ok[t] if m in r["metrics"]][i]["meta"]["run_id"]
                outlier_notes.append(f"`{t}` / `{m}`：{rid} = {fmt(xs[i])}（中位数 {fmt(statistics.median(xs))}）")
        result["groups"][t] = g

    base = result["groups"][args.baseline]["metrics"]
    for t in order[1:]:
        for m in metric_names:
            a = base.get(m, {}).get("values", [])
            b = result["groups"][t]["metrics"][m]["values"]
            if not a or not b:
                continue
            ma, mb = statistics.fmean(a), statistics.fmean(b)
            delta = (mb - ma) / abs(ma) * 100 if ma != 0 else None
            ci = bootstrap_delta_pct(a, b)
            p = welch_p(a, b)
            if min(len(a), len(b)) < args.min_seeds or ci is None:
                verdict = "样本不足"
            elif ci[0] > 0 or ci[1] < 0:
                up = ci[0] > 0
                if m in hb:
                    verdict = "显著变好" if up else "显著变差"
                elif m in lb:
                    verdict = "显著变差" if up else "显著变好"
                else:
                    verdict = "显著升高" if up else "显著降低"
            else:
                verdict = "无显著差异"
            result["comparisons"].append({"group": t, "metric": m, "baseline_mean": ma, "mean": mb,
                                          "delta_pct": delta, "ci95_pct": ci, "welch_p": p, "verdict": verdict})

    # ---------- markdown
    L = [f"# 实验汇总（baseline = `{args.baseline}`）", ""]
    L.append("> 本文件由 analyze.py 自动生成，只包含统计结果。显著性基于 95% bootstrap 置信区间"
             "（样本少时区间不稳定）；Welch p 值仅在安装 scipy 时给出。")
    L += ["", "## 概览", "", "| 组 | 成功/总数 | seeds | commit | host | GPU |", "|---|---|---|---|---|---|"]
    for t in order:
        rs = groups[t]
        L.append(f"| `{t}` | {len(ok[t])}/{len(rs)} | {sorted(r['meta']['seed'] for r in ok[t])} | "
                 f"{', '.join(sorted({r['meta']['commit'][:8] for r in rs}))}"
                 f"{' (dirty)' if any(r['meta'].get('dirty') for r in rs) else ''} | "
                 f"{', '.join(sorted({r['meta']['host'] for r in rs}))} | "
                 f"{', '.join(sorted({r['gpu_name'] for r in rs if r['gpu_name']})) or '–'} |")
    L += ["", "## 数据质量检查", ""]
    L += [f"- ⚠️ {w}" for w in warnings] or ["- 未发现问题"]

    L += ["", "## 指标", ""]
    for m in metric_names:
        direction = "（越高越好）" if m in hb else "（越低越好）" if m in lb else ""
        L += [f"### `{m}` {direction}", "", "| 组 | n | mean | std | min | max | Δ vs base | 95% CI | p | 判定 |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for t in order:
            s = result["groups"][t]["metrics"][m]
            c = next((c for c in result["comparisons"] if c["group"] == t and c["metric"] == m), None)
            if t == args.baseline:
                tail = "baseline | | | "
            elif c:
                ci = f"[{c['ci95_pct'][0]:+.2f}%, {c['ci95_pct'][1]:+.2f}%]" if c["ci95_pct"] else "–"
                d = f"{c['delta_pct']:+.2f}%" if c["delta_pct"] is not None else "–"
                tail = f"{d} | {ci} | {fmt(c['welch_p'], 3)} | {c['verdict']}"
            else:
                tail = "– | – | – | 无数据"
            L.append(f"| `{t}` | {s['n']} | {fmt(s['mean'])} | {fmt(s['std'])} | {fmt(s['min'])} | {fmt(s['max'])} | {tail} |")
        L.append("")

    L += ["## 失败 / 未完成的 run", ""]
    if failed:
        for r in failed:
            L.append(f"- `{r['meta']['run_id']}`（组 `{r['meta']['tag']}`）：**{r['status']}**")
            if r["log_tail"]:
                L += ["  ```", *["  " + x for x in r["log_tail"].splitlines()[-8:]], "  ```"]
    else:
        L.append("- 无")
    L += ["", "## 异常值（|x - median| > 3.5 × MAD）", ""]
    L += [f"- {o}" for o in outlier_notes] or ["- 无（或样本数 < 5，不做判断）"]

    L += ["", "## 配置差异（各组第一个 run 相对 baseline）", ""]
    base_cfg = groups[args.baseline][0]["config_text"].splitlines()
    for t in order[1:]:
        diff = list(unified_diff(base_cfg, groups[t][0]["config_text"].splitlines(), "baseline", t, lineterm="", n=0))
        extra = {r["meta"].get("extra_args", "") for r in groups[t]} - {""}
        L.append(f"**`{t}`**" + (f"（额外参数：{', '.join(sorted(extra))}）" if extra else ""))
        if diff:
            L += ["```diff", *diff[:40], "```" if len(diff) <= 40 else "... (截断)\n```"]
        else:
            L.append("- 配置文件与 baseline 相同（差异应来自代码或额外参数）")
        L.append("")

    md = "\n".join(L)
    out = Path(args.out) if args.out else Path(args.runs_dir) / "reports" / f"summary_{args.baseline}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md)
    out.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    print(md)
    print(f"\n[analyze] 已写入 {out} 和 {out.with_suffix('.json')}", file=sys.stderr)


if __name__ == "__main__":
    main()
