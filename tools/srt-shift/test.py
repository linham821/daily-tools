#!/usr/bin/env python3
"""srt-shift 的单元测试：python3 test.py"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import tool  # noqa: E402

SAMPLE = """1
00:00:01,000 --> 00:00:02,500
第一句

2
00:00:10,000 --> 00:00:12,000
第二句
"""


class ParseTest(unittest.TestCase):
    def test_parse_comma(self):
        self.assertEqual(tool.parse_timecode("00:00:01,500"), 1500)

    def test_parse_dot_and_short_ms(self):
        self.assertEqual(tool.parse_timecode("01:02:03.45"), 3723450)

    def test_format_pads(self):
        self.assertEqual(tool.format_timecode(62500), "00:01:02,500")

    def test_format_clamps_negative(self):
        self.assertEqual(tool.format_timecode(-900), "00:00:00,000")


class ShiftTest(unittest.TestCase):
    def test_shift_forward(self):
        body, n = tool.shift_text(SAMPLE, 1.5)
        self.assertEqual(n, 2)
        self.assertIn("00:00:02,500 --> 00:00:04,000", body)
        self.assertIn("00:00:11,500 --> 00:00:13,500", body)

    def test_shift_backward_clamped_at_zero(self):
        body, n = tool.shift_text(SAMPLE, -30)
        self.assertEqual(n, 2)
        self.assertIn("00:00:00,000 --> 00:00:00,000", body)

    def test_text_lines_untouched(self):
        body, _ = tool.shift_text(SAMPLE, 1)
        self.assertIn("第一句", body)
        self.assertIn("第二句", body)

    def test_crlf_preserved(self):
        body, _ = tool.shift_text(SAMPLE.replace("\n", "\r\n"), 1)
        self.assertIn("\r\n", body)
        self.assertNotIn("\n\n\n", body.replace("\r\n", "\n").replace("\n\n", "\n"))

    def test_non_srt_returns_zero(self):
        _, n = tool.shift_text("这不是字幕\n随便几行\n", 1)
        self.assertEqual(n, 0)

    def test_fractional_rounding(self):
        body, _ = tool.shift_text("1\n00:00:00,000 --> 00:00:01,000\nA\n", 0.0004)
        self.assertIn("00:00:00,000 --> 00:00:01,000", body)


class CliTest(unittest.TestCase):
    def test_cli_writes_file(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.srt"
            dst = Path(d) / "b.srt"
            src.write_text(SAMPLE, encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(Path(tool.__file__)), str(src), "-s", "-1", "-o", str(dst)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("00:00:00,000 --> 00:00:01,500", dst.read_text(encoding="utf-8"))

    def test_cli_rejects_garbage(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "x.txt"
            src.write_text("hello\n", encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(Path(tool.__file__)), str(src), "-s", "1"],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 2)

    def test_cli_refuses_overwrite_input(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.srt"
            src.write_text(SAMPLE, encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(Path(tool.__file__)), str(src), "-s", "1", "-o", str(src)],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
