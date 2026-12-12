#!/bin/sh
set -eu
ALGO_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
cd "$ALGO_ROOT"
PATH="/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
export PATH
umask 077
ALGO_UID=${ALGO_UID:-$(id -u)}
ALGO_GID=${ALGO_GID:-$(id -g)}
export ALGO_UID ALGO_GID
ALGO_PORT=${ALGO_PORT:-4317}
case "$ALGO_PORT" in ''|*[!0-9]*) echo "端口必须为数字" >&2; exit 1;; esac
[ "$ALGO_PORT" -ge 1 ] && [ "$ALGO_PORT" -le 65535 ] || { echo "端口超出范围" >&2; exit 1; }
export ALGO_PORT
command -v docker >/dev/null || { echo "请先启动 OrbStack / Docker Desktop。" >&2; exit 1; }
case "${DOCKER_HOST:-}" in
  ''|unix://*) ;;
  *) echo "拒绝非本机 DOCKER_HOST；请使用本机 Docker context 后重试。" >&2; exit 1;;
esac
case "$(docker context inspect --format '{{.Endpoints.docker.Host}}')" in
  unix://*) ;;
  *) echo "此配置只用于本机 Unix socket Docker context。" >&2; exit 1;;
esac
case "${1:-start}" in
  build)
    docker info >/dev/null
    (cd web && npm run build)
    mkdir -p bin/linux .cache/go-build
    ALGO_ARCH=$(docker version --format '{{.Server.Arch}}')
    GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOCACHE="$ALGO_ROOT/.cache/go-build" \
      CGO_ENABLED=0 GOOS=linux GOARCH="$ALGO_ARCH" go build -trimpath -o bin/linux/algo-lab ./cmd/server
    docker build --network=none --pull=false -t algo-lab-app:local .
    ;;
  start)
    . "$ALGO_ROOT/scripts/service-common.sh"
    lock_control
    if registered_process; then
      fail "宿主版服务仍在运行，请先通过对应端口的 scripts/stop.sh 正常停止，避免同库双写。"
    fi
    docker info >/dev/null
    docker image inspect algo-lab-judge:1.25 >/dev/null 2>&1 || ./scripts/prepare-judge.sh
    docker image inspect algo-lab-app:local >/dev/null 2>&1 || "$0" build
    mkdir -p "${ALGO_DATA_DIR:-data}"
    docker compose up -d --no-build --pull never --wait --wait-timeout 60
    echo "算法有迹 Docker 版：http://127.0.0.1:$ALGO_PORT"
    if [ "${2:-}" = "--open" ]; then open "http://127.0.0.1:$ALGO_PORT"; fi
    ;;
  stop)
    . "$ALGO_ROOT/scripts/service-common.sh"
    lock_control
    docker compose down
    ;;
  status) docker compose ps ;;
  logs) docker compose logs --tail=100 app ;;
  *) echo "用法：$0 {build|start [--open]|stop|status|logs}" >&2; exit 1;;
esac
