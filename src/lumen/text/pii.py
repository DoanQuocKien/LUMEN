"""Privacy helpers: student IDs (MSSV) and the names beside them must never reach git, slides or the report."""
from __future__ import annotations

import re

# UIT student IDs: YY + faculty digit 5 + 5 digits (e.g. 21520001, 19521234). Requiring year 07-29, third digit 5
# and last four digits that are not 0000 keeps round amounts (10000000, 50000000) and phone numbers out.
_MSSV = re.compile(r"(?<!\d)(?:0[7-9]|1\d|2\d)5\d{5}(?!\d)")
_CAP = r"(?:[A-ZÀ-Ỵ][a-zà-ỹ]+(?![0-9])|[A-ZÀ-Ỵ]{2,}(?![A-Za-z0-9]))"  # KHMT2021 (class code) is not a name
# two or more consecutive capitalised words = a person's name in a student list row
_NAME = re.compile(rf"{_CAP}(?:[ \t]+{_CAP}){{1,5}}")


class _Mssv:
    """MSSV matcher with the 'last four digits are not 0000' rule (round amounts such as 20500000)."""

    @staticmethod
    def _ok(m: re.Match) -> bool:
        return not m.group(0).endswith("0000")

    def search(self, text: str):
        return next((m for m in _MSSV.finditer(text) if self._ok(m)), None)

    def sub(self, repl: str, text: str) -> str:
        return _MSSV.sub(lambda m: repl if self._ok(m) else m.group(0), text)


MSSV = _Mssv()


def has_mssv(text: str) -> bool:
    return MSSV.search(text) is not None


def mask_mssv(text: str) -> str:
    return MSSV.sub("********", text)


def scrub_student_rows(text: str) -> str:
    """On every line that holds an MSSV: mask the ID and remove the name(s) beside it.

    Lines without an MSSV (headings, sentences) are left alone. Class codes (KHMT2021), scores and dates stay."""
    out = []
    for line in text.splitlines():
        if MSSV.search(line):
            line = _NAME.sub("[ten]", MSSV.sub("********", line))
        out.append(line)
    return "\n".join(out)


def looks_like_name_row(line: str) -> bool:
    """A line that is only a person-style name (two or more capitalised words): possible wrapped student-list row."""
    return _NAME.fullmatch(line.strip()) is not None
