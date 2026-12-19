# AI Skill Module: `CH08-KNEE`

> **來源章節**：`Ch08_膝關節的生物力學分析.md` | **模組**：`Ch08` | **主題**：`膝關節運動學、OKC/CKC 髕股壓力與 ACL 剪力及全人工膝關節設計`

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
