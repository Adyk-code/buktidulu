"""Abstract evaluate / guard / observe layer.

LocalEvalLayer is the offline implementation. To integrate Future AGI
later, implement the same three methods with the platform SDK and swap
the instance in cli.py / app code -- the core verifier does not change.
No Future AGI account or API key is used in this prototype.
"""
from __future__ import annotations

import time
from abc import ABC, abstractmethod

from .core import Verdict, verify_claim


class EvalLayer(ABC):
    @abstractmethod
    def evaluate(self, claim: str, sources: list[str]) -> Verdict: ...

    @abstractmethod
    def guard(self, verdict: Verdict) -> dict: ...

    @abstractmethod
    def observe(self, event: dict) -> None: ...


class LocalEvalLayer(EvalLayer):
    """Deterministic local rules. Guard blocks anything not supported."""

    def __init__(self) -> None:
        self.trace: list[dict] = []

    def evaluate(self, claim: str, sources: list[str]) -> Verdict:
        verdict = verify_claim(claim, sources)
        self.observe({"type": "evaluate", "ts": time.time(),
                      "verdict": verdict.verdict,
                      "groundedness": verdict.groundedness,
                      "citations": len(verdict.citations)})
        return verdict

    def guard(self, verdict: Verdict) -> dict:
        allowed = verdict.verdict == "supported" and not verdict.uncited_numbers
        decision = {
            "allowed": allowed,
            "action": "publish" if allowed else "block",
            "reason": ("Klaim didukung sitasi." if allowed else
                       f"Diblokir: verdict={verdict.verdict}, "
                       f"angka tanpa sitasi={verdict.uncited_numbers}"),
        }
        self.observe({"type": "guard", "ts": time.time(), **decision})
        return decision

    def observe(self, event: dict) -> None:
        self.trace.append(event)


class FutureAGIEvalLayer(EvalLayer):
    """Placeholder adapter -- intentionally not implemented.

    Requires a Future AGI account/API key and Ady's explicit approval
    before any network call. Raises instead of silently pretending.
    """

    def evaluate(self, claim: str, sources: list[str]) -> Verdict:
        raise NotImplementedError(
            "Future AGI belum terhubung: butuh akun + persetujuan Ady.")

    def guard(self, verdict: Verdict) -> dict:
        raise NotImplementedError("Future AGI belum terhubung.")

    def observe(self, event: dict) -> None:
        raise NotImplementedError("Future AGI belum terhubung.")
