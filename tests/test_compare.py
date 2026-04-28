import unittest
import tempfile
from pathlib import Path
from binundiff.compare import BinaryComparator, BlockType

class TestBinaryComparator(unittest.TestCase):
    def setUp(self):
        self.tmp1 = tempfile.NamedTemporaryFile(delete=False)
        self.tmp2 = tempfile.NamedTemporaryFile(delete=False)

    def tearDown(self):
        Path(self.tmp1.name).unlink(missing_ok=True)
        Path(self.tmp2.name).unlink(missing_ok=True)

    def test_identical_files(self):
        data = b"Hello World" * 100
        self.tmp1.write(data)
        self.tmp2.write(data)
        self.tmp1.close()
        self.tmp2.close()

        comparator = BinaryComparator(self.tmp1.name, self.tmp2.name, block_size=10, mode="unmatched")
        results = list(comparator.compare())
        # Should only contain the header info, no DIFF blocks
        diff_found = any("[DIFF]" in r for r in results)
        self.assertFalse(diff_found)

    def test_different_files(self):
        self.tmp1.write(b"A" * 50 + b"B" * 50)
        self.tmp2.write(b"A" * 50 + b"C" * 50)
        self.tmp1.close()
        self.tmp2.close()

        comparator = BinaryComparator(self.tmp1.name, self.tmp2.name, block_size=10, mode="unmatched")
        results = list(comparator.compare())
        diff_found = any("[DIFF]" in r for r in results)
        self.assertTrue(diff_found)

    def test_hex_formatting(self):
        comparator = BinaryComparator(self.tmp1.name, self.tmp2.name)
        data = b"\x00\x01\x02\x03Test"
        formatted = comparator._format_hex(data, 0)
        self.assertIn("00 01 02 03 54 65 73 74", formatted)
        self.assertIn("|....Test|", formatted)

if __name__ == "__main__":
    unittest.main()
