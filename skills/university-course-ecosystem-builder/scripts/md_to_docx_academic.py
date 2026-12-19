# -*- coding: utf-8 -*-
"""Reusable publication-grade Markdown-to-DOCX converter for Biomechanics textbook."""
import argparse
import os
import re
import sys
from pathlib import Path
from PIL import Image as PILImage
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

NAVY_HEX = "0F2942"
TEAL_HEX = "0E7C7B"
AMBER_HEX = "D97706"
SLATE_HEX = "475569"
BG_LIGHT_HEX = "F1F5F9"
BG_TEAL_HEX = "F0FDFA"
BG_AMBER_HEX = "FFFBEB"
BORDER_HEX = "CBD5E1"

NAVY_RGB = RGBColor(0x0F, 0x29, 0x42)
TEAL_RGB = RGBColor(0x0E, 0x7C, 0x7B)
AMBER_RGB = RGBColor(0xB4, 0x53, 0x09)
SLATE_RGB = RGBColor(0x47, 0x55, 0x69)
BODY_RGB = RGBColor(0x1E, 0x29, 0x3B)
WHITE_RGB = RGBColor(0xFF, 0xFF, 0xFF)


def set_run_font(run, font_size=11.5, bold=False, italic=False, color=BODY_RGB, ascii_font="Times New Roman", ea_font="標楷體"):
    run.font.size = Pt(font_size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    run.font.name = ascii_font
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)
    rFonts.set(qn("w:cs"), ascii_font)


def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, border_color=BORDER_HEX):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_p_bottom_border(p, color_hex=TEAL_HEX, sz="12"):
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="{sz}" w:space="4" w:color="{color_hex}"/></w:pBdr>')
    pPr.append(pBdr)


def add_callout_shading(p, fill_hex=BG_LIGHT_HEX, left_border_hex=TEAL_HEX):
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="24" w:space="10" w:color="{left_border_hex}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="6" w:color="{fill_hex}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="6" w:color="{fill_hex}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="8" w:color="{fill_hex}"/>'
        f'</w:pBdr>'
    )
    pPr.append(shd)
    pPr.append(pBdr)


def add_field(p, field_name, font_size=9, color=SLATE_RGB):
    run = p.add_run()
    set_run_font(run, font_size=font_size, color=color)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_name))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def latex_to_unicode(expr):
    """Convert LaTeX math string cleanly to readable Unicode without any raw $ or \\."""
    s = expr.strip()
    # Handle \text{...}, \mathbf{...}, \mathrm{...} FIRST so nested braces in \frac/\sqrt are unwrapped
    s = s.replace(r"\dfrac{", r"\frac{")
    for _ in range(4):
        s_new = re.sub(r"\\(?:text|mathbf|mathrm)\{([^{}]+)\}", r"\1", s)
        if s_new == s:
            break
        s = s_new
    # Handle \vec{X} -> X⃗
    s = re.sub(r"\\vec\{([^{}]+)\}", lambda m: m.group(1) + "\u20d7", s)
    # Handle \frac{a}{b} -> (a)/(b) with brace matching
    while r"\frac{" in s:
        idx = s.find(r"\frac{")
        def extract_brace(text, start):
            depth, i = 0, start
            while i < len(text):
                if text[i] == "{": depth += 1
                elif text[i] == "}":
                    depth -= 1
                    if depth == 0: return text[start+1:i], i + 1
                i += 1
            return None, start
        num, nxt = extract_brace(s, idx + 5)
        if num is None or nxt >= len(s) or s[nxt] != "{":
            break
        den, end = extract_brace(s, nxt)
        if den is None:
            break
        s = s[:idx] + f"({num}) / ({den})" + s[end:]
    # Handle \sqrt{a} -> √(a)
    for _ in range(3):
        m = re.search(r"\\sqrt\{([^{}]+)\}", s)
        if not m:
            break
        s = s[:m.start()] + f"√({m.group(1)})" + s[m.end():]
    # Common LaTeX commands
    replacements = [
        (r"\implies", "⇒"), (r"\Rightarrow", "⇒"), (r"\rightarrow", "→"), (r"\to", "→"),
        (r"\sum", "∑"), (r"\times", "×"), (r"\cdot", "·"), (r"\approx", "≈"),
        (r"\leq", "≤"), (r"\geq", "≥"), (r"\neq", "≠"), (r"\pm", "±"),
        (r"\ll", "≪"), (r"\gg", "≫"), (r"\infty", "∞"),
        (r"\alpha", "α"), (r"\beta", "β"), (r"\gamma", "γ"), (r"\delta", "δ"), (r"\theta", "θ"),
        (r"\phi", "φ"), (r"\psi", "ψ"), (r"\tau", "τ"), (r"\sigma", "σ"),
        (r"\varepsilon", "ε"), (r"\epsilon", "ε"), (r"\eta", "η"), (r"\mu", "μ"), (r"\rho", "ρ"), (r"\lambda", "λ"),
        (r"\omega", "ω"), (r"\pi", "π"), (r"\propto", "∝"), (r"\sim", "~"),
        (r"\Delta", "Δ"), (r"\Sigma", "∑"), (r"\Omega", "Ω"),
        (r"\sin", "sin"), (r"\cos", "cos"), (r"\tan", "tan"), (r"\arctan", "arctan"),
        (r"\max", "max"), (r"\min", "min"), (r"\ln", "ln"), (r"\log", "log"), (r"\exp", "exp"),
        (r"\qquad", "    "), (r"\quad", "  "), (r"\!", ""), (r"\,", " "),
        (r"\left(", "("), (r"\right)", ")"), (r"\left|", "|"), (r"\right|", "|"),
        (r"^\circ", "°"), (r"\circ", "°"), (r"\%", "%"), (r"\blacktriangle", "▲"),
    ]
    for k, v in replacements:
        s = s.replace(k, v)
    # Clean remaining braces on simple sub/superscripts only in helper below
    s = s.replace(r"\{", "{").replace(r"\}", "}")
    return s


