---
name: university-course-ecosystem-builder
description: >-
  大學專業課程「一源多出」全套教材生態系建置總流程技能（從 001.原教材 盤點診斷與總計畫書 → 002 主教材 Markdown/標楷體 DOCX/雙引擎 300 DPI 重繪圖 → 003 18 週學院風課程大綱 → 004 16:9 教學簡報/離線互動 HTML/教學分鏡與 A4 學習單 → 005 創課 TronClass 零 LaTeX 題庫與匯入 Excel/計算題庫詳解 → 006 專業實作指引與評分規準 → 007 純淨 AI 雙讀技能包）。當使用者要為一整門大學課程重新編修原教材、重新製圖並建立全套教學與評量檔案時使用。
---

# 大學專業課程全套教材生態系建置工作流（University Course Ecosystem Builder）

## Overview

本 Skill 將大學專業課程的備課與教材重建標準化為「**單一真實來源（Single Source of Truth）＋ 一源多出 ＋ 里程碑 1 先導樣板驗證**」的端對端作業程序（SOP）。適用於把現有粗糙簡報或講義（`001.原教材`）升級為包含主教材、重繪圖庫、18 週課程大綱、簡報、離線互動網頁、創課題庫、計算詳解、實作指引與人機雙讀 AI 技能包的完整課程生態系（`002`–`007`）。

詳細目錄結構、9 段式章節範本與雙讀格式規範請參閱 [references/folder_and_milestone_blueprint.md](references/folder_and_milestone_blueprint.md)。

---

## 相依協作技能（Dependencies & Division of Labor）

