package app

import (
	"context"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"time"
)

func TestCancelDuringContainerCreate(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("fake Docker CLI uses /bin/sh")
	}
	dir := t.TempDir()
	// Use only shell builtins. The create process owns the entire handshake,
	// so terminating it cannot leave an orphan helper or inherited pipe.
	const cli = `#!/bin/sh
set -eu
cd "$FAKE_DOCKER_DIR"
case "$1" in
create)
  shift
  while [ "$1" != --name ]; do shift; done
  echo "$2" > entered
  while [ ! -f release ]; do :; done
  echo "created $2" >> events
  ;;
start) echo started >> events ;;
rm) echo "removed $3" >> events ;;
*) exit 2 ;;
esac
`
	if err := os.WriteFile(filepath.Join(dir, "docker"), []byte(cli), 0700); err != nil {
		t.Fatal(err)
	}
	t.Setenv("FAKE_DOCKER_DIR", dir)
	t.Setenv("PATH", dir)
	ctx, cancel := context.WithCancel(context.Background())
	defer cancel()
	done := make(chan execution, 1)
	go func() { done <- NewRunner().execute(ctx, "package main") }()
	deadline := time.Now().Add(3 * time.Second)
	var name string
	for time.Now().Before(deadline) {
		data, _ := os.ReadFile(filepath.Join(dir, "entered"))
		if strings.HasSuffix(string(data), "\n") {
			name = strings.TrimSpace(string(data))
			break
		}
		time.Sleep(time.Millisecond)
	}
	cancel()
	if err := os.WriteFile(filepath.Join(dir, "release"), nil, 0600); err != nil {
		t.Fatal(err)
	}
	result := <-done
	if name == "" {
		t.Fatalf("create did not start: %+v", result)
	}
	if result.Status != "system_error" || result.Output != "任务已取消" {
		t.Errorf("unexpected cancellation: %+v", result)
	}
	data, err := os.ReadFile(filepath.Join(dir, "events"))
	if err != nil || string(data) != "created "+name+"\nremoved "+name+"\n" {
		t.Fatalf("expected creation then cleanup without starting, got %q (%v)", data, err)
	}
}
