# -*- coding: utf-8 -*-
"""
qa_verify_course_chapter.py
One-click QA verification for a university course chapter across 002..007:
1. All .docx files in 002/003/004/005/006 for the chapter (and syllabus) use 標楷體 and have 0 raw $, \\, <!--, ```.
2. Syllabus .docx table contains academic color codes (1A365D, D1FAE5, FEE2E2, FFFAF0).
3. TronClass .md and .xlsx have 0 raw $ / \\, non-empty required fields, and match expected count.
4. No stray .py or .json files remain inside 002..007 (excluding 007/schemas/*.json).
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path
import docx
import openpyxl


def check_docx(p: Path, check_syllabus_colors: bool = False) -> tuple[bool, str]:
    d = docx.Document(p)
    txt = "\n".join(par.text for par in d.paragraphs)
    with zipfile.ZipFile(p) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    fonts = set(re.findall(r'w:eastAsia="([^"]+)"', xml))
    if fonts != {"標楷體"}:
        return False, f"Unexpected EastAsia fonts {fonts}"
    for tok in ("$", "\\", "<!--", "```"):
        if tok in txt:
            return False, f"Found raw token '{tok}' in DOCX text"
    if check_syllabus_colors:
        for hex_col in ("1A365D", "D1FAE5", "FEE2E2", "FFFAF0"):
            if hex_col not in xml:
                return False, f"Syllabus DOCX missing expected color #{hex_col}"
    return True, f"Paragraphs={len(d.paragraphs)}, Tables={len(d.tables)}, Images={len(d.inline_shapes)}, Fonts={fonts}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify all deliverables for a course chapter across 002..007.")
    parser.add_argument("--course-dir", required=True, help="Root directory of the course workspace.")
    parser.add_argument("--chapter", default="Ch01", help="Chapter prefix to check, e.g. Ch01.")
    parser.add_argument("--expected-quiz", type=int, default=None, help="Expected number of quiz questions.")
    args = parser.parse_args()

    base = Path(args.course_dir)
    failures = []

    # Helper: find subdirectories dynamically by prefix 002. .. 007.
    def find_sub(prefix: str) -> Path | None:
        for d in base.iterdir():
            if d.is_dir() and d.name.startswith(prefix):
                return d
        return None

    # 1. Check all .docx matching chapter or syllabus
    docx_targets = []
    for prefix in ("002.", "003.", "004.", "005.", "006."):
        d = find_sub(prefix)
        if not d:
            continue
        for f in d.rglob("*.docx"):
            if prefix == "003." or args.chapter.lower() in str(f).lower():
                docx_targets.append((f, prefix == "003."))

    for f, is_syl in sorted(docx_targets):
        ok, msg = check_docx(f, check_syllabus_colors=is_syl)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] DOCX: {f.relative_to(base)} -> {msg}")
        if not ok:
            failures.append(f"{f.name}: {msg}")

    # 2. Check TronClass .md and .xlsx
    q_dir = find_sub("005.")
    if q_dir:
        for f in q_dir.rglob("*.md"):
            if args.chapter.lower() in str(f).lower() and "創課" in f.name:
                txt = f.read_text(encoding="utf-8")
                q_count = len(re.findall(r"^### 第 \d+ 題", txt, re.MULTILINE))
                ok = ("$" not in txt) and ("\\" not in txt) and (args.expected_quiz is None or q_count == args.expected_quiz)
                print(f"[{'PASS' if ok else 'FAIL'}] QUIZ MD: {f.relative_to(base)} -> Questions={q_count}, $=False, \\=False")
                if not ok:
                    failures.append(f"{f.name}: quiz markdown check failed (q_count={q_count})")
        for f in q_dir.rglob("*.xlsx"):
            if args.chapter.lower() in str(f).lower():
                wb = openpyxl.load_workbook(f)
                ws = wb.active
                rows = list(ws.iter_rows(min_row=2, values_only=True))
                bad = [i for i, r in enumerate(rows, 1) if not (r[0] and r[1] and r[2] and r[3]) or any("$" in str(v) or "\\" in str(v) for v in r if v is not None)]
                ok = (len(bad) == 0) and (args.expected_quiz is None or len(rows) == args.expected_quiz)
                print(f"[{'PASS' if ok else 'FAIL'}] QUIZ XLSX: {f.relative_to(base)} -> Rows={len(rows)}, BadRows={bad}")
                if not ok:
                    failures.append(f"{f.name}: Excel rows={len(rows)}, bad={bad}")

    # 3. Check zero stray .py / .json across 002..007
    stray = []
    for prefix in ("002.", "003.", "004.", "005.", "006.", "007."):
        d = find_sub(prefix)
        if not d:
            continue
        for f in d.rglob("*"):
            if f.is_file() and f.suffix.lower() in (".py", ".json"):
                if prefix == "007." and f.parent.name == "schemas":
                    continue
                stray.append(str(f.relative_to(base)))
    ok_clean = len(stray) == 0
    print(f"[{'PASS' if ok_clean else 'FAIL'}] CLEANLINESS: Stray .py/.json count = {len(stray)} {stray if stray else ''}")
    if not ok_clean:
        failures.append(f"Stray files: {stray}")

    if failures:
        print(f"\nQA FAILED with {len(failures)} issue(s).")
        sys.exit(1)
    print("\nALL COURSE CHAPTER QA CHECKS PASSED.")


if __name__ == "__main__":
    main()
