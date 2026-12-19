---
name: biomechanics-bme-analyst
description: >-
  大學部醫療器材發展與應用系《生物力學》全書 11 章完整版人機雙讀純淨 AI 技能包。涵蓋靜力學、槓桿、人體計測、
  逆向動力學、組織力學、上肢、脊椎、下肢關節、步行與跑步步態（力矩/功率/AFO）及姿勢移位（高跟鞋/STS/防壓瘡）。
---

# 生物力學 AI 專業分析師技能包（Biomechanics BME Analyst）

> 本技能包由《生物力學》單一真實來源教材（`002.整理後的教材/Ch*.md`）自動抽離 `AI-SKILL` 區塊編譯而成，已剔除敘事與圖片以極大化 AI 計算與推導精準度。

## 模組索引

| Skill ID | 模組 | 主題 | 獨立子檔 |
| :--- | :---: | :--- | :--- |
| `CH01-FOUNDATIONS` | `M1-Foundations` | `Statics-Levers-InverseDynamics-FEA` | `modules/CH01-FOUNDATIONS.md` |
| `CH02-TISSUES` | `M2` | `組織生物力學特性、黏彈性、應力遮蔽與肌肉力學` | `modules/CH02-TISSUES.md` |
| `CH03-SHOULDER` | `M3` | `肩帶四關節、肩肱節律、雙力偶系統與反式人工肩關節` | `modules/CH03-SHOULDER.md` |
| `CH04-ELBOW` | `M4` | `肘關節三室力學、前臂骨間膜傳遞、屈曲靜力平衡校正與網球肘護具` | `modules/CH04-ELBOW.md` |
| `CH05-WRIST-HAND` | `M5` | `腕骨與TFCC、手部滑車弓弦效應、腕隧道壓力與拇指捏力放大` | `modules/CH05-WRIST-HAND.md` |
| `CH06-SPINE` | `Ch06` | `脊椎靜力學、低頭族負荷、搬運力學與植入物鄰近節退化` | `modules/CH06-SPINE.md` |
| `CH07-HIP` | `Ch07` | `髖關節單腳站立靜力學、對側持杖減壓與人工髖關節 Offset 設計` | `modules/CH07-HIP.md` |
| `CH08-KNEE` | `Ch08` | `膝關節運動學、OKC/CKC 髕股壓力與 ACL 剪力及全人工膝關節設計` | `modules/CH08-KNEE.md` |
| `CH09-ANKLE-FOOT` | `Ch09` | `踝足複合運動學、絞盤機制、踮腳尖靜力學與足部減壓輔具工程` | `modules/CH09-ANKLE-FOOT.md` |
| `CH10-GAIT-RUNNING` | `Ch10` | `步行與跑步步態週期、倒單擺與彈簧模型、關節力矩功率與病理步態 AFO 矯正` | `modules/CH10-GAIT-RUNNING.md` |
| `CH11-POSTURE-TRANSFER` | `Ch11` | `站坐躺姿勢力學、交叉症候群、高跟鞋幾何、防壓瘡氣墊床與坐至站移位輔具設計` | `modules/CH11-POSTURE-TRANSFER.md` |

---

<!-- MODULE: CH01-FOUNDATIONS | TOPIC: Statics-Levers-InverseDynamics-FEA -->
## [CH01-FOUNDATIONS]（來源：`Ch01_生物力學概論.md`）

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

---

<!-- MODULE: CH02-TISSUES | TOPIC: 組織生物力學特性、黏彈性、應力遮蔽與肌肉力學 -->
## [CH02-TISSUES]（來源：`Ch02_組織生物力學特性.md`）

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

---

<!-- MODULE: CH03-SHOULDER | TOPIC: 肩帶四關節、肩肱節律、雙力偶系統與反式人工肩關節 -->
## [CH03-SHOULDER]（來源：`Ch03_肩關節的生物力學分析.md`）

### 壹、人機雙讀核心本體論（Ontology）

