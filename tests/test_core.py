"""
SRC v2.0 — Unit Tests (basic import & logic tests)
Run: python3 -m pytest tests/ -v
atau: python3 tests/test_core.py
"""

import sys
import unittest
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestNIKParser(unittest.TestCase):
    def test_valid_male(self):
        from modules.nik import parse_nik
        r = parse_nik("3201011504900001")
        self.assertIsNotNone(r)
        self.assertEqual(r["jenis_kelamin"], "Laki-laki")
        self.assertEqual(r["kode_provinsi"], "32")
        self.assertEqual(r["provinsi"], "Jawa Barat")
        self.assertEqual(r["nomor_urut"], "0001")

    def test_valid_female(self):
        from modules.nik import parse_nik
        # Perempuan: tanggal + 40
        r = parse_nik("3201015504900001")
        self.assertIsNotNone(r)
        self.assertEqual(r["jenis_kelamin"], "Perempuan")

    def test_invalid_length(self):
        from modules.nik import parse_nik
        self.assertIsNone(parse_nik("1234"))
        self.assertIsNone(parse_nik("12345678901234567"))

    def test_invalid_nonnumeric(self):
        from modules.nik import parse_nik
        self.assertIsNone(parse_nik("320101150490000X"))


class TestHashTools(unittest.TestCase):
    def test_md5(self):
        from modules.tool_hash import hash_text
        r = hash_text("hello")
        self.assertEqual(r["MD5"], "5d41402abc4b2a76b9719d911017c592")

    def test_sha256(self):
        from modules.tool_hash import hash_text
        r = hash_text("hello")
        self.assertEqual(
            r["SHA256"],
            "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
        )

    def test_all_keys_present(self):
        from modules.tool_hash import hash_text
        r = hash_text("test")
        for key in ["MD5", "SHA1", "SHA256", "SHA512"]:
            self.assertIn(key, r)


class TestURLTools(unittest.TestCase):
    def test_parse_url(self):
        from modules.tool_url import _parse_url
        r = _parse_url("https://example.com:8080/path?q=1#anchor")
        self.assertEqual(r["Scheme"], "https")
        self.assertEqual(r["Host"], "example.com")
        self.assertEqual(r["Port"], "8080")
        self.assertEqual(r["Path"], "/path")

    def test_parse_simple(self):
        from modules.tool_url import _parse_url
        r = _parse_url("https://google.com")
        self.assertEqual(r["Scheme"], "https")
        self.assertEqual(r["Host"], "google.com")


class TestPhoneValidation(unittest.TestCase):
    def test_valid_indonesian(self):
        import phonenumbers
        p = phonenumbers.parse("+6281234567890", None)
        self.assertTrue(phonenumbers.is_valid_number(p))

    def test_invalid_number(self):
        import phonenumbers
        with self.assertRaises(phonenumbers.phonenumberutil.NumberParseException):
            phonenumbers.parse("bukan-nomor", None)


class TestUtils(unittest.TestCase):
    def test_flatten_dict(self):
        from modules.utils import _flatten
        lines = []
        _flatten({"key": "value", "nested": {"a": 1}}, lines)
        self.assertIn("key: value", lines)

    def test_flatten_list(self):
        from modules.utils import _flatten
        lines = []
        _flatten([{"x": 1}, {"x": 2}], lines)
        self.assertTrue(len(lines) > 0)


if __name__ == "__main__":
    print("SRC v2.0 — Running Tests\n")
    unittest.main(verbosity=2)
