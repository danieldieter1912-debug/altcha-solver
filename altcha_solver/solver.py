"""
altcha_solver/solver.py
Hybrid Solver — Go wenn verfügbar, Python als Fallback.
Die öffentliche API ist identisch egal welches Backend läuft.
"""
from typing import Optional

from .py_backend import AltchaChallenge, AltchaSolution, solve_py, verify
from .go_backend  import solve_go, is_available as go_available, binary_path

try:
    import requests as _requests
    _REQUESTS = True
except ImportError:
    _REQUESTS = False


# ── Backend Info ──────────────────────────────────────────────────────────────

def get_backend() -> str:
    """
    Gibt den aktiven Backend-Namen zurück.

    Returns:
        "go"     – Go-Binary gefunden und aktiv
        "python" – Pure-Python Fallback
    """
    return "go" if go_available() else "python"


def backend_info() -> dict:
    """Detaillierte Info über aktives Backend."""
    return {
        "backend":     get_backend(),
        "go_available":go_available(),
        "go_binary":   binary_path(),
    }


# ── Öffentliche API ───────────────────────────────────────────────────────────

def solve(
    challenge: "AltchaChallenge | dict",
    workers:   int = 0,
    force_python: bool = False,
) -> Optional[AltchaSolution]:
    """
    Löst eine ALTCHA Challenge.

    Nutzt automatisch das schnellste verfügbare Backend:
    • Go-Binary (wenn installiert):  ~1-3ms mit mehreren Cores
    • Pure Python (Fallback):        ~30-50ms

    Args:
        challenge:    AltchaChallenge Objekt oder dict
        workers:      Go-Worker-Anzahl (0 = auto, nur für Go-Backend)
        force_python: True = immer Python nutzen (für Tests)

    Returns:
        AltchaSolution oder None wenn keine Lösung gefunden

    Beispiel:
        >>> from altcha_solver import solve
        >>> sol = solve({"algorithm": "SHA-256", "challenge": "...", ...})
        >>> sol.to_base64()
        'eyJhbGdvcml0aG0i...'
    """
    if isinstance(challenge, dict):
        challenge = AltchaChallenge.from_dict(challenge)

    # Go-Backend versuchen
    if go_available() and not force_python:
        sol = solve_go(challenge, workers=workers)
        if sol is not None:
            return sol
        # Go fehlgeschlagen → Python-Fallback

    # Python-Fallback
    return solve_py(challenge)


def solve_dict(challenge_dict: dict, **kwargs) -> Optional[str]:
    """
    Convenience: dict → base64-Solution string.

    Args:
        challenge_dict: dict mit algorithm, challenge, salt, signature, maxnumber

    Returns:
        base64-String oder None

    Beispiel:
        >>> b64 = solve_dict(requests.get(url).json())
        >>> requests.post(submit_url, json={"altchaSolution": b64})
    """
    sol = solve(challenge_dict, **kwargs)
    return sol.to_base64() if sol else None


def fetch_and_solve(
    challenge_url: str,
    headers:  Optional[dict] = None,
    cookies:  Optional[dict] = None,
    proxies:  Optional[dict] = None,
    timeout:  int  = 15,
    workers:  int  = 0,
    session=None,
) -> Optional[AltchaSolution]:
    """
    Holt Challenge per GET und löst sie direkt.

    Args:
        challenge_url: URL des Challenge-Endpoints
        headers:       Zusätzliche HTTP-Header
        cookies:       Cookies für die Anfrage
        proxies:       Proxy-Dict
        timeout:       Timeout in Sekunden
        workers:       Go-Worker-Anzahl (0 = auto)
        session:       requests.Session (optional, für Cookie-Persistenz)

    Returns:
        AltchaSolution oder None

    Raises:
        ImportError: wenn requests nicht installiert ist

    Beispiel:
        >>> from altcha_solver import fetch_and_solve
        >>> sol = fetch_and_solve(
        ...     "https://www.edeka.de/api/altcha/challenge/",
        ...     headers={"x-altcha-spam-filter": "1"},
        ...     cookies={"EDEKA_PRIVACY": "..."},
        ... )
        >>> print(sol.to_base64())
    """
    if not _REQUESTS:
        raise ImportError("pip install requests")

    import requests

    s = session or requests.Session()
    r = s.get(
        challenge_url,
        headers = headers,
        cookies = cookies,
        proxies = proxies,
        timeout = timeout,
    )
    r.raise_for_status()

    ch = AltchaChallenge.from_dict(r.json())
    return solve(ch, workers=workers)


# Re-exports für bequemen Import
__all__ = [
    "solve",
    "solve_dict",
    "fetch_and_solve",
    "get_backend",
    "backend_info",
    "AltchaChallenge",
    "AltchaSolution",
    "verify",
]
