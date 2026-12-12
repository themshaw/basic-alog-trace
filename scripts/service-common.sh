#!/bin/sh
# start/stop 共用；只管理本工程登记且进程身份一致的服务。
ALGO_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
ALGO_PORT=${ALGO_PORT:-4317}
case "$ALGO_PORT" in ''|*[!0-9]*) echo "端口必须为数字" >&2; exit 1;; esac
if [ "$ALGO_PORT" -lt 1 ] || [ "$ALGO_PORT" -gt 65535 ]; then echo "端口超出范围" >&2; exit 1; fi
ALGO_ADDR="127.0.0.1:$ALGO_PORT"
ALGO_URL="http://$ALGO_ADDR"
ALGO_BIN="$ALGO_ROOT/bin/algo-lab"
ALGO_RUN="$ALGO_ROOT/data/run"
ALGO_PID_FILE="$ALGO_RUN/server.pid"
ALGO_STARTED_FILE="$ALGO_RUN/server.started"
ALGO_LOG="$ALGO_ROOT/data/server.log"
PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
export PATH
umask 077
mkdir -p "$ALGO_RUN"

fail() { echo "错误：$*" >&2; exit 1; }
require() { command -v "$1" >/dev/null 2>&1 || fail "找不到 $1，请参考 README 完成本机环境准备。"; }
registered_process() {
 [ -f "$ALGO_PID_FILE" ] && [ -f "$ALGO_STARTED_FILE" ] || return 1
 ALGO_PID=$(cat "$ALGO_PID_FILE")
 case "$ALGO_PID" in ''|*[!0-9]*) return 1;; esac
 kill -0 "$ALGO_PID" 2>/dev/null || return 1
 ALGO_COMMAND=$(ps -p "$ALGO_PID" -o command= 2>/dev/null) || return 1
 case "$ALGO_COMMAND" in "$ALGO_BIN -root $ALGO_ROOT -addr 127.0.0.1:"*) ;; *) return 1;; esac
 ALGO_STARTED=$(ps -p "$ALGO_PID" -o lstart= 2>/dev/null) || return 1
 [ "$ALGO_STARTED" = "$(cat "$ALGO_STARTED_FILE")" ]
}
owns_process() { registered_process && [ "$ALGO_COMMAND" = "$ALGO_BIN -root $ALGO_ROOT -addr $ALGO_ADDR" ]; }
port_pids() { lsof -nP -iTCP:"$ALGO_PORT" -sTCP:LISTEN -t 2>/dev/null || true; }
owns_port() { for ALGO_LISTENER in $(port_pids); do [ "$ALGO_LISTENER" = "$ALGO_PID" ] && return 0; done; return 1; }
cleanup_control() {
 if [ -n "${ALGO_LAUNCH_PID:-}" ]; then kill -TERM "$ALGO_LAUNCH_PID" 2>/dev/null || true; fi
 rm -f "$ALGO_RUN/control.lock/owner"
 rmdir "$ALGO_RUN/control.lock" 2>/dev/null || true
}
lock_control() {
 if ! mkdir "$ALGO_RUN/control.lock" 2>/dev/null; then
  ALGO_LOCK_PID=$(cat "$ALGO_RUN/control.lock/owner" 2>/dev/null || true)
  case "$ALGO_LOCK_PID" in ''|*[!0-9]*) fail "启动/停止锁存在，请稍后重试；若上次被强制终止，删除 data/run/control.lock 后重试。";; esac
  if kill -0 "$ALGO_LOCK_PID" 2>/dev/null; then fail "另一个启动/停止操作正在进行。"; fi
  rm -f "$ALGO_RUN/control.lock/owner"
  rmdir "$ALGO_RUN/control.lock" 2>/dev/null || fail "无法清理过期控制锁。"
  mkdir "$ALGO_RUN/control.lock" || fail "另一个操作刚刚开始，请稍后重试。"
 fi
 echo "$$" > "$ALGO_RUN/control.lock/owner"
 trap cleanup_control EXIT
 trap 'exit 130' INT TERM
}
