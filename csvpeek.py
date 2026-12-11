#!/usr/bin/env python3
"""csvpeek: Zero-dependency offline CSV duplicate & encoding cleaner CLI."""
import argparse
import csv
import io
from pathlib import Path


def decode_bytes(raw: bytes) -> tuple[str, str]:
    for enc in ("utf-8-sig", "utf-8", "cp949", "euc-kr"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace"), "utf-8-replace"


def clean_csv_text(text: str) -> tuple[str, int, int]:
    rows = list(csv.reader(io.StringIO(text)))
    seen = set()
    kept = []
    removed = 0
    for row in rows:
        if not any(cell.strip() for cell in row):
            removed += 1
            continue
        key = tuple(cell.strip() for cell in row)
        if key in seen:
            removed += 1
            continue
        seen.add(key)
        kept.append(row)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(kept)
    return buf.getvalue(), len(kept), removed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Offline CSV deduplicator & UTF-8/CP949 cleaner.")
    parser.add_argument("input", type=Path, help="Input CSV file")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Cleaned UTF-8 BOM CSV output")
    args = parser.parse_args(argv)
    text, enc = decode_bytes(args.input.read_bytes())
    cleaned, kept, removed = clean_csv_text(text)
    args.output.write_bytes(b"\xef\xbb\xbf" + cleaned.encode("utf-8"))
    print(f"Decoded as {enc} | Kept {kept} rows | Removed {removed} empty/duplicate rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
