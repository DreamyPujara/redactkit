import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout

import tool


class RedactKitTests(unittest.TestCase):
    def test_repeated_email_gets_same_pseudonym(self):
        text = "ana@example.test then ana@example.test"
        redacted, counts = tool.redact(text)
        parts = redacted.split(" then ")
        self.assertEqual(parts[0], parts[1])
        self.assertEqual(counts["email"], 2)
        self.assertNotIn("ana@example.test", redacted)

    def test_false_positive_fixture_is_not_redacted(self):
        text = "Not emails: user@example, a@b, docs@example.invalid/path"
        redacted, counts = tool.redact(text)
        self.assertIn("user@example", redacted)
        self.assertIn("a@b", redacted)
        self.assertEqual(counts["email"], 1)

    def test_preserve_phone_format_keeps_shape(self):
        text = "Call (212) 555-0199 or 212.555.0199"
        redacted, counts = tool.redact(text, preserve_phone_format=True)
        self.assertEqual(counts["phone"], 2)
        self.assertRegex(redacted, r"Call \(\d{3}\) \d{3}-\d{4} or \d{3}\.\d{3}\.\d{4}")
        self.assertNotIn("212", redacted)

    def test_main_summary_counts_to_stderr(self):
        stdin = sys.stdin
        out = io.StringIO()
        err = io.StringIO()
        try:
            sys.stdin = io.StringIO("x@y.test CUST-1234 212-555-0199")
            with redirect_stdout(out), redirect_stderr(err):
                code = tool.main(["--summary"])
        finally:
            sys.stdin = stdin
        self.assertEqual(code, 0)
        self.assertIn("<EMAIL:", out.getvalue())
        self.assertIn("email: 1", err.getvalue())
        self.assertIn("phone: 1", err.getvalue())
        self.assertIn("id: 1", err.getvalue())


if __name__ == "__main__":
    unittest.main()
