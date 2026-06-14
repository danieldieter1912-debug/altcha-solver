"""
altcha_solver/go_backend.py
Go-Binary Interface — ruft das kompilierte altcha-Binary auf.
Viel schneller als Python (20-50×) durch Go's Performance + Goroutinen.
"""
import base64
import json
import os
import platform
import shutil
import subprocess
from pathlib import Path
from typing import Optional

from .py_backend import AltchaChallenge, AltchaSolution


def _find_binary() -> Optional[str]:
    """
    Sucht das Go-Binary in verschiedenen Locations.
    Reihenfolge:
      1. ALTCHA_GO_BINARY Umgebungsvariable
      2. altcha / altcha.exe im PATH
      3. ./bin/altcha(.exe) relativ zum Package
      4. ./altcha(.exe) im aktuellen Verzeichnis
    """
    # Umgebungsvariable
    env_path = os.environ.get("ALTCHA_GO_BINARY")
    if env_path and os.path.isfile(env_path):
        return env_path

    # Binary-Name je nach OS
    bin_name = "altcha.exe" if platform.system() == "Windows" else "altcha"

    # PATH
    found = shutil.which(bin_name)
    if found:
        return found

    # Relativ zum Package
    pkg_dir = Path(__file__).parent
    for candidate in [
        pkg_dir / "bin" / bin_name,
        pkg_dir.parent / "bin" / bin_name,
        pkg_dir.parent / bin_name,
        Path.cwd() / "bin" / bin_name,
        Path.cwd() / bin_name,
    ]:
        if candidate.is_file():
            return str(candidate)

    return None


# Binary beim Import suchen
_GO_BINARY = _find_binary()


def is_available() -> bool:
    """Gibt True zurück wenn das Go-Binary gefunden wurde."""
    return _GO_BINARY is not None


def binary_path() -> Optional[str]:
    """Gibt den Pfad zum Go-Binary zurück oder None."""
    return _GO_BINARY


def solve_go(ch: AltchaChallenge, workers: int = 0) -> Optional[AltchaSolution]:
    """
    Löst eine ALTCHA Challenge via Go-Binary.

    Args:
        ch:      AltchaChallenge Objekt
        workers: Anzahl paralleler Worker (0 = auto = NumCPU)

    Returns:
        AltchaSolution oder None bei Fehler
    """
    if not _GO_BINARY:
        return None

    challenge_json = json.dumps({
        "algorithm": ch.algorithm,
        "challenge": ch.challenge,
        "salt":      ch.salt,
        "signature": ch.signature,
        "maxnumber": ch.maxnumber,
    })

    cmd = [_GO_BINARY]
    if workers > 0:
        cmd += ["-workers", str(workers)]

    try:
        result = subprocess.run(
            cmd,
            input=challenge_json.encode(),
            capture_output=True,
            timeout=30,
        )
        if result.returncode != 0:
            return None

        b64 = result.stdout.decode().strip()
        if not b64:
            return None

        decoded = json.loads(base64.b64decode(b64))
        return AltchaSolution(
            algorithm = decoded["algorithm"],
            challenge = decoded["challenge"],
            number    = decoded["number"],
            salt      = decoded["salt"],
            signature = decoded["signature"],
            took      = decoded["took"],
        )

    except (subprocess.TimeoutExpired, Exception):
        return None