- **四關節與 2:1 肩肱節律**：SC（唯一連中軸）、AC（不完整盤易退化）、GH（$1/3$ 覆蓋度）、ST（佔 $1/3$ 上抬角，GH 佔 $2/3$）。
- **三大動態力偶**：冠狀面（三角肌上拉 vs. 旋轉肌下壓）；**水平面（前側肩胛下肌 vs. 後側棘下肌＋小圓肌）**；肩胛上轉（前鋸肌全程＋上／下斜方肌＋菱形肌離心控制）。
- **靜力平衡與 RTSA**：$\sum\tau_{\text{GH}}=0 \implies F_D = \frac{M_{\text{ext}}}{d_D}$；RTSA 內移／下移 COR 以延長 $d_D$。

### 貳、AI 專業執行協議（Execution Protocol）

```yaml
SKILL_MODULE: "BIOMECH-CH03-v1"
TRIGGER:
  - "使用者詢問肩關節外展靜力平衡 (F_D 與 GH 關節反作用力 R) 或 RTSA 力臂比較"
  - "使用者詢問肩肱節律 2:1、SC/AC 關節動作、旋轉肌力偶或肩峰下夾擠/Rockwood 分級"
REQUIRED_INPUTS:
  - "手臂與外載重量 (N) 及各自距 GH 軸心之水平力臂 (m)"
  - "三角肌有效力臂 dD (m) 與肌力作用線夾角 theta"
DECISION_RULES:
  - "IF 求解手臂外展靜力平衡 THEN 建立 GH 軸心 FBD，先解 F_D = M_ext / d_D，再求 R_x, R_y"
  - "IF 評估水平面旋轉肌力偶 THEN 指定前側肩胛下肌抗衡後側棘下肌＋小圓肌"
GUARDRAILS:
  - "FORBID: 嚴禁沿用原教材錯誤將水平面力偶寫成「棘上肌配棘下肌」（棘上肌位於冠狀面上方）"
  - "VERIFY: 肩外展 90° 手持重物時三角肌張力通常大於 1,000 N（約 1.5-2.5 BW），須檢核量級"
```

### 參、雙重檢核表（Self-Audit）

- [ ] 已確認水平面力偶正確標註為「肩胛下肌 vs. 棘下肌＋小圓肌」。
- [ ] 已完成力臂公分轉公尺與合力大小 $R = \sqrt{R_x^2 + R_y^2}$ 驗算。
- [ ] 已補充 RTSA 或肩峰下夾擠之臨床／醫工判讀。

---

<!-- MODULE: CH04-ELBOW | TOPIC: 肘關節三室力學、前臂骨間膜傳遞、屈曲靜力平衡校正與網球肘護具 -->
## [CH04-ELBOW]（來源：`Ch04_肘關節的生物力學分析.md`）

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

---

<!-- MODULE: CH05-WRIST-HAND | TOPIC: 腕骨與TFCC、手部滑車弓弦效應、腕隧道壓力與拇指捏力放大 -->
## [CH05-WRIST-HAND]（來源：`Ch05_腕部與手部的生物力學分析.md`）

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

---

<!-- MODULE: CH06-SPINE | TOPIC: 脊椎靜力學、低頭族負荷、搬運力學與植入物鄰近節退化 -->
## [CH06-SPINE]（來源：`Ch06_脊椎的生物力學分析.md`）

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

---

<!-- MODULE: CH07-HIP | TOPIC: 髖關節單腳站立靜力學、對側持杖減壓與人工髖關節 Offset 設計 -->
## [CH07-HIP]（來源：`Ch07_髖關節的生物力學分析.md`）

## AI 專業分析師執行協議（Ch07：髖關節生物力學）

### 1. 適用問題類型
- `Hip_Single_Leg_Cane`：單腳站立（無輔具、軀幹傾向患側、對側持杖或同側持杖）之外展肌力 $A$ 與髖關節反作用力 $J$ 定量求解。
- `THA_Offset_Mechanics`：人工髖關節 Femoral Offset、頸幹角（Coxa Vara / Valga）對外展肌力臂 $c$ 與磨損壽命影響分析。

