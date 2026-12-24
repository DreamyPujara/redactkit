# redactkit

A tiny offline Python standard-library CLI for people sharing local notes, sample logs, or bug reports that contain **clearly documented** email addresses, North American phone numbers, and synthetic IDs like `CUST-123456`.

It does not promise complete PII detection. It only redacts the patterns listed above.

## Run

```bash
python tool.py notes.txt > redacted.txt
cat notes.txt | python tool.py --summary
python tool.py --preserve-phone-format notes.txt
```

## Example

Input:

```text
Email ana@example.test, call (212) 555-0199, case CUST-123456.
Repeat ana@example.test.
```

Output:

```text
Email <EMAIL:584b2b01>, call <PHONE:92bc0a34>, case <ID:158ae0d3>.
Repeat <EMAIL:584b2b01>.
```

Placeholders are deterministic within and across runs for the exact same matched value. Phone format preservation keeps punctuation and length but swaps digits for pseudonymous digits.

## Metrics covered by tests

- repeated emails get the same pseudonym
- separate pattern kinds are counted in `--summary`
- `--preserve-phone-format` keeps phone punctuation shape
- known false-positive fixture text such as `user@example` is not redacted

## Tradeoffs and non-goals

This first version favors predictable, reviewable regexes over broad detection. It does not detect names, addresses, international phone formats, free-form identifiers, images, PDFs, or secrets. Repository contents and examples are synthetic. AI assistance was used to draft the code and docs; review before using on sensitive data.