def add_math_runs(p, math_str, font_size=11.5, bold=False, color=NAVY_RGB, ascii_font="Times New Roman"):
    """Render converted math string with real Word subscripts and superscripts."""
    s = latex_to_unicode(math_str)
    # Tokenize _{...}, _x, ^{...}, ^x
    pattern = re.compile(r"(_\{[^{}]+\}|_[A-Za-z0-9]+|\^\{[^{}]+\}|\^[A-Za-z0-9]+)")
    pos = 0
    for m in pattern.finditer(s):
        if m.start() > pos:
            r = p.add_run(s[pos:m.start()])
            set_run_font(r, font_size=font_size, bold=bold, italic=False, color=color, ascii_font=ascii_font)
        tok = m.group(0)
        is_sub = tok.startswith("_")
        inner = tok[2:-1] if tok[1] == "{" else tok[1:]
        r = p.add_run(inner)
        set_run_font(r, font_size=font_size, bold=bold, italic=False, color=color, ascii_font=ascii_font)
        if is_sub:
            r.font.subscript = True
        else:
            r.font.superscript = True
        pos = m.end()
    if pos < len(s):
        r = p.add_run(s[pos:])
        set_run_font(r, font_size=font_size, bold=bold, italic=False, color=color, ascii_font=ascii_font)


