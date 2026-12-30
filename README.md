# 多級火箭發射軌跡與燃料分配最佳化模擬器
（Multi-Stage Rocket Launch Trajectory & Fuel Allocation Optimization Simulator）

---

## 1. 程式功能與目的

### 預期解決的問題
在航太發射任務中，單級火箭難以將衛星送入高空軌道，主因在於燃料消耗過程中，龐大的空燃料桶會持續成為拖累加速的「結構死重」。大一普通物理與微積分課本中的「齊奧爾科夫斯基火箭方程式」僅適用於無重力、無空氣阻力的理想真空環境，無法反映真實升空時大氣密度遞減、空氣阻力平方成長、重力隨高度變化，以及半空中拋棄推進級的動態過程。

### 專題目的與主要功能
1. **真實大氣升空軌跡模擬**：整合引擎推力、指數遞減大氣密度、高度重力修正與質量遞減，利用數值積分追蹤火箭速度、高度與阻力能量損耗隨時間的變化，並以理想真空理論驗證程式精度。
2. **單級／二級／三級火箭效能對比**：在固定起飛總質量（100 噸）與酬載（2 噸）的條件下，比較單級、二級與三級火箭的最高到達高度、最大速度與阻力能量損耗，量化「級間分離拋棄死重」帶來的效益。
3. **二級火箭燃料分配比例最佳化**：自動最佳化第一級質量佔比 $f_1$（$45\% \sim 95\%$），尋找能讓火箭飛得最高的最佳分配比例。
4. **軌跡與最佳化視覺化**：自動輸出兩張分析圖表（高度／速度曲線、最佳化峰值曲線），輔助直觀理解分級拋棄與燃料分配的物理意義。

---

## 2. 主要原理與理論依據

本專題只使用大一普通物理（牛頓力學、動量守恆、萬有引力、功與能）與大一微積分（變數分離積分、尤拉法數值積分、梯形積分法）。為使模型清楚易懂，各子公式依「環境 → 質量與推力 → 運動方程式 → 數值積分 → 解析解驗證」的順序建立。

---

### (1) 環境模型：空氣密度與重力隨高度變化

#### 1. 指數大氣密度模型（變數分離積分推導）
假設大氣處於**流體靜力平衡**，一小段高度 $dh$ 造成的氣壓變化滿足：

$$dP = -\rho g_0\,dh$$

再配合**等溫理想氣體方程式** $P = \rho \dfrac{RT}{M}$（即 $\rho = \dfrac{M}{RT}P$），定義**大氣標尺高度（Scale Height）**：

$$H \equiv \frac{RT}{Mg_0} \approx 8500\text{ m}$$

代入後進行變數分離並從海平面（$h = 0, P = P_0$）積分至高度 $h$：

$$\frac{dP}{P} = -\frac{dh}{H} \implies \int_{P_0}^{P(h)} \frac{dP}{P} = -\int_{0}^{h} \frac{dh}{H} \implies \ln\left(\frac{P(h)}{P_0}\right) = -\frac{h}{H} \implies P(h) = P_0 \exp\left(-\frac{h}{H}\right)$$

在溫度 $T$ 視為常數的假設下，空氣密度 $\rho$ 與氣壓 $P$ 成正比，因此得到指數衰減公式（程式中若 $h < 0$ 則取 $\rho_0$）：

$$\rho(h) = \rho_0 \exp\left(-\frac{h}{H}\right)$$

#### 2. 萬有引力高度修正公式
由牛頓萬有引力定律，海拔 $h$ 處的重力加速度與海平面標準重力 $g_0$ 分別為：

$$g(h) = \frac{GM_E}{(R_E + h)^2}, \qquad g_0 = \frac{GM_E}{R_E^2}$$

兩式相除消去 $GM_E$，即可得到高度修正公式（程式中若 $h < 0$ 則取 $g_0$）：

$$g(h) = g_0 \left(\frac{R_E}{R_E + h}\right)^2$$


---

### (2) 多級火箭質量分配與推進模型

令火箭共有 $n$ 級（以下公式採編號 $i = 1, 2, \dots, n$；Python 陣列索引為 $i - 1$）：

#### 1. 各級質量拆分
扣除頂端衛星酬載後，可用於分配箭體的總質量為：

