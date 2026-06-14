// altcha CLI — liest JSON Challenge von stdin, gibt base64 Solution aus
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"os"

	"altcha-solver/altcha"
)

func main() {
	workers := flag.Int("workers", 0, "Worker-Anzahl (0 = auto)")
	flag.Parse()

	data, err := io.ReadAll(os.Stdin)
	if err != nil || len(data) == 0 {
		fmt.Fprintln(os.Stderr, "❌ Keine Challenge auf stdin")
		os.Exit(1)
	}

	var ch altcha.Challenge
	if err := json.Unmarshal(data, &ch); err != nil {
		fmt.Fprintf(os.Stderr, "❌ JSON Fehler: %v\n", err)
		os.Exit(1)
	}

	sol, err := altcha.SolveWorkers(ch, *workers)
	if err != nil {
		fmt.Fprintf(os.Stderr, "❌ Solve Fehler: %v\n", err)
		os.Exit(1)
	}

	b64, err := sol.ToBase64()
	if err != nil {
		fmt.Fprintf(os.Stderr, "❌ base64 Fehler: %v\n", err)
		os.Exit(1)
	}

	fmt.Println(b64)
}
