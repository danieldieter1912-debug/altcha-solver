"""
altcha-solver — Hybrid ALTCHA Proof-of-Work Solver
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Nutzt Go-Binary wenn verfügbar (20-50× schneller),
fällt automatisch auf Pure-Python zurück.

Usage:
    from altcha_solver import solve, fetch_and_solve

    solution = solve(challenge_dict)
    print(solution.to_base64())
"""

from .solver import solve, fetch_and_solve, AltchaChallenge, AltchaSolution, get_backend, backend_info

__version__ = "1.0.0"
__all__ = ["solve", "fetch_and_solve", "AltchaChallenge", "AltchaSolution", "get_backend", "backend_info"]
