// Host bridge. Only historical PDP-11 executables run inside the simulated Unix.
package main

import (
	"encoding/base64"
	"fmt"

	"io"
	"os"
	"rsc.io/unix/v6unix"
	"strconv"
	"time"
)

func check(e error) {
	if e != nil {
		panic(e)
	}
}
func main() {
	year, e := strconv.Atoi(os.Args[1])
	check(e)
	v6unix.Epoch = time.Date(year, 12, 30, 12, 0, 0, 0, time.UTC).Unix()
	data, e := io.ReadAll(os.Stdin)
	check(e)
	var image []byte
	if os.Args[2] == "compile" {
		image = v6unix.FS
	}
	add := func(name string, mode string, b []byte) {
		image = append(image, []byte("\n-- /"+name+" mode="+mode+" base64=1 --\n"+base64.StdEncoding.EncodeToString(b)+"\n")...)
	}
	cmd := "cc main.c > diag"
	exe := "/bin/sh"
	argv := []string{"sh", "-c", cmd}
	output := "/a.out"
	if os.Args[2] == "compile" {
		add("main.c", "0100644", data)
	} else {
		n, e := strconv.Atoi(os.Args[2])
		check(e)
		add("a.out", "0100755", data[:n])
		add("input", "0100444", data[n:])
		add("output", "0100666", nil)
		add("error", "0100666", nil)
		exe = "/a.out"
		argv = []string{"a.out"}
		output = "/output"
	}
	sys, e := v6unix.NewSystem(image)
	check(e)
	sh, e := sys.ReadFile(exe)
	check(e)
	proc, e := sys.Start(sh, argv, io.Discard)
	check(e)
	if exe == "/a.out" {
		proc.Connect()
	}
	sys.Wait()
	// The low byte is the terminating signal in Sixth Edition wait status.
	if exe == "/a.out" && proc.Args[0]&255 != 0 {
		os.Exit(91)
	}
	b, e := sys.ReadFile(output)
	if e != nil {
		d, _ := sys.ReadFile("/diag")
		fmt.Fprintf(os.Stderr, "%s", d)
		check(e)
	}
	fmt.Fprintf(os.Stderr, "STEPS %d\n", v6unix.Steps)
	os.Stdout.Write(b)
}
