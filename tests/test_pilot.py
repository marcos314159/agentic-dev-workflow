import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parents[1] / "pilot"))
import stock
import verify


class StockTests(unittest.TestCase):
    def test_numeric_boundaries(self):
        row = {"item": "A", "stock": 0, "minimum": 10000}
        self.assertEqual(stock.restock([row]), [{"item": "A", "order": 10000}])
        for value in (-1, True, 1.0, 10001, "1"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                stock.restock([dict(row, minimum=value)])
        rows = [dict(row, item=f"I{n}") for n in range(100)]
        self.assertEqual(len(stock.restock(rows)), 100)
        with self.assertRaises(ValueError):
            stock.restock(rows + [dict(row, item="EXTRA")])

    def test_invalid_payloads_leave_only_public_error(self):
        for payload in (b'{"private":"SYNTHETIC"}', b"\xff", b"[" * 1100 + b"]" * 1100,
                        b'[{"item":"A","stock":1,"stock":2,"minimum":3}]',
                        b"[]" + b" " * 16383):
            with self.subTest(length=len(payload)):
                self.assertTrue(verify.matches(verify.invoke(payload), 2, {"error": "invalid_input"}))

    def test_public_contract(self):
        self.assertEqual(verify.check(), {"AC-01": True, "AC-02": True, "AC-03": True})

    def test_verifier_rejects_wrong_quantity_even_on_exit_zero(self):
        wrong = subprocess.CompletedProcess([], 0, json.dumps([{"item": "A7", "order": 4},
                                                                {"item": "Z9", "order": 2}]).encode(), b"")
        with patch.object(verify, "invoke", return_value=wrong):
            self.assertEqual(verify.check(), dict.fromkeys(("AC-01", "AC-02", "AC-03"), False))
        same_last_value = b'[{"item":"A7","order":4,"order":5},{"item":"Z9","order":2}]'
        output = subprocess.CompletedProcess([], 0, same_last_value, b"")
        self.assertFalse(verify.matches(output, 0, verify.EXPECTED))


if __name__ == "__main__":
    unittest.main()
