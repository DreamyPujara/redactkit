#!/usr/bin/env python3
"""redactkit: small offline redactor for documented local-text patterns."""
import argparse
import hashlib
import re
import sys

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?1[-. ]?)?(?:\(\d{3}\)|\d{3})[-. ]?\d{3}[-. ]?\d{4}(?!\w)")
ID_RE = re.compile(r"\b(?:CUST|USER|TICKET|CASE)-\d{4,10}\b")

PATTERNS = (("email", EMAIL_RE), ("phone", PHONE_RE), ("id", ID_RE))


def _token(kind, value, seen):
    key = (kind, value)
    if key not in seen:
        digest = hashlib.sha256((kind + "\0" + value).encode("utf-8")).hexdigest()[:8]
        seen[key] = f"<{kind.upper()}:{digest}>"
    return seen[key]


def _phone_shape(value, replacement):
    """Preserve separators/length while replacing digits with deterministic digits."""
    digits = "".join(ch for ch in replacement if ch.isdigit())
    if not digits:
        digits = "0"
    out = []
    i = 0
    for ch in value:
        if ch.isdigit():
            out.append(digits[i % len(digits)])
            i += 1
        else:
            out.append(ch)
    return "".join(out)


def redact(text, preserve_phone_format=False):
    """Return (redacted_text, counts) for documented patterns only."""
    seen = {}
    counts = {"email": 0, "phone": 0, "id": 0}
    result = text
    for kind, regex in PATTERNS:
        def repl(match, kind=kind):
            raw = match.group(0)
            counts[kind] += 1
            replacement = _token(kind, raw, seen)
            if kind == "phone" and preserve_phone_format:
                return _phone_shape(raw, replacement)
            return replacement
        result = regex.sub(repl, result)
    return result, counts


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline redaction for documented email, phone, and synthetic ID patterns.")
    parser.add_argument("path", nargs="?", help="UTF-8 text file to read; omit for stdin")
    parser.add_argument("--preserve-phone-format", action="store_true", help="keep phone punctuation/length using pseudonymous digits")
    parser.add_argument("--summary", action="store_true", help="write redaction counts to stderr")
    args = parser.parse_args(argv)

    if args.path:
        with open(args.path, "r", encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    redacted, counts = redact(text, args.preserve_phone_format)
    sys.stdout.write(redacted)
    if args.summary:
        sys.stderr.write("\n".join(f"{k}: {counts[k]}" for k in ("email", "phone", "id")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
