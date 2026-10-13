// TodoApp Go Launcher - entry point for the application
// Replaces launcher.py and launch_todo.pyw
package main

import (
	"fmt"
	"net"
	"os"
	"os/exec"
	"path/filepath"
	"time"
)

func executableDir() string {
	path, err := os.Executable()
	if err == nil {
		return filepath.Dir(path)
	}
	return "."
}

func isServerUp() bool {
	conn, err := net.DialTimeout("tcp", "127.0.0.1:5000", 200*time.Millisecond)
	if err != nil {
		return false
	}
	conn.Close()
	return true
}

func startBackend() error {
	dir := executableDir()
	pythonExe := filepath.Join(dir, "python.exe")
	appPy := filepath.Join(dir, "app.py")

	// Check if Python and app.py exist
	if _, err := os.Stat(pythonExe); err != nil {
		// Fall back to system Python
		pythonExe = "python.exe"
	}
	if _, err := os.Stat(appPy); err != nil {
		return fmt.Errorf("app.py not found at %s", appPy)
	}

	cmd := exec.Command(pythonExe, appPy)
	cmd.Dir = dir
	// Suppress console window on Windows
	return cmd.Start()
}

func openBrowser(url string) error {
	cmd := exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url)
	return cmd.Start()
}

func main() {
	const (
		url           = "http://localhost:5000"
		waitTimeout   = 60 * time.Second
		checkInterval = 300 * time.Millisecond
	)

	// Check if server is already running
	if !isServerUp() {
		fmt.Println("Starting backend server...")
		if err := startBackend(); err != nil {
			fmt.Printf("Error starting backend: %v\n", err)
			return
		}

		// Wait for server to come up
		deadline := time.Now().Add(waitTimeout)
		for time.Now().Before(deadline) && !isServerUp() {
			time.Sleep(checkInterval)
		}

		if !isServerUp() {
			fmt.Println("Server failed to start within timeout")
			return
		}
	}

	fmt.Printf("Opening %s\n", url)
	if err := openBrowser(url); err != nil {
		fmt.Printf("Error opening browser: %v\n", err)
	}
}
