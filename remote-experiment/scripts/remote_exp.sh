#!/usr/bin/env bash
# remote_exp.sh —— 在远程服务器上执行的辅助脚本（由 rexp 自动同步到 $REMOTE_DIR/.remote-exp/）。
# 不要手动调用；本地统一通过 rexp 使用。
#
# 子命令：
#   gpus                 列出 GPU：idx,mem_used_mb,util_pct,locked_by,free(1/0)
#   preflight            输出磁盘剩余(GB)、活跃 run 数、tmux/setsid 等可用性
#   start RUNDIR         检查并发/磁盘、加 GPU 锁、后台启动 run
#   run RUNDIR           （内部）真正执行实验，写 STATUS
#   status RUNDIR        输出 run 状态（会识别 crashed）
#   stop RUNDIR          终止 rexp 启动的 run（只会杀自己的进程）
#   tail RUNDIR [N]      查看日志末尾
#   active               列出仍在运行的 run
#
# 可通过环境变量调整阈值：GPU_FREE_MEM_MB GPU_FREE_UTIL MAX_CONCURRENT_RUNS MIN_FREE_DISK_GB

set -uo pipefail
HELPER_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK_DIR="$(dirname "$HELPER_DIR")"          # = $REMOTE_DIR
cd "$WORK_DIR" || exit 1
# 按主机名区分：REMOTE_DIR 放在多台机器共享的 NFS 上时，各主机的 GPU 锁和 PID 互不干扰
HOST_TAG=$(hostname -s 2>/dev/null || hostname)
LOCK_DIR="$HELPER_DIR/locks/$HOST_TAG"
ACTIVE_DIR="$HELPER_DIR/active/$HOST_TAG"
mkdir -p "$LOCK_DIR" "$ACTIVE_DIR"

GPU_FREE_MEM_MB=${GPU_FREE_MEM_MB:-1000}
GPU_FREE_UTIL=${GPU_FREE_UTIL:-10}
MAX_CONCURRENT_RUNS=${MAX_CONCURRENT_RUNS:-4}
MIN_FREE_DISK_GB=${MIN_FREE_DISK_GB:-20}
STARTING_GRACE_SEC=120

die() { echo "ERROR: $1" >&2; exit "${2:-1}"; }

