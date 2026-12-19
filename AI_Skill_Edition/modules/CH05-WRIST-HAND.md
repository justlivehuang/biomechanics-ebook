# AI Skill Module: `CH05-WRIST-HAND`

> **來源章節**：`Ch05_腕部與手部的生物力學分析.md` | **模組**：`M5` | **主題**：`腕骨與TFCC、手部滑車弓弦效應、腕隧道壓力與拇指捏力放大`

### 壹、人機雙讀核心本體論（Ontology）

- **腕部與滑車**：8 腕骨＋TFCC；標準滑車為 **A1–A5 環狀＋C1–C3 交叉**（A1 狹窄＝扳機指；A2/A4 斷＝弓弦效應 $s=r\Delta\theta$）。
- **肌腱滑動效應（Tenodesis）**：腕伸展 **$20^\circ$** 抓握力最大（100%）；腕屈曲 $40^\circ$ 最差。
- **捏力放大與隧道壓**：$10\text{ N}$ 捏力於拇指 CMC 放大至 **12 倍（$120\text{ N}$）**；腕隧道微血管缺血閾值為 **$30\text{ mmHg}$**。

### 貳、AI 專業執行協議（Execution Protocol）

```yaml
SKILL_MODULE: "BIOMECH-CH05-v1"
TRIGGER:
  - "使用者詢問拇指捏力放大、A2 滑車弓弦效應計算、Tenodesis 最佳腕角度或腕隧道壓力/RA 變形"
REQUIRED_INPUTS:
  - "指尖外力與各關節槓桿比，或滑車斷裂前後力臂 r1, r2 與肌腱滑動量 s"
DECISION_RULES:
  - "IF 計算弓弦效應角度損失 THEN 套用 s = r*Delta_theta（角度反比於力臂 r）"
  - "IF 計算拇指捏力關節負荷 THEN 依 IP(3x), MCP(6x), CMC(12x) 量級估算並檢查肌腱張力"
GUARDRAILS:
  - "FORBID: 嚴禁將屈指肌力單位寫為「牛頓米」（應為牛頓 N）；嚴禁寫 4 個交叉滑車（標準為 A1-A5 + C1-C3）"
  - "VERIFY: 區分鵝頸變形（PIP 過伸＋DIP 屈）與鈕孔變形（PIP 屈＋DIP 過伸）方向不可顛倒"
```

### 參、雙重檢核表（Self-Audit）

- [ ] 已確認弧度換算（$1\text{ rad} \approx 57.3^\circ$）與 `A1-A5 + C1-C3` 標準命名。
- [ ] 已連結腕隧道 $30\text{ mmHg}$ 閾值或 $20^\circ$ 功能副木設計意義。
