"""Offline JA to EN game string checks. Exit 0 clean, 1 findings, 2 input error."""
import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter

TOKEN = re.compile(r"\{[\w.]+(?::[^{}]+)?\}|%(?:\d+\$)?[dsif]|\\[nt]")
TAG = re.compile(r"</?([a-zA-Z]+)(?:=[^>]*)?>")
KANA = re.compile(r"[ぁ-んァ-ヴ]")

def balanced(text):
    stack = []
    for match in TAG.finditer(text):
        tag = match[1]
        if match[0].startswith("</"):
            if not stack or stack.pop() != tag:
                return False
        else:
            stack.append(tag)
    return not stack

def cells(text):
    return max((sum(2 if unicodedata.east_asian_width(c) in "WF" else 1
                    for c in line if not unicodedata.combining(c))
                for line in TAG.sub("", text).replace(r"\n", "\n").splitlines()), default=0)

def check(stream):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != ["id", "ja", "en", "limit"]:
        raise ValueError("expected header id,ja,en,limit")
    seen = set()
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"invalid column count at line {reader.line_num}")
        key, src, dst, limit = (s.strip() for s in row.values())
        if not limit.isdecimal() or int(limit) < 1:
            raise ValueError(f"invalid limit at line {reader.line_num}")
        def issue(code, detail):
            return dict(line=reader.line_num, id=key, code=code, detail=detail)
        if not key or key in seen:
            yield issue("KEY", "Provide a unique nonempty ID")
        seen.add(key)
        if not src or not dst:
            yield issue("EMPTY", "Missing source or translation")
            continue
        a, b = (Counter(TOKEN.findall(t)) for t in (src, dst))
        if a != b:
            yield issue("TOKEN", f"missing {dict(a-b)}, extra {dict(b-a)}")
        if not balanced(dst) or Counter(m[0] for m in TAG.finditer(src)) != Counter(m[0] for m in TAG.finditer(dst)):
            yield issue("TAG", "Check markup parity and nesting")
        if KANA.search(dst):
            yield issue("KANA", "Review possible untranslated Japanese")
        if cells(dst) > int(limit):
            yield issue("WIDTH", f"{cells(dst)} cells exceeds {limit}")
    if not seen:
        raise ValueError("empty string table")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            errors = list(check(stream))
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(errors, indent=2))
    else:
        for e in errors:
            print("{line} {id} {code} {detail}".format(**e))
    return int(bool(errors))

if __name__ == "__main__":
    sys.exit(main())