$$m_{\text{avail}} = m_{\text{total}} - m_{\text{payload}}$$

依各級分配比例 $f_i$（滿足 $\sum_{i=1}^{n} f_i = 1$）與結構死重比例 $r_s$（預設 $r_s = 0.10$），第 $i$ 級的總重、空重（結構死重）與推進劑（燃料）重分別為：

$$m_{\text{stage},i} = f_i \, m_{\text{avail}}, \qquad m_{\text{dry},i} = r_s \, m_{\text{stage},i}, \qquad m_{\text{prop},i} = (1 - r_s) \, m_{\text{stage},i}$$

#### 2. 推力與燃料燃燒速率
設第 $i$ 級點火當下尚未分離的總質量為 $m_{\text{rem},i} = m_{\text{payload}} + \sum_{j=i}^{n} m_{\text{stage},j}$。本模型預設推重比 $\text{TWR}_i$ 與等效噴氣速度 $v_{e,i}$ 如下：

$$\text{TWR}_i = 1.5 - 0.15(i - 1), \qquad F_{\text{thrust},i} = \text{TWR}_i \cdot m_{\text{rem},i} \, g_0, \qquad v_{e,i} = 2850 + 250(i - 1)\text{ (m/s)}$$

* 由動量守恆可知推力等於「每秒噴出質量 × 相對噴氣速度」，即 $F_{\text{thrust}} = \dot{m} v_e$，因此可直接求得燃料質量流率（燃燒速率）：

$$\dot{m}_i = \frac{F_{\text{thrust},i}}{v_{e,i}}$$

#### 3. 飛行中瞬時總質量（分級拋棄機制）
當第 $k$ 級正在燃燒（第 $1$ 至 $k-1$ 級已完成分離並拋棄空重）時，火箭瞬時總質量為：

$$m(t) = m_{\text{payload}} + \sum_{j=k}^{n} m_{\text{dry},j} + \sum_{j=k}^{n} m_{\text{prop,left},j}(t)$$

其中 $m_{\text{prop,left},j}(t)$ 為第 $j$ 級剩餘推進劑質量；當 $k > n$ 時代表所有燃料耗盡，推力歸零進入慣性滑行。

---

### (3) 空氣阻力與加速度

#### 1. 迎風截面積與有方向性的空氣阻力
假設箭體直徑為 $d$，則迎風截面積與空氣阻力分別為：

$$A = \pi \left(\frac{d}{2}\right)^2, \qquad F_{\text{drag}}(t) = \frac{1}{2}\rho(h) C_d A \, v|v|$$

> **為何寫成 $v|v|$ 而非 $v^2$？** 若只寫 $v^2$，無論上升或下降算出來都是正數，無法反映阻力方向變化。改用 $v|v|$ 可保留速度正負號：上升時（$v > 0$）$F_{\text{drag}} > 0$，受力式減去阻力即向下拉；若下墜時（$v < 0$）$F_{\text{drag}} < 0$，減去負阻力就會自動轉為向上托住火箭。

#### 2. 垂直方向運動方程式
合力為「推力向上、空氣阻力與重力向下」，由牛頓第二定律 $F_{\text{net}} = m a$ 得瞬時加速度：

$$a(t) = \frac{F_{\text{thrust}}(t) - F_{\text{drag}}(t) - m(t)g(h)}{m(t)}$$

---

### (4) 數值積分方法：從微分方程到離散模擬

加入隨高度指數變化的 $\rho(h)$、非線性阻力 $v|v|$ 與變重力 $g(h)$ 後，上述運動方程式無法直接用大一變數分離求得封閉解析解，因此採用離散時間步長進行數值積分：

#### 1. 標準尤拉法（Euler Method）時間步進
將連續飛行切成許多極短的時間間隔 $\Delta t$（一般大氣模擬預設 $\Delta t = 0.1\text{ s}$）。在第 $n$ 步算出加速度 $a_n$ 後，推進至第 $n+1$ 步：

$$v_{n+1} = v_n + a_n \Delta t, \qquad h_{n+1} = h_n + v_n \Delta t, \qquad t_{n+1} = t_n + \Delta t$$