本 Skill 擔任總指揮，各產出環節並用下列既有技能的規範與工具：
- **`academic-syllabus-designer`**：`003.課程大綱\` 18 週教學進度表色彩標準（`#1A365D` 表頭、`#D1FAE5` 單元考、`#FEE2E2` 期中/期末考、`#FFFAF0` 放假/彈性週）。
- **`theory-courseware-producer`**：`004` 簡報/互動網頁/分鏡腳本規範，以及 `scripts/courseware_cli.py`（`verify-pptx`、`verify-html`、`verify-markdown`）。
- **`tronclass-exam-generator`**：`005` 創課平台（TronClass）零 `$`、零 `\` 題庫格式與 Excel 欄位規範。
- **`dual-read-standard-ebook-producer`**：`<!-- AI-SKILL:START/END -->` 標記與方案 B（嚴謹學術雙讀）之人機分離編譯概念。

---

## 內建通用腳本（`scripts/`）

所有腳本皆與特定科目無關，透過 CLI 參數即可套用於任何大學課程：

1. **`scripts/md_to_docx_academic.py`**：Markdown → 傳統學術講義風 `.docx`（中文 `標楷體`＋英文數字 `Times New Roman`、自動轉換 LaTeX 數學式為 Unicode、支援 `--page-break-before` 與 `--syllabus-style`）。
2. **`scripts/md_quiz_to_tronclass_xlsx.py`**：創課零 LaTeX Markdown 題庫 → 創課批次匯入 `.xlsx`（自動偵測是非/單選/複選題型並自動將 `O→A`、`X→B`）。
3. **`scripts/compile_ai_skill_pack.py`**：掃描 `002\Ch*.md` 之 `AI-SKILL` 區塊，編譯純淨 `007.<科目>AI助教技能包_學生解題用\`。
4. **`scripts/qa_verify_course_chapter.py`**：一鍵檢核單章所有 `.docx`、課程大綱著色、創課 `.md`/`.xlsx` 與資料夾零暫存檔殘留。

---

## 六階段標準作業程序（Phase 0–Phase 6）

### Phase 0：盤點診斷、核定規格與建立資料夾
1. **完整盤點 `001.原教材\`**：抽取所有 `.ppt`/`.pptx`/`.pdf` 頁數、圖號、表格與圖片清單，記錄科學／公式／翻譯／圖表錯誤。
2. **先輸出總計畫書，暫不全面動工**：於 `002.整理後的教材\00_<課程>教材編修與製圖總計畫書.md` 列出診斷結果、各章補充與重繪規劃、全課程 `002`–`007` 藍圖，以及**里程碑 1（第 1 章全套先導樣板驗證）→ 里程碑 2–5** 之推進表。
3. **與老師對齊四大決策**：
   - 學生對象與深淺定位（例如：大學部醫工系／護理／資工等）。
   - `.docx` 排版規格（預設：中文 **標楷體**、英文數字 **Times New Roman**、A4 邊界 `2.0 cm`）。
   - 重繪圖策略（精選整併＋關鍵補圖）。
   - 雙讀模式（預設：**方案 B 嚴謹學術雙讀版**，維持教科書語氣，不加輕小說與小劇場）。
4. **建立空資料夾骨架**：一次建立 `002.整理後的教材/images/`、`003.課程大綱/`、`004.教學簡報與互動教材/`、`005.考題庫與習題解答/`、`006.<專業>實作指引/`、`007.<科目>AI助教技能包_學生解題用/`。

### Phase 1（里程碑 1 核心）：Ch01 主教材與 300 DPI 雙引擎製圖
1. 依「9 段式教科書結構」撰寫 `002.整理後的教材\Ch01_<章名>.md`，納入領域經典與在地大師脈絡（可透過 `search_web` 查證學者經歷），並加入方案 B `<!-- AI-SKILL:START id="CH01-..." module="M1-..." topic="..." -->` 區塊。
2. **雙引擎製圖**：
   - 曲線／FBD／向量／流程圖用 **引擎 A（Python Matplotlib 300 DPI）**。
   - 解剖／器官／臨床示意圖用 **引擎 B（`image-generator` 生成無字底圖 ＋ Python 精準疊加標註）**。
3. **強制目視品保**：每張產出的 `images/ch01/fig01_*.png` 都必須用 `read_file` 開圖檢查，確認無文字重疊、無裁切、無方框亂碼。

### Phase 2：轉出主教材 `.docx` 與 `003` 18 週課程大綱
1. 執行 `scripts/md_to_docx_academic.py` 將 `Ch01_<章名>.md` 轉為 `Ch01_<章名>.docx`：
   ```powershell
   python "<SKILL_DIR>\scripts\md_to_docx_academic.py" --input "<COURSE>\002.整理後的教材\Ch01_<章名>.md" --output "<COURSE>\002.整理後的教材\Ch01_<章名>.docx" --header "<學期> <課程>"
   ```
2. 撰寫 `003.課程大綱\<學期>_<課程>_課程大綱.md`（涵蓋基本資訊、雙語目標、書目與版權聲明、18 週進度表、成績評量表），並加上 `--syllabus-style` 轉出學院風著色 `.docx`。

### Phase 3：`004` 教學簡報、離線互動網頁與教學分鏡學習單
1. **16:9 教學簡報 `.pptx`**：每頁嵌入重繪高清圖並寫滿口語 `notes`（Speaker Notes），執行 `courseware_cli.py verify-pptx` 驗證。
2. **離線單檔互動 HTML**：含側邊導覽、進度條、一鍵列印 `@media print`、自繪 `<svg>` 及針對該章節的互動計算模擬器，執行 `courseware_cli.py verify-html` 驗證 0 外部 CDN、無缺漏 JS 函式。
3. **教學分鏡腳本與 A4 學習單**：對齊 PPTX 頁碼與授課時間軸，附錄 1 頁式可單獨影印之 A4 學習單，並以 `--page-break-before "附錄"` 轉出 `.docx`。

### Phase 4：`005` 創課隨堂小考與定量計算題庫詳解
1. 撰寫 `Ch01_<章名>_創課隨堂小考題庫.md`（建議 25 題：是非 5＋單選 15＋複選 5，全卷零 `$` 零 `\`），執行 `courseware_cli.py verify-markdown --mode quiz --expected-questions 25`。
2. 執行 `scripts/md_quiz_to_tronclass_xlsx.py` 轉出 `Ch01_<章名>_創課匯入題庫.xlsx`。
3. 撰寫 `Ch01_<章名>_計算題庫與詳解.md`（涵蓋自檢題完整推導與進階工程計算），並用 `md_to_docx_academic.py` 轉出 `.docx`。

### Phase 5：`006` 實作指引與 `007` AI 雙讀技能包編譯
1. 撰寫 `006.<專業>實作指引\Ch01_<章名>\Ch01_實作指引_<主題>.md`（低門檻實驗器材、SOP、空白紀錄表、100 分制 Rubric）並轉為 `.docx`。
2. 執行 `scripts/compile_ai_skill_pack.py` 編譯 `007.<科目>AI助教技能包_學生解題用\`。

### Phase 6：全套品保與驗收推進
1. 執行一鍵品保檢查：
   ```powershell
   python "<SKILL_DIR>\scripts\qa_verify_course_chapter.py" --course-dir "<COURSE>" --chapter Ch01 --expected-quiz 25
   ```
2. 確認全部 `PASS` 後回報老師驗收**里程碑 1（第 1 章全套先導樣板）**。
3. 老師驗收風格無誤後，依同樣標準節奏推進 **里程碑 2–5（Ch02–末章）**。

---

## 實戰避坑指南（Lessons Learned）

1. **Matplotlib 中文字型缺字（豆腐塊）**：`Microsoft JhengHei` 缺乏部分 Unicode 數學符號（如 `₁`, `ₓ`, `−`, `⇒`, `≈`），圖表內改用 ASCII `-`、`~` 或 `$...$` mathtext 搭配 `r"..."` raw string，並一律開圖目視確認。
2. **Word 開啟檔案鎖定**：若目標 `.docx` 正被 Word 開啟而無法覆寫，應提示老師關閉 Word 後重寫覆蓋，**避免長期留下 `_雙讀版.docx` 等重複檔**。
3. **標題與學習單底線避坑**：在 Markdown 標題（`#`～`####`）中若含 `$...$`，務必透過 `md_to_docx_academic.py` 轉為 Unicode；學習單空白線請用全形底線 `＿＿＿＿`，勿使用 `\underline{\hspace{...}}` 或 `\_\_\_\_`，以免殘留反斜線。
4. **創課題庫嚴格零 `$` 零 `\`**：連檔案開頭說明文字都不可寫成 `` `$` ``，須寫為「美元符號」，否則 `verify-markdown --mode quiz` 會判失敗。
5. **Windows PowerShell 5.1 指令規範**：勿用 `&&` 或單行雙引號內含 `$` 的 Python `-c` 指令；行內驗證腳本請用 `@' ... '@ | python -`。
6. **保持課程資料夾純淨**：所有建置用 `.py`、`slides.json`、`verify_*.json` 只放在 `scratch/`，絕不寫入 `002`–`007`。
