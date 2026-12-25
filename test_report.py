import unittest
from src.composer import compose_overall_report


class TestOverallReport(unittest.TestCase):
    def test_valid_overall_template_with_new_rows(self):
        rows = [
            ["TỔNG THỂ:", "ignore"],
            ["- NIW:"],
            [],
            ["Vấn đề khác:"],
            ["- bác sĩ gia đình:"],
            ["- Nội dung mới thêm ở cột A: đã cập nhật"],
        ]
        expected = (
            "TỔNG THỂ:\n"
            "- NIW:\n\n"
            "Vấn đề khác:\n"
            "- bác sĩ gia đình:\n"
            "- Nội dung mới thêm ở cột A: đã cập nhật"
        )
        self.assertEqual(compose_overall_report(rows), expected)

    def test_any_new_content_on_column_a_allowed(self):
        rows = [
            ["Tiêu đề mới hoặc ghi chú mới"],
            ["- Nội dung 1"],
        ]
        self.assertEqual(
            compose_overall_report(rows),
            "Tiêu đề mới hoặc ghi chú mới\n- Nội dung 1",
        )

    def test_empty_cases(self):
        for rows in [[], [[]], [["   "], ["\xa0"]]]:
            with self.assertRaises(ValueError):
                compose_overall_report(rows)


if __name__ == "__main__":
    unittest.main()