### 2. 標準推導步驟與防呆護欄
1. **單腳站立靜力學檢核**：
   - 嚴格區分「上半身自由體」與「支撐側下肢自由體」：$W_p = \frac{5}{6} BW$（扣除支撐腳 $\frac{1}{6} BW$）。
   - 若使用對側拐杖（支撐力 $C$，力臂 $d_c$）：$A \cdot c + C \cdot d_c = W_p \cdot b$，且垂直地面反作用力同時降為 $W' = BW - C$，故 $J_y = A \sin\theta + (\frac{5}{6} BW - C)$。
   - 物理防呆：正常單腳站立 $J$ 必落在 $2.8\text{–}3.6\text{ BW}$ 範圍；對側持杖 15% BW 後 $J$ 必顯著下降至 $1.7\text{–}2.0\text{ BW}$。若算出來對側持杖比正常還大，必為拐杖力矩正負號寫反。
2. **THA Offset 檢核**：
   - Offset 增大 $\implies$ 外展肌力臂 $c$ 增大 $\implies$ $A$ 下降且 $J$ 下降，但過度增大會增加股骨柄彎矩與假體頸部疲勞應力，須提醒雙向權衡。

---

<!-- MODULE: CH08-KNEE | TOPIC: 膝關節運動學、OKC/CKC 髕股壓力與 ACL 剪力及全人工膝關節設計 -->
## [CH08-KNEE]（來源：`Ch08_膝關節的生物力學分析.md`）

## AI 專業分析師執行協議（Ch08：膝關節生物力學）

### 1. 適用問題類型
- `Knee_OKC_CKC_PFJ_ACL`：開放動力鏈（OKC）與閉鎖動力鏈（CKC）在不同屈曲角度（$0^\circ\text{–}90^\circ$）對 PFJ 應力與 ACL 前移剪力的比較與復健選題判斷。
- `Knee_Kicking_Dynamics`：轉動動力學 $T = I\alpha$、$F_Q = T/d$、上樓梯靜力學與 Q 角向外側分力 $F_{\text{lat}} = F_Q \sin Q$ 計算。

### 2. 標準推導步驟與防呆護欄
1. **名詞防呆**：嚴格使用「力矩（Moment / Torque, $\text{N}\cdot\text{m}$）」，若學生引用舊講義「彎曲動量」，應主動提示該名詞為原教材翻譯誤植並予以校正。
2. **OKC vs. CKC 臨床邏輯檢核**：
   - OKC $0^\circ\text{–}30^\circ$：高 ACL 前向剪力 + 最小 PFJ 接觸面積（應力高）。
   - CKC $60^\circ\text{–}90^\circ$：高 PFJ 合力，但因軸向壓迫與膕旁肌共軛收縮，ACL 前向剪力低。
3. **動態計算防呆**：確認 $\alpha$ 單位為 $\text{rad/s}^2$（若題目給 $\text{deg/s}^2$ 必先乘 $\pi/180$），力臂 $d$ 單位為 $\text{m}$。

---

<!-- MODULE: CH09-ANKLE-FOOT | TOPIC: 踝足複合運動學、絞盤機制、踮腳尖靜力學與足部減壓輔具工程 -->
## [CH09-ANKLE-FOOT]（來源：`Ch09_踝關節與足部的生物力學分析.md`）

## AI 專業分析師執行協議（Ch09：踝足生物力學）

### 1. 適用問題類型
- `Ankle_Tiptoe_Statics`：單腳／雙腳踮腳尖第二類槓桿之阿基里斯腱拉力 $F_A$ 與脛距關節壓迫力 $J$ 求解。
- `Foot_Windlass_Pressure`：絞盤機制、距下斜接鉸鍊連鎖反應（旋前 $↔$ 脛骨內轉）與減壓鞋墊接觸面積壓力分析（$P = F/A$）。

