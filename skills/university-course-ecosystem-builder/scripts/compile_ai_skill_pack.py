# -*- coding: utf-8 -*-
"""
compile_ai_skill_pack.py
Scan <!-- AI-SKILL:START id="..." module="..." topic="..." --> ... <!-- AI-SKILL:END -->
blocks in <course-dir>/<src-subdir>/Ch*.md and compile a pure, low-token AI Skill package
into <course-dir>/<out-subdir>/.
"""
import argparse
import json
import re
from pathlib import Path

START_RE = re.compile(r"<!--\s*AI-SKILL:START\s+([^>]+?)-->")
END_RE = re.compile(r"<!--\s*AI-SKILL:END\s*-->")
BLOCK_RE = re.compile(
    r"<!--\s*AI-SKILL:START\s+([^>]+?)-->\s*(.*?)\s*<!--\s*AI-SKILL:END\s*-->",
    re.DOTALL,
)


def parse_attrs(attr_str: str) -> dict:
    return dict(re.findall(r'(\w+)="([^"]*)"', attr_str))


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile dual-read AI-SKILL blocks into 007.AI雙讀技能包.")
    parser.add_argument("--course-dir", required=True, help="Root directory of the course workspace.")
    parser.add_argument("--skill-name", default="course-ai-analyst", help="YAML skill name in generated SKILL.md.")
    parser.add_argument("--course-title", default="大學專業課程", help="Human-readable course title.")
    parser.add_argument("--src-subdir", default="002.整理後的教材", help="Source Markdown folder.")
    parser.add_argument("--out-subdir", default="007.學科AI助教技能包_學生解題用", help="Output AI Skill package folder.")
    args = parser.parse_args()

    base_dir = Path(args.course_dir)
    src_dir = base_dir / args.src_subdir
    out_dir = base_dir / args.out_subdir
    mod_dir = out_dir / "modules"
    schema_dir = out_dir / "schemas"

    out_dir.mkdir(parents=True, exist_ok=True)
    mod_dir.mkdir(parents=True, exist_ok=True)
    schema_dir.mkdir(parents=True, exist_ok=True)

    md_files = sorted(src_dir.glob("Ch*.md"))
    if not md_files:
        raise FileNotFoundError(f"No Ch*.md files found in {src_dir}")

    blocks = []
    total_source_chars = 0

    for md in md_files:
        text = md.read_text(encoding="utf-8")
        total_source_chars += len(text)
        starts = START_RE.findall(text)
        ends = END_RE.findall(text)
        if len(starts) != len(ends):
            raise ValueError(f"Unbalanced AI-SKILL markers in {md.name}: {len(starts)} START vs {len(ends)} END")
        for m in BLOCK_RE.finditer(text):
            attrs = parse_attrs(m.group(1))
            for req in ("id", "module", "topic"):
                if req not in attrs:
                    raise ValueError(f"Missing required attribute '{req}' in {md.name}")
            blocks.append({
                "source_file": md.name,
                "id": attrs["id"],
                "module": attrs["module"],
                "topic": attrs["topic"],
                "body": m.group(2).strip(),
            })

    if not blocks:
        raise ValueError(f"No <!-- AI-SKILL:START ... --> blocks found across {len(md_files)} chapter files.")

    # 1. Write individual module files
    for b in blocks:
        mod_file = mod_dir / f"{b['id']}.md"
        mod_content = (
            f"# AI Skill Module: `{b['id']}`\n\n"
            f"> **來源章節**：`{b['source_file']}` | **模組**：`{b['module']}` | **主題**：`{b['topic']}`\n\n"
            f"{b['body']}\n"
        )
        mod_file.write_text(mod_content, encoding="utf-8")

    # 2. Write Master SKILL.md
    master_lines = [
        "---",
        f"name: {args.skill_name}",
        "description: >-",
        f"  《{args.course_title}》人機雙讀純淨 AI 技能包。由單一真實來源教材抽離執行協議、反模式護欄、",
        "  計算與推導規範及結構化輸出綱要編譯而成，供教師教學與學生作業自我檢核掛載使用。",
        "---",
        "",
        f"# 《{args.course_title}》AI 專業分析師技能包",
        "",
        f"> 本技能包由單一真實來源教材（`{args.src_subdir}/Ch*.md`）自動抽離 `AI-SKILL` 區塊編譯而成，已剔除敘事與圖片以極大化 AI 計算與推導精準度。",
        "",
        "## 模組索引",
        "",
        "| Skill ID | 模組 | 主題 | 獨立子檔 |",
        "| :--- | :---: | :--- | :--- |",
    ]
    for b in blocks:
        master_lines.append(f"| `{b['id']}` | `{b['module']}` | `{b['topic']}` | `modules/{b['id']}.md` |")

    master_lines.append("")
    for b in blocks:
        master_lines.append("---")
        master_lines.append(f"\n<!-- MODULE: {b['id']} | TOPIC: {b['topic']} -->")
        master_lines.append(f"## [{b['id']}]（來源：`{b['source_file']}`）\n")
        master_lines.append(b["body"])
        master_lines.append("")

    master_text = "\n".join(master_lines)
    (out_dir / "SKILL.md").write_text(master_text, encoding="utf-8")

    # 3. Export generic JSON Schema
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": f"{args.course_title} Dual-Read Structured Analysis Output Schema",
        "version": "1.0",
        "type": "object",
        "required": [
            "module_id",
            "problem_type",
            "assumptions_and_system",
            "equations_and_steps",
            "numerical_results",
            "domain_insight",
            "self_audit_passed",
        ],
        "properties": {
            "module_id": {"type": "string"},
            "problem_type": {"type": "string"},
            "assumptions_and_system": {"type": "string"},
            "equations_and_steps": {"type": "string"},
            "numerical_results": {"type": "object"},
            "domain_insight": {"type": "string"},
            "self_audit_passed": {"type": "boolean"},
        },
    }
    (schema_dir / "analysis_schema.json").write_text(
        json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 4. Write README.md
    ratio = (1 - len(master_text) / max(total_source_chars, 1)) * 100
    readme = (
        f"# 《{args.course_title}》純淨 AI 雙讀技能包（`{args.out_subdir}`）\n\n"
        f"- **已收錄章節模組數**：`{len(blocks)}` 組\n"
        f"- **原稿總字元數**：`{total_source_chars:,}` 字元\n"
        f"- **純淨 AI Skill 總字元數**：`{len(master_text):,}` 字元（精簡 **`{ratio:.1f}%`**）\n\n"
        "## 使用方式\n"
        "1. **整包掛載**：將 `SKILL.md` 載入 Antigravity、Gemini Gems、Claude Projects 或 Custom GPTs，AI 即化身「嚴謹專業助教／分析師」。\n"
        "2. **分章輕量載入**：依作業或專題需求載入 `modules/` 內對應單章模組。\n"
        "3. **結構化輸出**：搭配 `schemas/analysis_schema.json` 要求 AI 輸出標準 JSON 檢核結果。\n"
    )
    (out_dir / "README.md").write_text(readme, encoding="utf-8")
    print(f"Compiled {len(blocks)} AI-SKILL module(s) to {out_dir} (compression: {ratio:.1f}%)")


if __name__ == "__main__":
    main()
