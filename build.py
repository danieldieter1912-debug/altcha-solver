#!/usr/bin/env python3
"""
build.py — Kompiliert das Go-Binary für alle Plattformen.

Usage:
    python build.py              # aktuelle Plattform
    python build.py --all        # Windows + Linux + macOS
    python build.py --windows    # nur Windows
    python build.py --linux      # nur Linux
"""
import argparse
import os
import platform
import subprocess
import sys
from pathlib import Path

GO_SRC  = Path(__file__).parent / "go"
BIN_DIR = Path(__file__).parent / "altcha_solver" / "bin"


def build(goos: str, goarch: str, output: str):
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    out_path = BIN_DIR / output
    env = {**os.environ, "GOOS": goos, "GOARCH": goarch}

    print(f"  Building {goos}/{goarch} → {output} …")
    result = subprocess.run(
        ["go", "build", "-ldflags=-s -w", "-o", str(out_path), "./cmd/altcha"],
        cwd=str(GO_SRC),
        env=env,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        size = out_path.stat().st_size / 1024
        print(f"  ✅ {output} ({size:.0f}KB)")
    else:
        print(f"  ❌ {result.stderr.strip()}")
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--all",     action="store_true")
    parser.add_argument("--windows", action="store_true")
    parser.add_argument("--linux",   action="store_true")
    parser.add_argument("--macos",   action="store_true")
    args = parser.parse_args()

    print("🔨 ALTCHA Solver — Go Binary Build\n")

    targets = []

    if args.all or args.windows:
        targets += [
            ("windows", "amd64", "altcha.exe"),
            ("windows", "386",   "altcha_x86.exe"),
        ]
    if args.all or args.linux:
        targets += [
            ("linux",   "amd64", "altcha_linux"),
            ("linux",   "arm64", "altcha_linux_arm64"),
        ]
    if args.all or args.macos:
        targets += [
            ("darwin",  "amd64", "altcha_macos"),
            ("darwin",  "arm64", "altcha_macos_arm64"),
        ]

    if not targets:
        # Aktuelle Plattform
        sys_map = {"Windows": ("windows", "altcha.exe"),
                   "Linux":   ("linux",   "altcha"),
                   "Darwin":  ("darwin",  "altcha")}
        sys_name = platform.system()
        goos, out = sys_map.get(sys_name, ("linux", "altcha"))
        goarch = "amd64" if platform.machine() in ("x86_64", "AMD64") else "arm64"
        targets = [(goos, goarch, out)]

    ok = all(build(goos, goarch, out) for goos, goarch, out in targets)

    print(f"\n{'✅ Fertig!' if ok else '❌ Fehler'}")
    print(f"Binaries in: {BIN_DIR}")

    if ok:
        print("\nVerwendung:")
        print("  from altcha_solver import solve, get_backend")
        print("  print(get_backend())  # → 'go'")


if __name__ == "__main__":
    main()
