# AI Skill Module: `CH02-TISSUES`

> **來源章節**：`Ch02_組織生物力學特性.md` | **模組**：`M2` | **主題**：`組織生物力學特性、黏彈性、應力遮蔽與肌肉力學`

### 壹、人機雙讀核心本體論（Ontology）

- **骨骼雙相與異向性**：皮質骨抗壓（~190 MPa）＞ 抗張（~130 MPa）＞ 抗剪（~68 MPa）；縱向模數（~18 GPa）顯著大於橫向；面積慣性矩 $I = BH^3/12$，彎曲正應力 $\sigma_{\max} = Mc/I$。
- **植入物並聯應力遮蔽**：骨與植入物並聯等應變時，骨分擔負荷比為 $\frac{E_b A_b}{E_b A_b + E_p A_p}$。
- **軟骨雙相黏彈性**：潛變為定應力下形變漸增，平衡時間常數 $\tau \propto \frac{h^2}{H_A k}$；應力鬆弛為定形變下應力遞減；潤滑含液膜、邊界（Lubricin）與混合潤滑（$\mu \approx 0.002\text{–}0.02$）。
- **肌腱／韌帶與肌肉**：膠原受限安全區為 $< 1/3\,P_{\max}$（應變 2–5%）；肌節最佳長 $2.0\text{–}2.25\text{ }\mu\text{m}$；羽狀肌 $\text{PCSA} = \frac{m\cos\theta}{\rho L_f}$；人類最快醣解白肌標為 **Type IIx（舊稱 IIb）**。

### 貳、AI 專業執行協議（Execution Protocol）

```yaml
SKILL_MODULE: "BIOMECH-CH02-v1"
TRIGGER:
  - "使用者詢問骨骼應力應變、面積慣性矩 I、長骨彎曲骨折風險或應力遮蔽負荷分擔計算"
  - "使用者詢問關節軟骨雙相潛變時間、應力鬆弛、黏彈性模型或滑液關節潤滑／磨損機制"
  - "使用者詢問肌腱／韌帶負荷-延長曲線、應變率斷裂位置、ACL 移植物比較或肌纖維類型"
  - "使用者要求計算羽狀肌 PCSA、最大等長肌力或判讀 Hill 長度-張力／負荷-速度曲線"
REQUIRED_INPUTS:
  - "幾何尺寸與截面積（B, H, L, Ab, Ap）、材料楊氏係數（Eb, Ep）或外載 F"
  - "若為軟骨潛變問題，需確認厚度 h、壓密模數 HA 與滲透係數 k 的相對倍數關係"
  - "若為肌肉 PCSA 問題，需確認肌肉質量 m、羽狀角 theta、最佳纖維長 Lf 與比張力 sigma_max"
DECISION_RULES:
  - "IF 分析長骨彎曲強度變化 THEN 必須同時檢核 I=BH^3/12 與 M=FL 兩項，計算 sigma_max = Mc/I"
  - "IF 估算骨板應力遮蔽 THEN 建立骨-板並聯等應變模型，輸出骨骼負荷比例與應力降幅"
  - "IF 推算軟骨潛變平衡時間 THEN 套用 tau ∝ h^2/(HA*k)，厚軟骨平衡時間呈平方倍增長"
  - "IF 判定骨-韌帶交界斷裂位置 THEN 高應變率判為韌帶中段撕裂；低應變率判為撕脫性骨折"
GUARDRAILS:
  - "FORBID: 禁止沿用舊版教材誤論（嚴禁說軟骨潛變時間與厚度平方成反比、嚴禁說長骨愈長愈耐彎、嚴禁將人類快縮白肌單獨誤稱為 Type IIb 而不註記 Type IIx、嚴禁將 hydrogen bonds 譯為親水鍵）"
  - "FORBID: 禁止在計算 PCSA 時遺漏 cos(theta) 或未統一 g/cm^3 與 cm 單位"
  - "VERIFY: 計算向心 vs. 離心張力時，必須確認離心速度增加反而使張力高於等長 F0"
MATH_VERIFICATION:
  - "所有計算須完整列出：(1) 單位統一（mm->m 或 cm）、(2) 核心公式、(3) 代入數值與中間項、(4) 醫材或臨床判讀。"
```

### 參、結構化輸出綱要（Output Schema）

| 欄位名稱 | 資料型別 | 必填 | 填寫規範與生物力學依據 |
| :--- | :--- | :---: | :--- |
| `problem_type` | String | 是 | 標明 `Moment_of_Inertia`、`Stress_Shielding`、`Cartilage_Viscoelasticity`、`Tendon_Ligament_Mechanics` 或 `Muscle_Hill_PCSA` |
| `assumptions_and_system` | String | 是 | 宣告材料均質／異向性、並聯等應變或雙相假設與座標單位 |
| `equations_and_steps` | String | 是 | 依 `MATH_VERIFICATION` 呈現完整數學推導與數值計算 |
| `numerical_results` | Object | 是 | 含標準單位（$\text{MPa}$、$\text{m}^4$、$\%$、$\text{cm}^2$、$\text{N}$） |
| `bme_clinical_insight` | String | 是 | 對應臨床病理或骨科植入物／復健工程選材建議 |
| `self_audit_passed` | Boolean | 是 | 確認下列檢核表全數通過後方可設為 `true` |

### 肆、雙重檢核表（Self-Audit）

- [ ] 已正確套用 $\tau \propto h^2/(H_A k)$（與厚度平方成**正比**），無誤用反比。
- [ ] 長骨彎曲問題已同步考量 $M=FL$ 隨長度增加而使 $\sigma_{\max}$ 上升，無「愈長愈耐彎」錯覺。
- [ ] 肌纖維分類已標註人類最快醣解纖維為 **Type IIx（舊稱 IIb）**，且膠原主鏈穩固鍵結標為**氫鍵**。
- [ ] 應力遮蔽計算之並聯剛度比 $\frac{E_b A_b}{E_b A_b + E_p A_p}$ 與單位一致（如全用 $\text{GPa}\cdot\text{mm}^2$）。
- [ ] PCSA 計算已納入 $\cos\theta$ 與密度 $\rho = 1.056\text{ g/cm}^3$，數值量級合理。
