#!/bin/sh
set -eu
# 仅从已有 Go 镜像建立本项目标准库缓存；不下载包，不挂载宿主目录。
docker image inspect golang:1.25-alpine >/dev/null
docker build --network=none --pull=false -t algo-lab-judge:1.25 - <<'DOCKERFILE'
FROM golang:1.25-alpine
ENV GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0
RUN mkdir -p /opt/go-cache && printf '%s\n' 'package main' 'import ("fmt";"sort";"strings";"strconv";"math";"unicode";"unicode/utf8";"container/heap";"encoding/json";"os";"runtime";"net";"time")' 'var _=sort.Ints;var _=strings.Contains;var _=strconv.Itoa;var _=math.Abs;var _=unicode.IsLetter;var _=utf8.RuneCountInString;var _ heap.Interface;var _=json.Marshal;var _=os.Stderr;var _=runtime.Caller;var _=net.DialTimeout;var _=time.Second' 'func main(){fmt.Println("algo-lab compiler cache")}' > /tmp/warm.go && GOCACHE=/opt/go-cache go build -o /tmp/warm /tmp/warm.go && rm /tmp/warm /tmp/warm.go && chmod -R a+rX /opt/go-cache
DOCKERFILE