* 程式中先保存速度 `v_old = v`，再更新 `v`，確保高度增量嚴格使用 $v_n$（標準顯式尤拉法），不混入剛更新的 $v_{n+1}$。
* **停止條件**：所有推進級耗盡後，真空模式立即停止；大氣模式則繼續慣性爬升至 $v < 0$（剛過最高點開始下墜）停止（另設 $t \le 2000\text{ s}$ 防止無窮迴圈）。

#### 2. 梯形積分法（Trapezoidal Rule）計算阻力能量損耗
克服空氣阻力所做的總功等於瞬時阻力功率對時間的定積分（$dW_{\text{drag}} = |F_{\text{drag}}|\,ds = |F_{\text{drag}}||v|\,dt$）：

$$P_{\text{drag}}(t) = |F_{\text{drag}}(t)| \cdot |v(t)|$$

$$E_{\text{drag}} = \int_{0}^{T} P_{\text{drag}}(t)\,dt \approx \sum_{n=0}^{N-2} \frac{P_{\text{drag},n} + P_{\text{drag},n+1}}{2}\Delta t$$

---

### (5) 理想真空驗證基準：火箭方程式

為了確認模擬引擎的質量扣減、分級切換與數值積分沒有寫錯，將環境切換為**無重力、無阻力（$g = 0, \rho = 0$）**的理想真空，與可直接積分的理論解比對。

#### 1. 單級推導（動量守恆 ＋ 變數分離積分）
設火箭在時間 $t$ 總重為 $m$、速度為 $v$；經過極短時間 $dt$ 後，火箭質量變化為 $dm$（因燃料減少，**$dm < 0$**），噴出廢氣質量為正值 $-dm$。廢氣相對於地面速度為 $v - v_e$，無外力時系統總動量守恆：

$$mv = (m + dm)(v + dv) + (-dm)(v - v_e)$$

展開並消去 $mv$ 與 $\pm v\,dm$，再略去二階無窮小項 $dm\,dv$：

$$0 = m\,dv + v_e\,dm \implies dv = -v_e \frac{dm}{m}$$

由點火總重 $m_0$ 積分至燃盡剩餘質量 $m_f$（速度由 $v_0$ 升至 $v_f$）：

$$\int_{v_0}^{v_f} dv = -v_e \int_{m_0}^{m_f} \frac{dm}{m} \implies \Delta v = v_f - v_0 = v_e \ln\left(\frac{m_0}{m_f}\right)$$

#### 2. 推廣至多級火箭及理論驗證
在真空無重力下，各級速度增量可直接累加，其中 $m_{f,i}$ 為第 $i$ 級燃料燃盡、**尚未拋棄該級空重前**的總重：

$$m_{\text{upper},i} = m_{\text{payload}} + \sum_{j=i+1}^{n} \left(m_{\text{dry},j} + m_{\text{prop},j}\right)$$

$$m_{0,i} = m_{\text{dry},i} + m_{\text{prop},i} + m_{\text{upper},i}, \qquad m_{f,i} = m_{\text{dry},i} + m_{\text{upper},i}$$

$$\Delta v_{\text{exact}} = \sum_{i=1}^{n} v_{e,i} \ln\left(\frac{m_{0,i}}{m_{f,i}}\right), \qquad \text{相對誤差 (\%)} = \frac{\left|\Delta v_{\text{num}} - \Delta v_{\text{exact}}\right|}{\Delta v_{\text{exact}}} \times 100\%$$

---

### (6) 變數與常數定義表

