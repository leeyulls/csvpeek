import unittest
from csvpeek import clean_csv_text, decode_bytes


class TestCsvPeek(unittest.TestCase):
    def test_dedup_and_blank(self):
        raw = "name,email\nalice,a@b.com\n\nalice,a@b.com\nbob,b@b.com\n"
        cleaned, kept, removed = clean_csv_text(raw)
        self.assertEqual(kept, 3)
        self.assertEqual(removed, 2)
        self.assertIn("bob,b@b.com", cleaned)

    def test_cp949_decode(self):
        raw = "이름,금액\n홍길동,1000\n".encode("cp949")
        text, enc = decode_bytes(raw)
        self.assertEqual(enc, "cp949")
        self.assertIn("홍길동", text)


if __name__ == "__main__":
    unittest.main()
