import unittest
from src.composer import compose_overall_report


class TestOverallReport(unittest.TestCase):
    def test_valid_overall_template(self):
        rows = [
            ["TỔNG THỂ:", "ignore"],
            ["- NIW:"],
            [],
            ["Vấn đề khác:"],
            ["- bác sĩ gia đình:"],
        ]
        expected = "TỔNG THỂ:\n- NIW:\n\nVấn đề khác:\n- bác sĩ gia đình:"
        self.assertEqual(compose_overall_report(rows), expected)

    def test_invalid_cases(self):
        for rows in [[], [["TỔNG THỂ:"]], [["report"], ["- NIW:"]], [["TỔNG THỂ:"], [""]]]:
            with self.assertRaises(ValueError):
                compose_overall_report(rows)


if __name__ == "__main__":
    unittest.main()