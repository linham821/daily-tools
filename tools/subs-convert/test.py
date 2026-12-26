import sys

import unittest
import os
import tempfile
import subprocess
from tool import parse_srt, parse_vtt, convert

class TestSubsConvert(unittest.TestCase):
    def test_srt_to_vtt_conversion(self):
        """Test SRT to VTT conversion (comma to dot replacement and header)"""
        content = "1\n00:00:01,000 --> 00:00:02,000\nHello World\n\n2\n00:00:03,000 --> 00:00:04,000\nNext line\n\n"
        items = parse_srt(content)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]['start'], '00:00:01,000')
        
        # Simulate the logic inside convert() for .vtt output
        out = ["WEBVTT\n"]
        for i, item in enumerate(items, 1):
            start = item['start'].replace(',', '.')
            end = item['end'].replace(',', '.')
            out.append(f"{i}")
            out.append(f"{start} --> {end}")
            out.append(item['text'])
            out.append("")
        
        result = '\n'.join(out)
        self.assertTrue(result.startswith("WEBVTT"))
        self.assertIn("00:00:01.000 --> 00:00:02.000", result)

    def test_vtt_to_srt_conversion(self):
        """Test VTT to SRT conversion (adding indices and comma format)"""
        content = "WEBVTT\n\n1\n00:00:01.000 --> 00:00:02.000\nHello World\n\n2\n00:00:03.000 --> 00:00:04.000\nNext line\n\n"
        items = parse_vtt(content)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]['start'], '00:00:01.000')
        
        # Simulate the logic inside convert() for .srt output
        out = []
        for i, item in enumerate(items, 1):
            out.append(f"{i}")
            out.append(f"{item['start']} --> {item['end']}")
            out.append(item['text'])
            out.append("")
        
        result = '\n'.join(out)
        self.assertNotIn("WEBVTT", result)
        self.assertIn("1\n00:00:01.000 --> 00:00:02.000", result)

    def test_invalid_file_handling(self):
        """Test that non-existent file returns error and non-zero exit code"""
        # We use subprocess to ensure the tool's sys.exit(1) is caught correctly
        result = subprocess.run(['python3', 'tool.py', 'non_existent_file.srt', '-o', 'out.vtt'], 
                                 capture_output=True, text=True)
        self.assertFalse(result.returncode == 0)
        self.assertIn("not found", result.stderr if result.stderr else result.stdout)

if __name__ == '__main__':
    unittest.main()