import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from buktidulu import LocalEvalLayer, verify_claim
from buktidulu.cli import run_eval
from buktidulu.core import normalize_number

ROOT = Path(__file__).resolve().parents[1]


class TestNumbers(unittest.TestCase):
    def test_indonesian_thousands(self):
        self.assertEqual(normalize_number("5.000"), 5000)

    def test_decimal_comma(self):
        self.assertEqual(normalize_number("1,75"), 1.75)

    def test_mixed_format(self):
        self.assertEqual(normalize_number("1.000,50"), 1000.50)


class TestVerify(unittest.TestCase):
    def test_supported(self):
        v = verify_claim("Juara satu menerima hadiah $250.",
                         ["Juara satu menerima hadiah $250. Juara dua $150."])
        self.assertEqual(v.verdict, "supported")
        self.assertEqual(v.uncited_numbers, [])

    def test_pool_vs_winner_trap(self):
        v = verify_claim("Juara satu menerima hadiah $5.000.",
                         ["Pool hadiah total adalah $5.000. Juara satu menerima hadiah $250."])
        self.assertNotEqual(v.verdict, "supported")

    def test_contradicted(self):
        v = verify_claim("Bounty kritis dibayar $10.000.",
                         ["Bounty kritis dibayar $3.000."])
        self.assertEqual(v.verdict, "contradicted")

    def test_empty_sources_abstain(self):
        v = verify_claim("Juara satu menerima $1.000.", [])
        self.assertEqual(v.verdict, "insufficient")

    def test_no_evidence_abstain(self):
        v = verify_claim("Reward bounty kritis adalah $25.000.",
                         ["Program menerima laporan lewat email resmi."])
        self.assertEqual(v.verdict, "insufficient")

    def test_non_numeric_supported(self):
        v = verify_claim("Final diadakan secara live sekitar Februari.",
                         ["Final diadakan secara live sekitar bulan Februari."])
        self.assertEqual(v.verdict, "supported")


class TestGuardAndEval(unittest.TestCase):
    def test_guard_blocks_unsupported(self):
        layer = LocalEvalLayer()
        v = layer.evaluate("Juara satu menerima $5.000.",
                           ["Pool total adalah $5.000. Juara satu menerima $250."])
        self.assertFalse(layer.guard(v)["allowed"])

    def test_guard_allows_supported(self):
        layer = LocalEvalLayer()
        v = layer.evaluate("Juara satu menerima hadiah $250.",
                           ["Juara satu menerima hadiah $250."])
        self.assertTrue(layer.guard(v)["allowed"])

    def test_observe_trace_recorded(self):
        layer = LocalEvalLayer()
        v = layer.evaluate("Juara satu menerima hadiah $250.",
                           ["Juara satu menerima hadiah $250."])
        layer.guard(v)
        self.assertEqual([e["type"] for e in layer.trace], ["evaluate", "guard"])

    def test_eval_dataset_no_guard_leaks(self):
        result = run_eval(str(ROOT / "data" / "eval_cases.jsonl"))
        self.assertEqual(result["cases"], 40)
        self.assertEqual(result["guard_leaks"], 0)


if __name__ == "__main__":
    unittest.main()