# 判断某个 run 是否仍在运行（PID 存活且确实是本脚本的 run 进程）
alive() {
  local rundir=$1 pid
  [[ -f "$rundir/PID" ]] || return 1
  pid=$(cat "$rundir/PID" 2>/dev/null)
  if [[ $pid == starting:* ]]; then
    local ts=${pid#starting:}
    (( $(date +%s) - ts < STARTING_GRACE_SEC )) && return 0 || return 1
  fi
  [[ $pid =~ ^[0-9]+$ ]] || return 1
  kill -0 "$pid" 2>/dev/null || return 1
  if [[ -r /proc/$pid/cmdline ]]; then
    tr '\0' ' ' < "/proc/$pid/cmdline" | grep -q "remote_exp.sh run" || return 1
  fi
  return 0
}

lock_owner() {   # 输出占用该 GPU 的 rundir（锁失效则清理并输出空）
  local f="$LOCK_DIR/gpu$1" owner
  [[ -f $f ]] || return 0
  owner=$(cat "$f" 2>/dev/null)
  if [[ -n $owner ]] && alive "$owner"; then echo "$owner"; else rm -f "$f"; fi
}

cmd_gpus() {
  if ! command -v nvidia-smi >/dev/null 2>&1; then echo "NO_GPU"; return 0; fi
  nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader,nounits |
  while IFS=', ' read -r idx mem util; do
    [[ -z $idx ]] && continue
    owner=$(lock_owner "$idx")
    free=0
    if [[ -z $owner ]] && (( mem < GPU_FREE_MEM_MB )) && (( util < GPU_FREE_UTIL )); then free=1; fi
    echo "$idx,$mem,$util,${owner:+$(basename "$owner")},$free"
  done
}

count_active() {
  local n=0 f rd
  for f in "$ACTIVE_DIR"/*; do
    [[ -e $f ]] || continue
    rd=$(cat "$f")
    if alive "$rd"; then n=$((n+1)); else rm -f "$f"; fi
  done
  echo $n
}

free_disk_gb() { df -Pk . | awk 'NR==2{print int($4/1048576)}'; }

cmd_preflight() {
  echo "disk_free_gb=$(free_disk_gb)"
  echo "active_runs=$(count_active)"
  echo "setsid=$(command -v setsid >/dev/null && echo yes || echo no)"
  echo "timeout=$(command -v timeout >/dev/null && echo yes || echo no)"
  echo "nvidia_smi=$(command -v nvidia-smi >/dev/null && echo yes || echo no)"
  echo "python=$(command -v python3 || command -v python || echo none)"
}

release_locks() {
  local rundir=$1 f
  for f in "$LOCK_DIR"/gpu*; do
    [[ -e $f ]] || continue
    [[ $(cat "$f" 2>/dev/null) == "$rundir" ]] && rm -f "$f"
  done
  rm -f "$ACTIVE_DIR/$(basename "$rundir")"
}

cmd_start() {
  local rundir=${1:?rundir}
  [[ -f $rundir/job.sh && -f $rundir/run.env ]] || die "缺少 $rundir/job.sh 或 run.env"
  # shellcheck disable=SC1091
  source "$rundir/run.env"
  [[ -f $rundir/STATUS ]] && die "$rundir 已经启动过（STATUS=$(cat "$rundir/STATUS")）" 3

  local disk; disk=$(free_disk_gb)
  (( disk >= MIN_FREE_DISK_GB )) || die "磁盘剩余 ${disk}GB < ${MIN_FREE_DISK_GB}GB" 4
  local act; act=$(count_active)
  (( act < MAX_CONCURRENT_RUNS )) || die "已有 $act 个活跃 run，达到上限 MAX_CONCURRENT_RUNS=$MAX_CONCURRENT_RUNS" 5

  echo "starting:$(date +%s)" > "$rundir/PID"
  local acquired=() g
  if [[ -n ${GPUS:-} && $GPUS != none ]]; then
    IFS=',' read -ra gl <<< "$GPUS"
    for g in "${gl[@]}"; do
      lock_owner "$g" >/dev/null   # 清理失效锁
      if ( set -o noclobber; echo "$rundir" > "$LOCK_DIR/gpu$g" ) 2>/dev/null; then
        acquired+=("$g")
      else
        for a in "${acquired[@]}"; do rm -f "$LOCK_DIR/gpu$a"; done
        rm -f "$rundir/PID"
        die "GPU $g 已被 $(basename "$(cat "$LOCK_DIR/gpu$g")") 占用" 6
      fi
    done
  fi
  echo "$rundir" > "$ACTIVE_DIR/$(basename "$rundir")"

  if command -v setsid >/dev/null 2>&1; then
    nohup setsid bash "$HELPER_DIR/remote_exp.sh" run "$rundir" </dev/null >"$rundir/runner.log" 2>&1 &
  else
    nohup bash "$HELPER_DIR/remote_exp.sh" run "$rundir" </dev/null >"$rundir/runner.log" 2>&1 &
  fi
  for _ in $(seq 1 20); do
    [[ $(cat "$rundir/PID" 2>/dev/null) =~ ^[0-9]+$ ]] && { echo "started pid=$(cat "$rundir/PID")"; return 0; }
    sleep 0.5
  done
  echo "started (pid 未及时写入，稍后用 status 检查)"
}

cmd_run() {
  local rundir=${1:?rundir}
  # shellcheck disable=SC1091
  source "$rundir/run.env"
  echo $$ > "$rundir/PID"
  STOPPED=0; TPID=""
  on_term() { STOPPED=1; [[ -n $TPID ]] && { kill -TERM "$TPID" 2>/dev/null; kill -TERM -- "-$TPID" 2>/dev/null; }; }
  trap on_term TERM INT HUP

  {
    echo "host=$(hostname)"; echo "start=$(date -Iseconds)"; echo "gpus=${GPUS:-none}"
  } > "$rundir/runtime.txt"
  if command -v nvidia-smi >/dev/null 2>&1; then
    nvidia-smi > "$rundir/env_gpu.txt" 2>&1
    if [[ -n ${GPUS:-} && $GPUS != none ]]; then
      nvidia-smi --query-gpu=name --format=csv,noheader -i "$GPUS" 2>/dev/null | sort -u > "$rundir/gpu_name.txt"
    fi
  fi
  ( eval "${REMOTE_ENV_CMD:-true}" >/dev/null 2>&1; pip freeze 2>/dev/null || python3 -m pip freeze 2>/dev/null ) > "$rundir/env_pip.txt"

  echo running > "$rundir/STATUS"
  timeout --kill-after=60 "${MAX_HOURS:-4}h" bash "$rundir/job.sh" > "$rundir/log.txt" 2>&1 &
  TPID=$!
  local rc=0
  wait "$TPID"; rc=$?
  while kill -0 "$TPID" 2>/dev/null; do wait "$TPID"; rc=$?; done

  echo "end=$(date -Iseconds)" >> "$rundir/runtime.txt"
  echo "exit_code=$rc" >> "$rundir/runtime.txt"
  if (( STOPPED )); then echo stopped > "$rundir/STATUS"
  elif (( rc == 124 || rc == 137 )) && [[ ! -s $rundir/metrics.json ]]; then echo timeout > "$rundir/STATUS"
  elif (( rc != 0 )); then echo "failed:$rc" > "$rundir/STATUS"
  elif [[ ! -s $rundir/metrics.json ]]; then echo "failed:no_metrics" > "$rundir/STATUS"
  else echo done > "$rundir/STATUS"
  fi
  release_locks "$rundir"
}

# runner 意外死亡后，清理它遗留的 timeout/job 进程（只匹配本 run 的 job.sh，不会误伤他人）
kill_orphans() {
  local rundir=$1 p
  for p in $(pgrep -f -- "$rundir/job.sh" 2>/dev/null); do
    [[ -r /proc/$p/cmdline ]] && tr '\0' ' ' < "/proc/$p/cmdline" 2>/dev/null | grep -q "^timeout .*$rundir/job.sh" \
      && kill -TERM "$p" 2>/dev/null
  done
}

cmd_status() {
  local rundir=${1:?rundir} s
  [[ -d $rundir ]] || { echo missing; return 0; }
  s=$(cat "$rundir/STATUS" 2>/dev/null || true)
  if [[ -z $s ]]; then
    if alive "$rundir"; then echo starting; else echo "not_started"; fi
  elif [[ $s == running ]] && ! alive "$rundir"; then
    kill_orphans "$rundir"
    echo crashed > "$rundir/STATUS"; release_locks "$rundir"; echo crashed
  else
    echo "$s"
  fi
}

cmd_stop() {
  local rundir=${1:?rundir} pid
  alive "$rundir" || { echo "not running ($(cmd_status "$rundir"))"; return 0; }
  pid=$(cat "$rundir/PID")
  [[ $pid =~ ^[0-9]+$ ]] || die "run 尚在启动中，请稍后再试"
  kill -TERM "$pid"
  for _ in $(seq 1 30); do alive "$rundir" || break; sleep 1; done
  if alive "$rundir"; then
    pkill -KILL -s "$pid" 2>/dev/null || kill -KILL "$pid"
    echo stopped > "$rundir/STATUS"; release_locks "$rundir"
  fi
  echo "stopped"
}

cmd_tail() { tail -n "${2:-50}" "${1:?rundir}/log.txt" 2>/dev/null || echo "(无日志)"; }

cmd_active() {
  local f rd
  for f in "$ACTIVE_DIR"/*; do
    [[ -e $f ]] || continue
    rd=$(cat "$f")
    if alive "$rd"; then echo "$(basename "$rd")"; else rm -f "$f"; fi
  done
}

sub=${1:-}; shift || true
case $sub in
  gpus) cmd_gpus ;;
  preflight) cmd_preflight ;;
  start) cmd_start "$@" ;;
  run) cmd_run "$@" ;;
  status) cmd_status "$@" ;;
  stop) cmd_stop "$@" ;;
  tail) cmd_tail "$@" ;;
  active) cmd_active ;;
  *) die "unknown subcommand: $sub" ;;
esac
