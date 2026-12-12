package main

import (
	"algo-lab/internal/app"
	"context"
	"flag"
	"fmt"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"syscall"
	"time"
)

func main() {
	addr := flag.String("addr", "127.0.0.1:4317", "本机监听地址")
	root := flag.String("root", ".", "工程目录")
	dbPath := flag.String("db", "", "SQLite 数据库路径（默认 data/algo-lab.db）")
	container := flag.Bool("container", false, "容器模式：允许容器内通配监听，宿主端口须仅映射loopback")
	flag.Parse()
	if err := validateListenAddress(*addr, *container); err != nil {
		log.Fatal(err)
	}
	if *dbPath == "" {
		*dbPath = filepath.Join(*root, "data", "algo-lab.db")
	}
	store, err := app.OpenStore(*dbPath)
	if err != nil {
		log.Fatal(err)
	}
	defer store.Close()
	runner := app.NewRunner()
	api := app.NewServer(filepath.Join(*root, "content", "problems"), filepath.Join(*root, "web", "dist"), store, runner)
	if *container {
		if err := api.LoadBundledCourses(); err != nil {
			log.Fatal(err)
		}
	}
	server := &http.Server{Addr: *addr, Handler: api.Handler(), ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 15 * time.Second, WriteTimeout: 180 * time.Second, IdleTimeout: 60 * time.Second, MaxHeaderBytes: 32 << 10}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	listener, err := net.Listen("tcp", *addr)
	if err != nil {
		log.Fatal(err)
	}
	log.Printf("算法有迹 http://%s · 数据库 %s · 判题镜像 %s", *addr, *dbPath, runner.Image)
	if err = serveUntilDone(ctx, server, listener); err != nil && err != http.ErrServerClosed {
		log.Fatal(err)
	}
}

func validateListenAddress(addr string, container bool) error {
	host, _, err := net.SplitHostPort(addr)
	if err != nil {
		return err
	}
	ip := net.ParseIP(host)
	if ip != nil && (ip.IsLoopback() || (container && ip.IsUnspecified())) {
		return nil
	}
	return fmt.Errorf("仅允许loopback IP；显式容器模式可使用0.0.0.0或::")
}

// Serve 返回只代表 listener 已关闭；仍须等待 handler 完成容器清理。
func serveUntilDone(parent context.Context, server *http.Server, listener net.Listener) error {
	ctx, cancel := context.WithCancel(parent)
	defer cancel()
	server.BaseContext = func(net.Listener) context.Context { return ctx }
	finished := make(chan struct{})
	go func() {
		defer close(finished)
		<-ctx.Done()
		shutdownCtx, stop := context.WithTimeout(context.Background(), 20*time.Second)
		defer stop()
		if err := server.Shutdown(shutdownCtx); err != nil {
			_ = server.Close()
		}
	}()
	err := server.Serve(listener)
	cancel()
	<-finished
	return err
}
