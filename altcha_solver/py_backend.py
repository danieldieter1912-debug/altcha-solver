"""
altcha_solver/py_backend.py
Pure-Python SHA-256 Solver — keine externen Dependencies.
Wird als Fallback genutzt wenn kein Go-Binary verfügbar ist.
"""
import base64
import hashlib
import json
import time
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AltchaChallenge:
    algorithm:  str
    challenge:  str
    salt:       str
    signature:  str
    maxnumber:  int = 100_000

    @classmethod
    def from_dict(cls, d: dict) -> "AltchaChallenge":
        return cls(
            algorithm = d["algorithm"],
            challenge = d["challenge"],
            salt      = d["salt"],
            signature = d["signature"],
            maxnumber = int(d.get("maxnumber", 100_000)),
        )

    @classmethod
    def from_json(cls, s: str) -> "AltchaChallenge":
        return cls.from_dict(json.loads(s))


@dataclass
class AltchaSolution:
    algorithm:  str
    challenge:  str
    number:     int
    salt:       str
    signature:  str
    took:       int   # ms

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    def to_base64(self) -> str:
        return base64.b64encode(self.to_json().encode()).decode()

    def __str__(self) -> str:
        return self.to_base64()


def solve_py(ch: AltchaChallenge) -> Optional[AltchaSolution]:
    """Pure-Python SHA-256 Brute-Force Solver."""
    if ch.algorithm.upper() not in ("SHA-256", "SHA256"):
        raise ValueError(f"Unsupported algorithm: {ch.algorithm}")

    t0     = time.perf_counter()
    prefix = ch.salt.encode()

    for n in range(ch.maxnumber + 1):
        h = hashlib.sha256(prefix + str(n).encode()).hexdigest()
        if h == ch.challenge:
            took = max(1, int((time.perf_counter() - t0) * 1000))
            return AltchaSolution(
                algorithm = ch.algorithm,
                challenge = ch.challenge,
                number    = n,
                salt      = ch.salt,
                signature = ch.signature,
                took      = took,
            )
    return None


def verify(sol: AltchaSolution) -> bool:
    h = hashlib.sha256(f"{sol.salt}{sol.number}".encode()).hexdigest()
    return h == sol.challenge
