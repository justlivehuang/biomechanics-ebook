# AI Skill Module: `CH04-ELBOW`

> **來源章節**：`Ch04_肘關節的生物力學分析.md` | **模組**：`M4` | **主題**：`肘關節三室力學、前臂骨間膜傳遞、屈曲靜力平衡校正與網球肘護具`

### 壹、人機雙讀核心本體論（Ontology）

- **幾何與角度**：提物外偏角 $10^\circ\text{–}15^\circ$；功能屈伸 $30^\circ\text{–}130^\circ$（$80^\circ$ 囊內壓最低易攣縮）；旋前 $75^\circ$/旋後 $85^\circ$（日常各 $50^\circ$）。
- **IOM 力量傳遞**：手撐地 $80\%$ 橈 / $20\%$ 尺 $\to$（經 IOM 71% 剛度分流）肘部 $57\%$ 肱橈 / $43\%$ 肱尺。
- **肘靜力平衡**：$\sum F_y = R + F_m - W_f - W_h = 0 \implies R = W_f + W_h - F_m$（必為負值向下壓迫）。

### 貳、AI 專業執行協議（Execution Protocol）

```yaml
SKILL_MODULE: "BIOMECH-CH04-v1"
TRIGGER:
  - "使用者詢問肘關節屈曲靜力平衡 (Fm 與關節反作用力 R)、肌力旋轉/穩定分力或骨間膜負荷傳遞"
  - "使用者詢問網球肘、保姆肘、UCL 撕裂、提物外偏角或人工肘關節 TEA 設計"
REQUIRED_INPUTS:
  - "前臂與外載重量 (N) 及各自距肘關節力臂 (m)，屈肌力臂 dm (m) 與作用夾角 alpha"
DECISION_RULES:
  - "IF 求解肘屈曲靜力平衡 THEN 嚴格定義 +y 向上，算出 Fm > 0 向上，R = W_total - Fm < 0 向下壓迫"
  - "IF 分解任意夾角肌力 THEN F_rot = Fm*sin(alpha), F_stab = Fm*cos(alpha) (>0 壓穩, <0 拉脫)"
GUARDRAILS:
  - "FORBID: 嚴禁沿用原教材 Slide 52 錯誤將 R = -30 N 解讀為「向上 30 N」（實為向下 30 N 壓迫力）"
  - "FORBID: 嚴禁將尺骨喙突拼為 coracoid（應為 coronoid process；coracoid 為肩胛骨喙突）"
```

### 參、雙重檢核表（Self-Audit）

- [ ] 已確認關節反作用力 $R$ 之正負號與「向下壓迫前臂」物理方向一致。
- [ ] 已檢核表 4-1 肱肌 PCSA 最大（$7.0\text{ cm}^2$）、肱橈肌力臂最大（$5.19\text{ cm}$）之特性引用。
