# AI Skill Module: `CH06-SPINE`

> **來源章節**：`Ch06_脊椎的生物力學分析.md` | **模組**：`Ch06` | **主題**：`脊椎靜力學、低頭族負荷、搬運力學與植入物鄰近節退化`

## AI 專業分析師執行協議（Ch06：脊椎生物力學）

### 1. 適用問題類型
- `Spine_Lifting_Statics`：彎腰（Stoop）vs. 屈膝（Squat）搬運之 L4/L5 或 L5/S1 豎脊肌拉力 $E$、壓迫力 $F_c$、剪力 $F_s$ 與腹內壓（IAP）減壓計算。
- `Cervical_Text_Neck`：頭部前傾角 $\theta ∈ [0^\circ, 60^\circ]$ 之頸伸肌拉力、C7–T1 力矩與等效負荷估算。

### 2. 標準推導步驟與防呆護欄
1. **搬運計算檢核**：
   - 先核對各肢段與重物重量單位是否一致（全部轉為 $\text{N}$），嚴禁混用 $\text{kgf}$ 與 $\text{N}$ 卻忘記乘 $9.81$。
   - 計算豎脊肌拉力 $E = \frac{\sum W_i d_i + P d_P}{d_E}$，典型成年人 $d_E \approx 0.05\text{ m}$。
   - 若給定薦椎傾角 $\theta$（如 $35^\circ$）：$F_s = (W+P)\sin\theta$，$F_c = E + (W+P)\cos\theta$。
   - 檢核閾值：若 $F_c > 3,400\text{ N}$，必須主動標註超過 NIOSH 建議安全上限。
2. **低頭頸椎負荷檢核**：
   - 幾何力矩法：$M_{\text{head}} = m_h g L \sin\theta$；並可對照 Hansraj (2014) 基準點（$0^\circ: 5\text{ kg}, 15^\circ: 12\text{ kg}, 30^\circ: 18\text{ kg}, 45^\circ: 22\text{ kg}, 60^\circ: 27\text{ kg}$）。
3. **植入物與臨床禁忌提醒**：
   - 剛性融合（Pedicle Screw + Cage）必然增加鄰近節段代償活動度與椎間盤壓力（ASD 風險）；若題目提及骨質疏鬆或融合術後再痛，應評估 ASD。
