"""BuktiDulu: penjaga klaim riset berbahasa Indonesia (prototipe lokal)."""
from .core import Verdict, verify_claim
from .eval_layer import EvalLayer, FutureAGIEvalLayer, LocalEvalLayer

__all__ = ["Verdict", "verify_claim", "EvalLayer",
           "LocalEvalLayer", "FutureAGIEvalLayer"]
