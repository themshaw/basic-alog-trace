#!/bin/sh
set -eu
. "$(dirname -- "$0")/service-common.sh"
lock_control
if ! owns_process; then
 echo "没有找到本脚本启动且身份匹配的服务；未停止任何其他进程。"
 exit 0
fi
echo "正在停止算法有迹，并等待判题容器清理…"
kill -TERM "$ALGO_PID"
ALGO_ATTEMPT=0
while [ "$ALGO_ATTEMPT" -lt 100 ]; do
 if ! kill -0 "$ALGO_PID" 2>/dev/null || [ "$(ps -p "$ALGO_PID" -o stat= 2>/dev/null | tr -d ' ')" = Z ]; then
  rm -f "$ALGO_PID_FILE" "$ALGO_STARTED_FILE"
  echo "算法有迹已停止。学习数据保留在 data/。"
  exit 0
 fi
 ALGO_ATTEMPT=$((ALGO_ATTEMPT+1))
 sleep 0.25
done
fail "服务尚未正常退出，未强制杀死。请检查 data/server.log 与 Docker 状态。"