| 符號 | 意義 | 數值／單位 |
| :--- | :--- | :--- |
| $h, v, a$ | 火箭海拔高度、垂直速度、瞬時加速度 | $\text{m}$, $\text{m/s}$, $\text{m/s}^2$ |
| $t, \Delta t$ | 飛行時間、時間步長（大氣／真空驗證） | $\text{s}$（$0.1\text{ s}$ / $0.05\text{ s}$） |
| $P, P_0, T, M, R$ | 大氣壓力、海平面壓力、溫度、平均莫耳質量、氣體常數 | 推導輔助變數（SI 單位） |
| $\rho_0, H$ | 海平面空氣密度、大氣標尺高度 | $1.225\text{ kg/m}^3$, $8500\text{ m}$ |
| $g_0, R_E, G, M_E$ | 海平面標準重力、地球平均半徑、重力常數、地球質量 | $9.80665\text{ m/s}^2$, $6.371 \times 10^6\text{ m}$ |
| $d, C_d, A$ | 箭體直徑、阻力係數、迎風截面積 | $3.0\text{ m}$, $0.30$, $\approx 7.07\text{ m}^2$ |
| $m_{\text{total}}, m_{\text{payload}}, m_{\text{avail}}$ | 起飛總重、衛星酬載重、可分配箭體總重 | $100{,}000$, $2{,}000$, $98{,}000\text{ kg}$ |
| $f_i, r_s$ | 第 $i$ 級佔可用總重比例（$\sum f_i = 1$）、結構死重比例 | 無因次（預設 $r_s = 0.10$） |
| $m_{\text{dry},i}, m_{\text{prop},i}$ | 第 $i$ 級空重（結構重）、推進劑（燃料）重 | $\text{kg}$ |
| $\text{TWR}_i, F_{\text{thrust},i}$ | 第 $i$ 級點火推重比、最大推力 | $1.5 - 0.15(i-1)$, $\text{N}$ |
| $v_{e,i}, \dot{m}_i$ | 第 $i$ 級等效噴氣速度、燃料質量流率 | $2850 / 3100 / 3350\text{ m/s}$, $\text{kg/s}$ |
| $F_{\text{drag}}, P_{\text{drag}}, E_{\text{drag}}$ | 空氣阻力、瞬時阻力功率、阻力總損耗能量 | $\text{N}$, $\text{W}$, $\text{J}$ |
| $m_{0,i}, m_{f,i}, m_{\text{upper},i}$ | 第 $i$ 級點火總重、燃盡總重、上方總重（含酬載） | $\text{kg}$ |
| $\Delta v_{\text{exact}}, \Delta v_{\text{num}}$ | 真空理論速度增量、模擬速度增量 | $\text{m/s}$ |

---

## 3. 安裝與使用方式

### 執行環境與必要套件
* Python 3.14.7
* 必要套件：`numpy`、`matplotlib`

### 專案檔案結構
```text
rocket_project/
├── main.py                  # 主程式入口（驗證、級數比較、比例最佳化與流程控管）
├── rocket_physics.py        # 物理常數、大氣/重力環境模型與真空解析解
├── stage.py                 # 多級火箭質量分配與推力組裝邏輯
├── trajectory_sim.py        # 核心飛行模擬器（尤拉法步進、分級拋棄與阻力耗能積分）
├── visualizer.py            # 繪圖模組（輸出兩張分析圖表）
├── fig1_stage_comparison.png
├── fig2_fuel_allocation.png
├── README.md
├── DEVELOPMENT.md
└── AI_USAGE.md
```

### 安裝與執行步驟
1. 下載或 clone 本專案至本機，確保所有 `.py` 檔案置於同一資料夾。
2. 安裝必要套件：
   ```bash
   pip install numpy matplotlib
   ```
3. 執行主程式：
   ```bash
   python main.py
   ```
4. 程式執行完畢後，會在終端機印出數值驗證、級數對比與最佳化結果，並於同資料夾自動產生兩張圖表：`fig1_stage_comparison.png` 與 `fig2_fuel_allocation.png`。

---

## 4. 執行成果展示

### 預設測試參數
* 起飛總質量 `TOTAL_MASS`：$100{,}000\text{ kg}$（100 噸）
* 衛星酬載質量 `PAYLOAD_MASS`：$2{,}000\text{ kg}$（2 噸）
* 結構死重比例 `struct_ratio`：$0.10$（各級空重佔該級總重 $10\%$、燃料佔 $90\%$）

### 終端機實際輸出結果
```text
============================================================
 多級火箭發射軌跡與燃料最佳化模擬器（噴氣速度版）
============================================================

[1] 真空解析解驗證：
    理論 Δv = 8618.35 m/s
    模擬 Δv = 8616.00 m/s
    相對誤差 = 0.0274 %

[2] 固定 100 噸總重，比較不同級數：
    1-Stage -> 最高高度 = 1434.92 km, 最大速度 = 4.38 km/s, 阻力損耗 = 1.76 GJ
    2-Stage -> 最高高度 = 3268.65 km, 最大速度 = 5.57 km/s, 阻力損耗 = 1.76 GJ
    3-Stage -> 最高高度 = 4497.60 km, 最大速度 = 5.75 km/s, 阻力損耗 = 1.75 GJ

[3] 二級火箭最佳燃料分配比例：
    最佳第一級比例 f1 = 89 %, 第二級比例 f2 = 11 %
    最高飛行高度      = 3803.58 km
```

