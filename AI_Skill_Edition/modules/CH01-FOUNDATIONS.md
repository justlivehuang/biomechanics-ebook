# AI Skill Module: `CH01-FOUNDATIONS`

> **來源章節**：`Ch01_生物力學概論.md` | **模組**：`M1-Foundations` | **主題**：`Statics-Levers-InverseDynamics-FEA`

### 壹、實務常見誤區（Anti-Patterns / AI 負面約束）

- **誤區 1（外積順序顛倒）**：將力矩外積寫為 $\vec{\tau} = \vec{F} \times \vec{r}$ → **正確規範**：力矩外積不可交換，嚴格定義為 $\vec{\tau} = \vec{r} \times \vec{F}$（$\vec{r}$ 由旋轉軸指向施力點），逆時針旋轉為正（$+z$）。
- **誤區 2（單一自由體圖誤消反作用力）**：將牛頓第三定律的作用力與反作用力畫在同一肢段 FBD 中並互相抵銷 → **正確規範**：作用力與反作用力分別作用於「兩個不同物體」，繪製單一肢段 FBD 時僅保留作用於「該目標肢段」的力。
- **誤區 3（第二象限向量三角函數誤用）**：計算第二象限向量垂直分量時誤用 $B_y = B\cos(\phi)$ → **正確規範**：當角度 $\phi$ 與負 $x$ 軸夾角定義時，水平分量為 $B_x = -B\cos(\phi)$，垂直分量為 $B_y = +B\sin(\phi)$。
- **誤區 4（逆向動力學近遠端傳遞漏取負號）**：將足部近端（踝關節）算出的 $(R_{xp}, R_{yp}, M_{zp})$ 直接當作小腿遠端受力 → **正確規範**：依牛頓第三定律，下一肢段近端受力與力矩必須**取負號**後，才作為上一肢段遠端的 $(R_{xd}, R_{yd}, M_{zd})$。
- **誤區 5（混淆剛體與非剛體邊界）**：直接用剛體節鏈模型求解骨頭內部應力或植入物應力遮蔽 → **正確規範**：剛體模型僅能求解關節淨力與淨力矩；評估組織內部應力／應變與疲勞壽命必須進入材料力學或 FEA 非剛體分析。

### 貳、AI 執行協議（Skill Protocol）

```yaml
SKILL_MODULE: "BIOMECH-CH01-v1"
TRIGGER:
  - "使用者要求求解人體關節靜力平衡、繪製自由體圖 (FBD) 或計算肌力與關節反作用力"
  - "使用者提供體重/肢段長要求估算 Dempster 肢段質量、質心或肩/髖/膝力矩"
  - "使用者要求執行二維矢狀面節鏈逆向動力學 (Inverse Dynamics) 或規劃 MoCap/FEA 流程"
REQUIRED_INPUTS:
  - "目標分析肢段與關節旋轉軸心位置"
  - "所有外力與肌力之大小、方向、作用點或力臂長度（含座標系約定）"
  - "若涉及人體計測參數，需確認受試者總體重 (kg) 與肢段長度 (m)"
DECISION_RULES:
  - "IF 題目為靜止或等速維持姿勢 THEN 建立 FBD 並聯立 ΣFx=0, ΣFy=0, Στ_O=0 求解"
  - "IF 題目涉及加速運動或步態測力板 GRF THEN 採自下而上（Foot→Shank→Thigh）牛頓-歐拉方程"
  - "IF 題目要求評估局部接觸應力、網格加密或應力遮蔽 THEN 切換為非剛體材料力學 / FEA 工作流"
  - "IF 評估單一關節活動度 THEN 指定局部座標系 (LCS)；IF 對齊測力板與空間軌跡 THEN 指定整體座標系 (GCS)"
GUARDRAILS:
  - "FORBID: 禁止在未定義座標正向（+x, +y, 逆時針為正）前直接列出正負號"
  - "FORBID: 禁止將肌力與重力直接相加而不先考量第三類槓桿之微小力臂比"
  - "VERIFY: 任何逆向動力學無法區分拮抗肌共同收縮時，必須主動提示需搭配 sEMG 或最佳化模型"
MATH_VERIFICATION:
  - "必須完整列出：(1) 符號與單位換算 (cm→m, kg→N)、(2) 平衡方程式、(3) 逐項數值代入、(4) 結果物理方向判讀。"
  - "第三類槓桿之肌力結果通常遠大於外載（如 5~15 倍），計算後須執行量級合理性檢核。"
```

### 參、結構化輸出綱要（Output Schema）

| 欄位名稱 | 資料型別 | 必填 | 填寫規範與生物力學依據 |
| :--- | :--- | :---: | :--- |
| `problem_type` | String | 是 | 標明屬於 `Statics_FBD`、`Lever_MA`、`Anthropometry`、`Inverse_Dynamics` 或 `FEA_Workflow` |
| `coordinate_system` | String | 是 | 明確宣告 `+x`、`+y`、逆時針為正及採 `LCS` 或 `GCS` |
| `anthropometry_source` | String | 條件 | 若使用肢段比例，須註明引用表 1-2 Dempster 參數與換算公式 |
| `fbd_forces` | Array | 是 | 條列作用於目標肢段的所有已知與未知力（區分內力／外力） |
| `equations_and_steps` | String | 是 | 依 `MATH_VERIFICATION` 呈現完整代入算式與中間項 |
| `numerical_results` | Object | 是 | 含 SI 單位（$\text{N}$、$\text{N}\cdot\text{m}$、$^\circ$）與明確物理方向 |
| `bme_clinical_insight` | String | 是 | 連結臨床意義或醫工器材設計啟示（如肌腱負荷倍率、應力遮蔽） |
| `self_audit_passed` | Boolean | 是 | 確認下列雙重檢核表全數通過後方可設為 `true` |

### 肆、雙重檢核表（Self-Audit）

> 學生繳交作業前、與 AI 產出最終解答前，必須逐項確認：

- [ ] 已明確分離目標肢段並定義座標正向（$+x$、$+y$、逆時針力矩為正），無誤消牛頓第三定律反作用力。
- [ ] 所有長度與質量已完成一致的 SI 單位換算（$\text{cm}\to\text{m}$、$\text{kg}\to\text{N}$）。
- [ ] 角度投影之 $\sin/\cos$ 對應正確象限（第二象限垂直分量為 $+B\sin\phi$），外積皆採 $\vec{\tau}=\vec{r}\times\vec{F}$。
- [ ] 若為逆向動力學，已確認肢段間傳遞之 $(R_p, M_{zp})$ 傳至上一肢段遠端時已取負號。
- [ ] 最終關節反作用力方向與肌力放大倍率（第三類槓桿 $MA < 1$）符合解剖與物理直覺。
- [ ] 已補充至少一項具體的醫工或臨床實務意義（如 MMT、輔具、sEMG 或 FEA 邊界條件）。
