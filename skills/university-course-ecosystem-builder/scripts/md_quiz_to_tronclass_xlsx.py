# -*- coding: utf-8 -*-
"""
md_quiz_to_tronclass_xlsx.py
Convert a zero-LaTeX TronClass Markdown quiz bank (### 第 N 題【...】)
into a TronClass batch-import Excel (.xlsx) file, auto-detecting True/False,
Single-Choice, and Multiple-Choice questions without hardcoding question ranges.
"""
import argparse
import re
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

Q_BLOCK_RE = re.compile(
    r"^### 第 (\d+) 題【([^】]+)】[^\n]*\n(.*?)(?=^### 第 \d+ 題|^## |\Z)",
    re.MULTILINE | re.DOTALL,
)


def parse_questions(text: str) -> list[dict]:
    rows = []
    for m in Q_BLOCK_RE.finditer(text):
        qnum = int(m.group(1))
        header_line = m.group(0).splitlines()[0]
        body = m.group(3).strip()

        stem_m = re.search(r"^\*\*題目\*\*：(.+)$", body, re.MULTILINE)
        ans_m = re.search(r"^- \*\*答案\*\*：(.+)$", body, re.MULTILINE)
        diff_m = re.search(r"^- \*\*難易度\*\*：(.+)$", body, re.MULTILINE)
        exp_m = re.search(r"^- \*\*解析\*\*：([\s\S]+?)(?=^- \*\*|\Z)", body, re.MULTILINE)

        if not (stem_m and ans_m and diff_m and exp_m):
            raise ValueError(f"Missing required field (題目/答案/難易度/解析) in Q{qnum}")

        stem = stem_m.group(1).strip()
        ans_raw = ans_m.group(1).strip()
        diff = diff_m.group(1).strip()
        exp = re.sub(r"\n\s+", "\n", exp_m.group(1).strip())

        opts = {}
        for opt_m in re.finditer(r"^- ([A-G])\. (.+)$", body, re.MULTILINE):
            opts[opt_m.group(1)] = opt_m.group(2).strip()

        # Auto-detect question type from answer & options
        ans_clean = re.sub(r"[（(〔\[].*", "", ans_raw).strip()
        if not opts and (ans_raw.startswith("O") or ans_raw.startswith("X")):
            qtype = "是非題"
            ans = "A" if ans_raw.startswith("O") else "B"
        elif "," in ans_clean or "應選" in header_line or len(opts) >= 5:
            qtype = "複選題"
            ans = re.sub(r"\s+", "", ans_clean)
        else:
            qtype = "單選題"
            ans = ans_clean

        rows.append({
            "qtype": qtype,
            "stem": stem,
            "diff": diff,
            "ans": ans,
            "exp": exp,
            "A": opts.get("A", ""),
            "B": opts.get("B", ""),
            "C": opts.get("C", ""),
            "D": opts.get("D", ""),
            "E": opts.get("E", ""),
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert TronClass Markdown quiz bank to Excel (.xlsx).")
    parser.add_argument("--input", required=True, help="Input TronClass quiz Markdown path.")
    parser.add_argument("--output", required=True, help="Output Excel (.xlsx) path.")
    parser.add_argument("--expected-questions", type=int, default=None, help="Optional expected question count.")
    args = parser.parse_args()

    md_path = Path(args.input)
    xlsx_path = Path(args.output)
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)

    text = md_path.read_text(encoding="utf-8")
    if "$" in text or "\\" in text:
        raise ValueError(f"Found forbidden '$' or '\\\\' in quiz Markdown: {md_path}")

    rows = parse_questions(text)
    if args.expected_questions is not None and len(rows) != args.expected_questions:
        raise ValueError(f"Expected {args.expected_questions} questions, got {len(rows)}")
    if not rows:
        raise ValueError("No questions parsed from Markdown.")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "創課匯入題庫"

    headers = ["題型*", "題幹*", "難易度*", "答案*", "正確答案解釋", "選項-A", "選項-B", "選項-C", "選項-D", "選項-E"]
    ws.append(headers)

    header_fill = PatternFill("solid", fgColor="1A365D")
    header_font = Font(name="微軟正黑體", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="微軟正黑體", size=10.5)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col_idx in range(1, len(headers) + 1):
        c = ws.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    counts = {"是非題": 0, "單選題": 0, "複選題": 0}
    for r in rows:
        counts[r["qtype"]] = counts.get(r["qtype"], 0) + 1
        vals = [r["qtype"], r["stem"], r["diff"], r["ans"], r["exp"], r["A"], r["B"], r["C"], r["D"], r["E"]]
        for v in vals:
            if "$" in str(v) or "\\" in str(v):
                raise ValueError(f"Invalid '$' or '\\\\' in Excel cell: {v}")
        if not (r["qtype"] and r["stem"] and r["diff"] and r["ans"]):
            raise ValueError(f"Empty required field in parsed row: {r}")
        ws.append(vals)

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=10):
        for idx, cell in enumerate(row, 1):
            cell.font = body_font
            cell.border = border
            horiz = "center" if idx in (1, 3, 4) else "left"
            cell.alignment = Alignment(horizontal=horiz, vertical="top", wrap_text=True)

    widths = [12, 48, 10, 12, 52, 28, 28, 28, 28, 28]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 28

    wb.save(xlsx_path)
    print(f"Saved {len(rows)} TronClass questions ({counts}) to: {xlsx_path}")


if __name__ == "__main__":
    main()
