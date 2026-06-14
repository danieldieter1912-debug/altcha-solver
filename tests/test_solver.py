"""tests/test_solver.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from altcha_solver import solve, get_backend, AltchaChallenge
from altcha_solver.py_backend import verify

CHALLENGE = {
    "algorithm": "SHA-256",
    "challenge": "a461c166da40ae33c3cfaa521fed9ff381128563171f173f520908351d461b67",
    "salt":      "9f009e11b743b4f99f031c78&",
    "signature": "ffc9e0c767c30d614eb7fec0f7c6dd6f747afdc0e3c8b15fc16053d5a2eaaa46",
    "maxnumber": 100_000,
}
EXPECTED_NUMBER = 86401

def test_backend():
    backend = get_backend()
    assert backend in ("go", "python")
    print(f"✅ Backend: {backend}")

def test_solve():
    sol = solve(CHALLENGE)
    assert sol is not None
    assert sol.number == EXPECTED_NUMBER
    assert sol.took >= 1
    print(f"✅ Solved [{get_backend()}]: N={sol.number} in {sol.took}ms")

def test_solve_python_forced():
    sol = solve(CHALLENGE, force_python=True)
    assert sol is not None
    assert sol.number == EXPECTED_NUMBER
    print(f"✅ Python forced: N={sol.number} in {sol.took}ms")

def test_verify():
    sol = solve(CHALLENGE)
    assert verify(sol)
    print("✅ Verify OK")

def test_base64():
    import base64, json
    sol = solve(CHALLENGE)
    b64 = sol.to_base64()
    decoded = json.loads(base64.b64decode(b64))
    assert decoded["number"] == EXPECTED_NUMBER
    print(f"✅ base64: {b64[:35]}…")

if __name__ == "__main__":
    print(f"ALTCHA Hybrid Solver Tests\n{'='*40}")
    test_backend()
    test_solve()
    test_solve_python_forced()
    test_verify()
    test_base64()
    print(f"{'='*40}\n✅ All tests passed!")