def add_formatted_text(p, text, font_size=11.5, base_bold=False, base_color=BODY_RGB):
    """Parse inline **bold**, *italic*, `code`, and $math$ cleanly."""
    # Split by $$...$$ or $...$ first (non-greedy)
    parts = re.split(r"(\$\$[^$\n]+\$\$|\$[^$\n]+\$)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("$$") and part.endswith("$$") and len(part) >= 4:
            add_math_runs(p, part[2:-2], font_size=font_size, bold=base_bold, color=NAVY_RGB if base_color == BODY_RGB else base_color)
        elif part.startswith("$") and part.endswith("$") and len(part) >= 2:
            add_math_runs(p, part[1:-1], font_size=font_size, bold=base_bold, color=NAVY_RGB if base_color == BODY_RGB else base_color)
        else:
            # Handle **bold**, *italic*, `code`
            tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", part)
            for tok in tokens:
                if not tok:
                    continue
                if tok.startswith("**") and tok.endswith("**"):
                    # Recursively check for math inside bold? Usually plain bold
                    r = p.add_run(tok[2:-2])
                    set_run_font(r, font_size=font_size, bold=True, color=base_color)
                elif tok.startswith("*") and tok.endswith("*"):
                    r = p.add_run(tok[1:-1])
                    set_run_font(r, font_size=font_size, bold=base_bold, italic=True, color=base_color)
                elif tok.startswith("`") and tok.endswith("`"):
                    r = p.add_run(tok[1:-1])
                    set_run_font(r, font_size=font_size - 0.5, bold=base_bold, color=TEAL_RGB, ascii_font="Consolas")
                else:
                    r = p.add_run(tok)
                    set_run_font(r, font_size=font_size, bold=base_bold, color=base_color)


def clean_heading_text(text):
    return re.sub(r"\$([^$]+)\$", lambda m: latex_to_unicode(m.group(1)), text).strip()


def apply_syllabus_table_styling(doc):
    target_table = None
    for tbl in doc.tables:
        if len(tbl.rows) >= 10 and "週次" in tbl.rows[0].cells[0].text:
            target_table = tbl
            break
    if target_table is None:
        return
    for cell in target_table.rows[0].cells:
        tc_pr = cell._tc.get_or_add_tcPr()
        for child in list(tc_pr):
            if child.tag == qn("w:shd"):
                tc_pr.remove(child)
        set_cell_shading(cell, "1A365D")
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.color.rgb = WHITE_RGB
                r.bold = True
    for row in target_table.rows[1:]:
        row_text = " ".join(c.text for c in row.cells)
        if "【單元考試" in row_text or "單元考" in row_text:
            col_hex = "D1FAE5"
        elif "【期中考試週】" in row_text or "【期末考試週】" in row_text or "期中考" in row_text or "期末考" in row_text:
            col_hex = "FEE2E2"
        elif "國定假日" in row_text or "彈性調整放假" in row_text or "放假" in row_text:
            col_hex = "FFFAF0"
        else:
            col_hex = None
        for idx, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            for child in list(tc_pr):
                if child.tag == qn("w:shd"):
                    tc_pr.remove(child)
            set_cell_shading(cell, col_hex if col_hex else ("F7FAFC" if idx == 0 else "FFFFFF"))


def convert_md_to_docx(md_path, docx_path, header_text, page_break_before=None, syllabus_style=False):
    md_path = Path(md_path)
    base_dir = md_path.parent
    lines = md_path.read_text(encoding="utf-8").splitlines()

    doc = Document()

    # Page setup: A4, 2.0 cm margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.0)
        sec.right_margin = Cm(2.0)
        sec.different_first_page_header_footer = True

        # Header (subsequent pages)
        hdr = sec.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run(header_text)
        set_run_font(hr, font_size=8.5, color=SLATE_RGB)
        add_p_bottom_border(hp, color_hex=BORDER_HEX, sz="4")

        # Footer (subsequent pages)
        ftr = sec.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = fp.add_run("第 ")
        set_run_font(r1, font_size=8.5, color=SLATE_RGB)
        add_field(fp, "PAGE", font_size=8.5, color=SLATE_RGB)
        r2 = fp.add_run(" 頁 / 共 ")
        set_run_font(r2, font_size=8.5, color=SLATE_RGB)
        add_field(fp, "NUMPAGES", font_size=8.5, color=SLATE_RGB)
        r3 = fp.add_run(" 頁")
        set_run_font(r3, font_size=8.5, color=SLATE_RGB)

    # Normal style defaults
    normal = doc.styles["Normal"]
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(4)

    i = 0
    n = len(lines)
    first_h1_done = False

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip horizontal rules or HTML comments (e.g., AI-SKILL markers)
        if stripped == "---" or (stripped.startswith("<!--") and stripped.endswith("-->")):
            i += 1
            continue

        # Fenced Code Block (e.g., ```yaml ... ```)
        if stripped.startswith("```"):
            lang = stripped[3:].strip()
            code_lines = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # skip closing ```
            if lang:
                p_hdr = doc.add_paragraph()
                p_hdr.paragraph_format.left_indent = Cm(0.4)
                p_hdr.paragraph_format.right_indent = Cm(0.3)
                p_hdr.paragraph_format.space_before = Pt(4)
                p_hdr.paragraph_format.space_after = Pt(1)
                p_hdr.paragraph_format.keep_with_next = True
                add_callout_shading(p_hdr, fill_hex=NAVY_HEX, left_border_hex=TEAL_HEX)
                rh = p_hdr.add_run(f"AI Skill Protocol ({lang.upper()})")
                set_run_font(rh, font_size=9.5, bold=True, color=WHITE_RGB, ascii_font="Times New Roman", ea_font="標楷體")
            for idx_c, c_line in enumerate(code_lines):
                p_c = doc.add_paragraph()
                p_c.paragraph_format.left_indent = Cm(0.4)
                p_c.paragraph_format.right_indent = Cm(0.3)
                p_c.paragraph_format.line_spacing = 1.15
                p_c.paragraph_format.space_before = Pt(2 if idx_c == 0 else 0)
                p_c.paragraph_format.space_after = Pt(4 if idx_c == len(code_lines) - 1 else 0)
                add_callout_shading(p_c, fill_hex=BG_LIGHT_HEX, left_border_hex=NAVY_HEX)
                rc = p_c.add_run(c_line if c_line.strip() else " ")
                set_run_font(rc, font_size=9.0, color=NAVY_RGB, ascii_font="Consolas", ea_font="標楷體")
            continue

        # Blank line
        if not stripped:
            i += 1
            continue

        # Chapter Title H1 (# ...)
        if stripped.startswith("# "):
            title_txt = clean_heading_text(stripped[2:])
            if not first_h1_done:
                first_h1_done = True
                # Create a full-width Navy banner table
                tbl = doc.add_table(rows=1, cols=1)
                tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                tbl.autofit = False
                cell = tbl.cell(0, 0)
                cell.width = Cm(17.0)
                set_cell_shading(cell, NAVY_HEX)
                set_cell_margins(cell, top=180, bottom=180, left=220, right=220)
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(2)
                r = p.add_run(title_txt)
                set_run_font(r, font_size=18, bold=True, color=WHITE_RGB)
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            else:
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(16)
                p.paragraph_format.space_after = Pt(6)
                p.paragraph_format.keep_with_next = True
                if page_break_before and page_break_before in title_txt:
                    p.paragraph_format.page_break_before = True
                r = p.add_run(title_txt)
                set_run_font(r, font_size=16, bold=True, color=NAVY_RGB)
                add_p_bottom_border(p, color_hex=NAVY_HEX, sz="12")
            i += 1
            continue

        # H2 (## ...)
        if stripped.startswith("## "):
            h_txt = clean_heading_text(stripped[3:])
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            if page_break_before and page_break_before in h_txt:
                p.paragraph_format.page_break_before = True
            r = p.add_run(h_txt)
            set_run_font(r, font_size=14.5, bold=True, color=NAVY_RGB)
            add_p_bottom_border(p, color_hex=NAVY_HEX, sz="10")
            i += 1
            continue

        # H3 (### ...)
        if stripped.startswith("### "):
            h_txt = clean_heading_text(stripped[4:])
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            if page_break_before and page_break_before in h_txt:
                p.paragraph_format.page_break_before = True
            r = p.add_run(h_txt)
            set_run_font(r, font_size=12.5, bold=True, color=TEAL_RGB)
            i += 1
            continue

        # H4 (#### ...)
        if stripped.startswith("#### "):
            h_txt = clean_heading_text(stripped[5:])
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(7)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            if page_break_before and page_break_before in h_txt:
                p.paragraph_format.page_break_before = True
            r = p.add_run(h_txt)
            set_run_font(r, font_size=11.5, bold=True, color=NAVY_RGB)
            i += 1
            continue

        # Display Math Block $$ ... $$
        if stripped.startswith("$$"):
            math_lines = []
            if stripped.endswith("$$") and len(stripped) > 4:
                math_lines.append(stripped[2:-2])
            else:
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    math_lines.append(lines[i].strip())
                    i += 1
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            add_math_runs(p, " ".join(math_lines), font_size=11, bold=False, color=NAVY_RGB)
            i += 1
            continue

        # Image: ![caption](rel_path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", stripped)
        if m_img:
            cap, rel_p = m_img.group(1), m_img.group(2)
            img_file = (base_dir / rel_p).resolve()
            if img_file.exists():
                p_img = doc.add_paragraph()
                p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p_img.paragraph_format.space_before = Pt(6)
                p_img.paragraph_format.space_after = Pt(3)
                p_img.paragraph_format.keep_with_next = True
                run_img = p_img.add_run()
                run_img.add_picture(str(img_file), width=Inches(6.2))
                if cap:
                    p_cap = doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p_cap.paragraph_format.space_after = Pt(8)
                    rc = p_cap.add_run(cap)
                    set_run_font(rc, font_size=10.0, bold=True, color=SLATE_RGB)
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
            rows_data = []
            for row_line in tbl_lines[2:]:
                cols = [c.strip() for c in row_line.strip("|").split("|")]
                while len(cols) < len(headers):
                    cols.append("")
                rows_data.append(cols[:len(headers)])

            tbl = doc.add_table(rows=1 + len(rows_data), cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            set_table_borders(tbl)

            # Header row
            hdr_row = tbl.rows[0]
            trPr = hdr_row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:tblHeader"))
            trPr.append(OxmlElement("w:cantSplit"))
            for c_idx, h_txt in enumerate(headers):
                cell = hdr_row.cells[c_idx]
                set_cell_shading(cell, NAVY_HEX)
                set_cell_margins(cell, top=90, bottom=90, left=100, right=100)
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                cp = cell.paragraphs[0]
                cp.paragraph_format.space_after = Pt(0)
                add_formatted_text(cp, h_txt, font_size=10.0, base_bold=True, base_color=WHITE_RGB)

            # Body rows
            for r_idx, r_data in enumerate(rows_data):
                row = tbl.rows[r_idx + 1]
                r_trPr = row._tr.get_or_add_trPr()
                r_trPr.append(OxmlElement("w:cantSplit"))
                bg = BG_LIGHT_HEX if r_idx % 2 == 1 else "FFFFFF"
                for c_idx, val in enumerate(r_data):
                    cell = row.cells[c_idx]
                    if bg != "FFFFFF":
                        set_cell_shading(cell, bg)
                    set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    cp = cell.paragraphs[0]
                    cp.paragraph_format.space_after = Pt(0)
                    cp.paragraph_format.line_spacing = 1.15
                    add_formatted_text(cp, val, font_size=9.5, base_color=BODY_RGB)

            doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # Blockquote Callout Box (> ...)
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                content = re.sub(r"^>\s?", "", lines[i].strip())
                bq_lines.append(content)
                i += 1
            joined = "\n".join(bq_lines)
            if any(k in joined for k in ["勘誤", "提醒", "注意"]):
                fill_h, bdr_h = BG_AMBER_HEX, AMBER_HEX
            elif any(k in joined for k in ["醫工", "啟示", "臨床"]):
                fill_h, bdr_h = BG_TEAL_HEX, TEAL_HEX
            else:
                fill_h, bdr_h = BG_LIGHT_HEX, NAVY_HEX

            for idx_b, b_line in enumerate(bq_lines):
                if not b_line.strip():
                    continue
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.4)
                p.paragraph_format.right_indent = Cm(0.3)
                p.paragraph_format.space_before = Pt(3 if idx_b == 0 else 1)
                p.paragraph_format.space_after = Pt(3 if idx_b == len(bq_lines) - 1 else 1)
                add_callout_shading(p, fill_hex=fill_h, left_border_hex=bdr_h)
                add_formatted_text(p, b_line, font_size=9.8, base_color=BODY_RGB)
            continue

        # Bullet List (- ... or * ... or - [ ] ...)
        m_ul = re.match(r"^(\s*)[-\*]\s+(.*)$", line)
        if m_ul:
            indent_lvl = len(m_ul.group(1)) // 2
            item_txt = m_ul.group(2).strip()
            is_task = False
            if item_txt.startswith("[ ] "):
                is_task = True
                item_txt = item_txt[4:].strip()
            elif item_txt.startswith("[x] ") or item_txt.startswith("[X] "):
                is_task = True
                item_txt = item_txt[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6 + indent_lvl * 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_after = Pt(3)
            bullet_char = "☐  " if is_task else ("▪  " if indent_lvl > 0 else "•  ")
            rb = p.add_run(bullet_char)
            set_run_font(rb, font_size=10.5, bold=True, color=NAVY_RGB if is_task else TEAL_RGB)
            add_formatted_text(p, item_txt, font_size=11.2, base_color=BODY_RGB)
            i += 1
            continue

        # Numbered List (1. ...)
        m_ol = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if m_ol:
            indent_lvl = len(m_ol.group(1)) // 3
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.65 + indent_lvl * 0.5)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_after = Pt(3)
            rn = p.add_run(f"{m_ol.group(2)}. ")
            set_run_font(rn, font_size=11.2, bold=True, color=NAVY_RGB)
            add_formatted_text(p, m_ol.group(3).strip(), font_size=11.2, base_color=BODY_RGB)
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        add_formatted_text(p, stripped, font_size=11.5, base_color=BODY_RGB)
        i += 1

    if syllabus_style:
        apply_syllabus_table_styling(doc)

    doc.save(str(docx_path))
    print(f"DOCX generated successfully: {docx_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert Markdown to academic DOCX (標楷體 + Times New Roman).")
    parser.add_argument("--input", required=True, help="Input Markdown file.")
    parser.add_argument("--output", required=True, help="Output DOCX file.")
    parser.add_argument("--header", default="大學專業課程講義", help="Running header text.")
    parser.add_argument("--page-break-before", default=None, help="Insert page break before heading containing text.")
    parser.add_argument("--syllabus-style", action="store_true", help="Apply academic-syllabus-designer colors to schedule table.")
    args = parser.parse_args()
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    convert_md_to_docx(args.input, args.output, args.header, args.page_break_before, args.syllabus_style)
