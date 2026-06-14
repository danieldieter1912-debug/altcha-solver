# altcha-solver

**Hybrid ALTCHA Proof-of-Work Solver** — Go Binary + Python Fallback.

Nutzt automatisch das schnellste verfügbare Backend:
- **Go Binary** (wenn gebaut): ~1-3ms mit allen CPU-Kernen
- **Pure Python** (Fallback): ~30-50ms, keine Dependencies

---

## Performance

| Backend | Zeit | Speedup |
|---|---|---|
| Go (4 Kerne) | ~1ms | 44× |
| Go (1 Kern) | ~3ms | 15× |
| Python | ~44ms | 1× |

---

## Schnellstart

```bash
pip install altcha-solver
```

```python
from altcha_solver import solve, fetch_and_solve, get_backend

print(get_backend())  # "go" oder "python"

# Challenge-Dict lösen
solution = solve({
    "algorithm": "SHA-256",
    "challenge": "a461c166...",
    "salt":      "9f009e11&",
    "signature": "ffc9e0c7...",
    "maxnumber": 100_000,
})
print(solution.to_base64())   # → base64 für den Server
print(solution.number)        # → 86401
print(solution.took)          # → 2 (ms)
```

---

## Go Binary aktivieren (optional, aber empfohlen)

```bash
# Go installieren: https://go.dev/dl/
# Dann:
python build.py              # aktuelle Plattform
python build.py --windows    # Windows .exe
python build.py --all        # alle Plattformen
```

Das Binary wird in `altcha_solver/bin/` gespeichert und automatisch gefunden.

Oder manuell:
```bash
cd go
go build -o ../altcha_solver/bin/altcha.exe ./cmd/altcha   # Windows
go build -o ../altcha_solver/bin/altcha     ./cmd/altcha   # Linux/Mac
```

---

## API

### `solve(challenge, workers=0, force_python=False) → AltchaSolution`
```python
from altcha_solver import solve

sol = solve(challenge_dict)    # auto: Go wenn verfügbar
sol = solve(challenge_dict, workers=4)        # Go mit 4 Kernen
sol = solve(challenge_dict, force_python=True) # immer Python
```

### `solve_dict(challenge_dict) → str`
Convenience: dict → base64-String direkt.
```python
from altcha_solver.solver import solve_dict
b64 = solve_dict(challenge_dict)
```

### `fetch_and_solve(url, headers, cookies, proxies, ...) → AltchaSolution`
Challenge per GET holen und lösen.
```python
from altcha_solver import fetch_and_solve

sol = fetch_and_solve(
    "https://www.edeka.de/api/altcha/challenge/",
    headers={"x-altcha-spam-filter": "1"},
    cookies={"EDEKA_PRIVACY": "..."},
)
```

### `get_backend() → str`
```python
from altcha_solver import get_backend
print(get_backend())  # "go" oder "python"
```

### `AltchaSolution`
```python
sol.number       # int   — gefundene Zahl
sol.took         # int   — Lösezeit in ms
sol.to_base64()  # str   — base64 für Server
sol.to_json()    # str   — JSON-String
sol.to_dict()    # dict
```

---

## In eigenes Projekt einbauen

```python
import requests
from altcha_solver import fetch_and_solve

def submit(email: str, proxy: dict = None) -> bool:
    # 1. Challenge lösen (Go wenn verfügbar)
    sol = fetch_and_solve(
        "https://example.com/api/altcha/challenge/",
        proxies=proxy,
    )
    if not sol:
        return False

    # 2. Submit mit Solution
    r = requests.post(
        "https://example.com/api/submit",
        json={
            "email":          email,
            "altchaSolution": sol.to_base64(),
        },
        proxies=proxy,
    )
    return r.status_code == 200
```

---

## EDEKA Beispiel

```python
from altcha_solver import fetch_and_solve

EDEKA_COOKIES = {
    "EDEKA_PRIVACY":        "0%40087%7C6%7C5030%40...",
    "EDEKA_PRIVACY_CENTER": "1%2C3%2C4%2C5%2C6%2C7...",
}

sol = fetch_and_solve(
    "https://www.edeka.de/api/altcha/challenge/",
    headers={"x-altcha-spam-filter": "1"},
    cookies=EDEKA_COOKIES,
)
print(f"Gelöst in {sol.took}ms: {sol.to_base64()[:40]}…")
```

---

## Struktur

```
altcha-solver/
├── altcha_solver/          ← Python Package
│   ├── __init__.py
│   ├── solver.py           ← Hybrid-Router (Go → Python)
│   ├── py_backend.py       ← Pure-Python Solver
│   ├── go_backend.py       ← Go-Binary Interface
│   └── bin/                ← Go Binaries (nach build.py)
│       ├── altcha.exe      ← Windows
│       ├── altcha_linux    ← Linux
│       └── altcha_macos    ← macOS
├── go/                     ← Go Source
│   ├── go.mod
│   ├── altcha/
│   │   └── solver.go       ← Paralleler SHA-256 Solver
│   └── cmd/altcha/
│       └── main.go         ← CLI Binary
├── tests/
│   └── test_solver.py
├── build.py                ← Go Binary kompilieren
├── pyproject.toml
└── README.md
```

---

## Tests

```bash
python tests/test_solver.py

# Mit pytest
pip install pytest
pytest tests/ -v
```

---

## Lizenz

MIT
