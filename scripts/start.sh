#!/bin/sh
set -eu
. "$(dirname -- "$0")/service-common.sh"
require curl
require lsof
lock_control
if owns_process; then
 if owns_port; then
  echo "算法有迹已在运行：$ALGO_URL"
  if [ "${1:-}" = "--open" ]; then open "$ALGO_URL"; fi
  exit 0
 fi
 fail "登记的服务仍在运行但没有监听目标端口，请检查 data/server.log。"
fi
if registered_process; then fail "本工程已经在其他端口运行（${ALGO_COMMAND}）。请使用对应 ALGO_PORT 停止后再启动；现有 PID 登记保持不变。"; fi
if [ -n "$(port_pids)" ]; then fail "端口 $ALGO_PORT 已被其他服务占用。没有停止任何进程；请先确认该服务，或设置 ALGO_PORT 使用其他本机端口。"; fi
require docker
docker info >/dev/null 2>&1 || fail "Docker 未运行或不可访问，请先打开 OrbStack / Docker Desktop。"
if [ -n "$(docker ps -q --filter label=com.docker.compose.project=algo-lab --filter label=com.docker.compose.service=app)" ]; then
 fail "Docker版服务仍在运行；请先执行 scripts/docker.sh stop，避免同库双写。"
fi
ALGO_IMAGE=${ALGO_JUDGE_IMAGE:-algo-lab-judge:1.25}
if ! docker image inspect "$ALGO_IMAGE" >/dev/null 2>&1; then
 if [ "$ALGO_IMAGE" != "algo-lab-judge:1.25" ]; then fail "找不到指定镜像 ${ALGO_IMAGE}。"; fi
 docker image inspect golang:1.25-alpine >/dev/null 2>&1 || fail "缺少 golang:1.25-alpine 镜像；首次准备需要联网下载，详见 README。"
 "$ALGO_ROOT/scripts/prepare-judge.sh"
fi
if [ ! -f "$ALGO_ROOT/web/dist/index.html" ]; then
 require npm
 [ -d "$ALGO_ROOT/web/node_modules" ] || fail "网页依赖未安装，请先在 web 目录执行 npm ci（首次需联网）。"
 echo "首次构建本地网页…"
 (cd "$ALGO_ROOT/web" && npm run build)
fi
ALGO_REBUILD=0
if [ ! -x "$ALGO_BIN" ]; then ALGO_REBUILD=1
elif [ -n "$(find "$ALGO_ROOT/cmd" "$ALGO_ROOT/internal" "$ALGO_ROOT/go.mod" "$ALGO_ROOT/go.sum" -type f -newer "$ALGO_BIN" -print -quit)" ]; then ALGO_REBUILD=1
fi
if [ "$ALGO_REBUILD" = 1 ]; then
 require go
 mkdir -p "$ALGO_ROOT/bin" "$ALGO_ROOT/.cache/go-build"
 echo "构建本地服务（禁止网络下载）…"
 (cd "$ALGO_ROOT" && GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOCACHE="$ALGO_ROOT/.cache/go-build" go build -o "$ALGO_BIN.new.$$" ./cmd/server) || fail "离线编译失败；首次请执行 go mod download 准备依赖。"
 mv "$ALGO_BIN.new.$$" "$ALGO_BIN"
fi
nohup "$ALGO_BIN" -root "$ALGO_ROOT" -addr "$ALGO_ADDR" >> "$ALGO_LOG" 2>&1 < /dev/null &
ALGO_LAUNCH_PID=$!
ALGO_PID=$ALGO_LAUNCH_PID
echo "$ALGO_PID" > "$ALGO_PID_FILE"
ps -p "$ALGO_PID" -o lstart= > "$ALGO_STARTED_FILE"
ALGO_ATTEMPT=0
while [ "$ALGO_ATTEMPT" -lt 40 ]; do
 if ! kill -0 "$ALGO_PID" 2>/dev/null; then fail "服务启动失败，请查看 ${ALGO_LOG}。"; fi
 if owns_port && curl --noproxy '*' --fail --silent --max-time 2 "$ALGO_URL/api/health" >/dev/null; then
  ALGO_LAUNCH_PID=
  echo "算法有迹已启动：$ALGO_URL"
  echo "日志：$ALGO_LOG"
  if [ "${1:-}" = "--open" ]; then open "$ALGO_URL"; fi
  exit 0
 fi
 ALGO_ATTEMPT=$((ALGO_ATTEMPT+1))
 sleep 0.25
done
fail "服务未在预期时间内就绪，请查看 ${ALGO_LOG}。"