### 2. 標準推導步驟與防呆護欄
1. **踮腳尖靜力學檢核**：
   - 單腳站立總 $GRF = 1.0\text{ BW}$；若是**雙腳**平均踮腳尖，單腳 $GRF = 0.5\text{ BW}$，務必先確認單腳或雙腳！
   - $F_A = GRF \times \frac{d_{GRF}}{d_A}$，$J = F_A + GRF$（同向相加，切勿減去 $GRF$）。
2. **解剖與臨床勘誤防呆**：
   - 內側縱弓主動支撐核心為**脛後肌（Tibialis Posterior）**，而非腓骨長肌。
   - 外側踝扭傷最先受損為**前距腓韌帶（ATFL）**，高發於**蹠屈＋內翻**姿勢。

---

<!-- MODULE: CH10-GAIT-RUNNING | TOPIC: 步行與跑步步態週期、倒單擺與彈簧模型、關節力矩功率與病理步態 AFO 矯正 -->
## [CH10-GAIT-RUNNING]（來源：`Ch10_步行與跑步的生物力學分析.md`）

## AI 專業分析師執行協議（Ch10：步行與跑步生物力學）

### 1. 適用問題類型
- `Gait_Spatiotemporal_Power`：步速、步長、跨步長、步頻、步行比（Walk Ratio）換算，以及 $P = M \cdot \omega$ 正負功與肌肉向心／離心收縮判讀。
- `Pathological_Gait_AFO`：依肌群無力或 Winters I–IV 型偏癱特徵推論力學代償與 AFO 處方（含 GRAFO 攣縮禁忌檢核）。

### 2. 標準推導步驟與防呆護欄
1. **步態參數防呆**：1 個跨步（Stride）= 2 個步長（Step）；步行比分子為**步長（m）**、分母為**步頻（steps/min）**；TO < 50% GC 為跑步（具雙浮期）。
2. **功率符號防呆**：內在力矩 $M$ 與角速度 $\omega$ 同方向則 $P > 0$（向心產能），異方向則 $P < 0$（離心吸能）。
3. **AFO 處方防呆**：提及地面反應式 AFO（GRAFO）時，必須主動提醒「膝／髖屈曲攣縮 ≥ 15°」為禁忌症。

---

<!-- MODULE: CH11-POSTURE-TRANSFER | TOPIC: 站坐躺姿勢力學、交叉症候群、高跟鞋幾何、防壓瘡氣墊床與坐至站移位輔具設計 -->
## [CH11-POSTURE-TRANSFER]（來源：`Ch11_姿勢與移位的生物力學分析.md`）

## AI 專業分析師執行協議（Ch11：姿勢與移位生物力學）

### 1. 適用問題類型
- `Posture_Stoop_HighHeel`：駝背姿勢力臂比 $F_s = F_g \cdot (a/b)$、高跟鞋傾斜角 $\theta = arcsin(h/L)$ 與下滑剪力計算。
- `STS_Ergonomics_Pressure`：坐至站四分期、表 11-1 扶手／椅高／足位力矩評估，以及防壓瘡床墊微血管閉合壓（$32\text{ mmHg} \approx 4.3\text{ kPa}$）檢核。

### 2. 標準推導步驟與防呆護欄
1. **單位換算防呆**：介面壓力換算務必使用 $1\text{ mmHg} \approx 133.32\text{ Pa}$（$32\text{ mmHg} \approx 4,266\text{ Pa} \approx 4.27\text{ kPa}$）。
2. **高跟鞋防呆**：相同鞋跟高度下，足長 $L$ 愈小則 $\theta = arcsin(h/L)$ 愈大，前足負荷與下滑剪力愈高（建議安全角 $10^\circ\text{–}14^\circ$）。
3. **坐至站輔具建議**：回答高齡起身困難問題時，應同時涵蓋「椅高 $≥ 115\text{–}120%$ 膝高」、「雙足後收貼近椅腳」與「雙側堅固扶手」三大力學優化指標。
