package main

import (
	"context"
	"net"
	"net/http"
	"testing"
	"time"
)

func TestListenAddressRequiresExplicitContainerMode(t *testing.T) {
	for _, tt := range []struct {
		addr               string
		container, allowed bool
	}{
		{"127.0.0.1:4317", false, true},
		{"[::1]:4317", false, true},
		{"0.0.0.0:4317", false, false},
		{"[::]:4317", false, false},
		{"0.0.0.0:4317", true, true},
		{"[::]:4317", true, true},
		{"192.168.1.2:4317", true, false},
		{"localhost:4317", true, false},
		{":4317", true, false},
		{"invalid", true, false},
	} {
		if got := validateListenAddress(tt.addr, tt.container) == nil; got != tt.allowed {
			t.Errorf("%s container=%v: allowed=%v, want %v", tt.addr, tt.container, got, tt.allowed)
		}
	}
}

func TestShutdownWaitsForActiveCleanup(t *testing.T) {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	entered := make(chan struct{})
	cleaned := make(chan struct{})
	server := &http.Server{Handler: http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		close(entered)
		<-r.Context().Done()
		time.Sleep(150 * time.Millisecond)
		close(cleaned)
	})}
	done := make(chan error, 1)
	go func() { done <- serveUntilDone(ctx, server, listener) }()
	go func() {
		response, err := http.Get("http://" + listener.Addr().String())
		if err == nil {
			response.Body.Close()
		}
	}()
	select {
	case <-entered:
	case <-time.After(2 * time.Second):
		t.Fatal("handler not entered")
	}
	cancel()
	select {
	case err := <-done:
		if err != http.ErrServerClosed {
			t.Fatal(err)
		}
		select {
		case <-cleaned:
		default:
			t.Fatal("server returned before container cleanup finished")
		}
	case <-time.After(3 * time.Second):
		t.Fatal("shutdown did not complete")
	}
}