### 生成圖表展示
1. **單級／二級／三級火箭高度與速度時間演化曲線**（黑框圓點標註級間分離瞬間，可觀察拋棄空油箱後加速度斜率明顯變陡）：  
   ![Stage Comparison](fig1_stage_comparison.png)
2. **二級火箭第一級比例 $f_1$ 最佳化曲線**（$f_1 = 89\%, f_2 = 11\%$ 時達最高高度 $3803.58\text{ km}$）：  
   ![Fuel Allocation Optimization](fig2_fuel_allocation.png)

---

## 5. 程式架構說明

本專案採用 **5 組模組化架構**，將「物理模型」、「火箭結構組裝」、「數值積分模擬」、「繪圖視覺化」與「主控流程」各自獨立：

| 檔案 | 主要函式 | 對應物理／數學原理 | 功能說明 |
| :--- | :--- | :--- | :--- |
| `rocket_physics.py` | `get_air_density(h)`、`get_gravity(h)`、`calc_exact_delta_v(...)` | 指數大氣密度 $\rho(h)$、萬有引力高度修正 $g(h)$、齊奧爾科夫斯基方程式 | 集中管理物理常數、環境公式，並利用 `np.sum()` 累加各級上方總重（含酬載）計算理想真空理論 $\Delta v$ 基準值。 |
| `stage.py` | `make_rocket(...)` | 質量分配與推重比公式（$F = \text{TWR}\cdot m g_0$） | 依總重、酬載與各級佔比，自動建立空重 `stage_dry`、燃料重 `stage_prop`、推力 `stage_thrust` 與噴氣速度 `stage_ve` 四個 NumPy 陣列。 |
| `trajectory_sim.py` | `simulate_rocket(...)` | 牛頓第二定律、$\dot{m}=F/v_e$、尤拉法、梯形積分 | 透過 `while` 迴圈逐步模擬燃燒、分級拋棄（切片 `[now_stage:]`）、慣性滑行與末段燃料推力縮放，最後以陣列切片梯形積分計算阻力總損耗能量 $E_{\text{drag}}$。 |
| `visualizer.py` | `plot_stage_comparison(...)`、`plot_fuel_optimization(...)` | 軌跡與最佳化結果視覺化 | 繪製 1/2/3 級火箭高度與速度時間曲線（標註級間分離點），以及二級燃料比例峰值曲線。 |
| `main.py` | `main()` | 相對誤差分析與 1D 網格搜尋最佳化 | 串接四個模組，執行真空驗證、比較不同級數、以 `np.arange(45, 96)` 掃描並用 `np.argmax()` 找出最佳 $f_1$，最後輸出報表與兩張圖表。 |

---

## 6. 參考資料來源

1. NASA Glenn Research Center, [Ideal Rocket Equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/ideal-rocket-equation/).（理想火箭方程式背景）
2. NASA Glenn Research Center, [Drag Equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/).（阻力模型背景）
3. Chemistry LibreTexts, [The Barometric Formula](https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Thermodynamics_and_Chemical_Equilibrium_\(Ellgen\)/02%3A_Gas_Laws/2.11%3A_The_Barometric_Formula).（指數大氣密度模型背景）
4. OpenStax, [Newton's Law of Universal Gravitation](https://openstax.org/books/university-physics-volume-1/pages/13-1-newtons-law-of-universal-gravitation)；[Newton's Second Law](https://openstax.org/books/physics/pages/4-3-newtons-second-law-of-motion).（萬有引力反平方關係與牛頓第二定律）
5. MIT OpenCourseWare, [Numerical Methods](https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/pages/unit-i-first-order-differential-equations/numerical-methods/)；[Numerical Integration and the Trapezoidal Rule](https://ocw.mit.edu/courses/18-335j-introduction-to-numerical-methods-spring-2019/resources/mit18_335js19_lec33_1/).（尤拉法與梯形積分法）
6. 外部 GitHub 程式碼：本專案程式碼皆由本人配合 AI 輔助討論，未直接複製或改寫特定第三方 GitHub 專題程式。