# 開發歷程與問題解決

## 專題規劃

本專題希望用大一普通物理與微積分可以理解的方法，模擬多級火箭垂直發射時的高度、速度、空氣阻力與過載，並比較級數及燃料分配對結果的影響。為了讓計算流程容易追蹤，程式使用固定時間步長的尤拉法，不使用複雜的常微分方程求解器。

程式依功能拆分為數個檔案：`rocket_physics.py` 放置大氣、重力及理想火箭方程式；`stage_optimizer.py` 建立各級火箭的質量、推力與噴氣速度；`trajectory_sim.py` 計算飛行過程；`visualizer.py` 負責繪圖；`main.py` 負責執行驗證、級數比較與燃料比例搜尋。

## 專題演進紀錄

以下依目前留存的專題討論整理；前期曾比較不同數理與工程題目，後來選定多級火箭模擬。此紀錄可呈現設計方向的演進，但實際撰寫程式及測試的先後，請再依自己的 Git 紀錄與操作經驗補充。

* 題目規劃階段：參考課程的構想書、README、開發歷程及 AI 使用紀錄規準，先蒐集數理工程專題方向，之後聚焦在多級火箭發射軌跡和燃料分配問題。

* 物理模型規劃階段：整理指數大氣密度、重力高度修正、牛頓第二定律、火箭方程式及尤拉法等公式，並將「理想真空解析解」規劃為模擬結果的檢查基準。

* 程式設計階段：將環境與理論公式、火箭各級資料、軌跡模擬、繪圖和流程控制分開；程式架構逐步整理為 `rocket_physics.py`、`stage_optimizer.py`、`trajectory_sim.py`、`visualizer.py`、`main.py`。

* 理解與修正階段：針對 `stage_dry`、`stage_prop`、`v` 與 `ve` 的差異、模擬迴圈、燃料耗盡和級間分離等問題，透過提問及對照程式釐清變數和計算順序。程式中的 `ve` 最後採預先設定的噴氣速度常數；沒有動態模擬噴嘴。

* 功能取捨階段：後續討論中提出不需要動壓及 G-force 負載分析。這是目前的功能取捨方向，但現有程式仍包含相關計算、第三張圖及呼叫；在實際移除並重新執行前，不應把它記為已完成的程式修改。

## 開發過程與遇到的問題

### 1. 把物理量轉成程式中的變數

一開始需要釐清「總質量、結構質量、燃料質量、酬載」各自代表什麼。`stage_dry` 是各級燃料燒完後仍留在火箭上的結構質量；`stage_prop` 是可消耗的燃料質量；`payload_mass` 是任務酬載。每級的燃料與結構質量依該級分配到的質量比例及 `struct_ratio` 計算。

這個區分很重要：燃料燒掉後，火箭質量會下降；某級燃料用完並分離後，該級乾重也不再算入後續飛行質量。

### 2. 建立每一步的受力與加速度

程式以牛頓第二定律計算垂直方向加速度：

$$a = \frac{F_{\text{thrust}} - F_{\text{drag}} - m_{\text{total}} g}{m_{\text{total}}}$$

也就是推力向上，阻力與重力向下。大氣密度使用指數模型 $\rho = \rho_0 e^{-h / H}$，重力則依高度以 $g = g_0 \left(\frac{R_{\text{Earth}}}{R_{\text{Earth}} + h}\right)^2$ 修正。阻力方向需要與速度相反，因此動壓使用 $q = \frac{1}{2} \rho v |v|$ 保留速度正負號；圖表顯示動壓或阻力大小時，再取絕對值。

### 3. 處理尤拉法更新順序

尤拉法每一步都用目前的加速度更新速度，再用該步開始時的速度更新高度：

```python
v_old = v
v = v + a * dt
h = h + v_old * dt
```

若先更新 `v` 再用新速度算高度，就會混入半隱式更新，和本專題採用的標準尤拉法不同。保留 `v_old` 讓時間步驟的意義清楚，也方便比較時間步長對結果的影響。

### 4. 避免燃料不足一個時間步時算錯

若剩餘燃料少於 `mdot * dt`，不能仍然假設整個時間步都以完整推力燃燒，否則會出現負燃料或多算衝量。程式改為只燃燒剩餘燃料，並依實際燃燒量縮小該步推力。每次模擬也先用 `stage_prop.copy()` 建立剩餘燃料陣列，避免修改輸入資料，影響後續比較或最佳化計算。

### 5. 正確處理級間分離與總質量

火箭在某級燃料燒完後，會記錄分離時間、高度及速度，再切換至下一級。計算總質量時只加總目前級及尚未使用的上級，已分離的下級不應再留在火箭上。這使多級火箭的質量隨燃料消耗及級間分離而改變。

### 6. 用解析解檢查數值模擬

為了檢查模擬結果是否合理，程式在真空條件下與齊奧爾科夫斯基火箭方程式比較：

$$\Delta v = \sum v_{e,i} \ln\left(\frac{m_{0,i}}{m_{f,i}}\right)$$

其中每一級的 `m0_i`、`mf_i` 都要包含酬載及其上方尚未燃燒／分離的級數。這項檢查能找出質量帳目或級數處理上的錯誤。真空解析解是理想模型的比較基準，不代表有大氣、重力及阻力時也會得到相同速度。

| 遭遇的困難／Bug | 問題分析 | 解決方法與驗證結果 | 
| :--- | :--- | :--- | 
| **1. 真空驗證誤差異常偏大** | 檢查 `calc_exact_delta_v()` 時發現遺漏把頂端衛星酬載 `payload_mass` 加入 `upper_mass`，導致理論 $\Delta v$ 暴衝至 `10341.21 m/s`（假誤差高達 `19.99%`）。 | 補上 `payload_mass` 後重新驗證，理論 $\Delta v = 8618.35\text{ m/s}$、模擬 $\Delta v = 8616.00\text{ m/s}$，相對誤差降至 $0.0274\%$。 | 
| **4. 尤拉法高度更新與下墜方向處理** | 若先更新 `v` 再算 `h` 會混入下一刻的速度；另外空氣阻力若寫 $v^2$，負速度時方向會算反。 | 更新前先暫存 `v_old = v` 確保使用標準尤拉法；阻力改寫為 `0.5 * rho * cd * area * v * abs(v)` 保留符號，並加入發射台防穿透鎖定。 | 
| **5. 阻力能量梯形積分公式對齊** | 初版能量累加誤用了平均與終端速度，與標準梯形積分公式定義不完全一致。 | 改為先算 `drag_power = drag_arr * np.abs(v_arr)`，再以 `np.sum(0.5 * (drag_power[:-1] + drag_power[1:]) * dt)` 完成標準梯形積分。 | 

## 原創貢獻與功能增強

依目前程式內容，本專題把課堂中的受力、變質量、重力、阻力及數值積分概念，組合成可執行的多級火箭簡化模擬器。可具體說明的程式設計工作包含：

* 把物理常數與解析解、火箭級數配置、軌跡模擬、繪圖和流程控制分拆成五個用途明確的 Python 模組。

* 在模擬中逐步扣除燃料，按目前級數更新總質量，並於燃盡時分離下級結構。

* 以 `ve` 和推力計算質量流率，並針對時間步末段不足的燃料縮放當步推力。

* 以真空火箭方程式建立解析基準，和尤拉法數值結果比較。

* 以離散比例搜尋比較二級火箭燃料配置，並以梯形積分估算阻力能量。

## 參考資料、採用範圍與程式貢獻

本節將「物理／數值原理的參考」、「AI 提供的程式協助」及「本專題整合與修改」分開記錄。相關網頁完整書目列於 `README.md` 的參考資料章節；下列說明各來源和程式內容的關係。

### 參考資料來源與使用部分

| 來源 | 參考的原理或內容 | 在本專題中的對應 | 
| :--- | :--- | :--- | 
| NASA Glenn Research Center, [Ideal Rocket Equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/ideal-rocket-equation/) | 理想火箭在質量變化下的速度增量關係。 | 以有效噴氣速度 $v_e$ 寫成 $\Delta v=\sum v_{e,i}\ln(m_{0,i}/m_{f,i})$，實作於 `rocket_physics.py` 的 `calc_exact_delta_v()`，用作真空模擬基準。 | 
| NASA Glenn Research Center, [Drag Equation](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/drag-equation/) | 阻力與空氣密度、速度平方、阻力係數及參考面積的關係。 | `trajectory_sim.py` 以 $F_{\text{drag}}=\frac12\rho C_d A v\vert{}v\vert{}$ 表示有方向的阻力。 | 
| Chemistry LibreTexts, [The Barometric Formula](https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Thermodynamics_and_Chemical_Equilibrium_\(Ellgen\)/02%3A_Gas_Laws/2.11%3A_The_Barometric_Formula) | 等溫理想氣體及流體靜力平衡假設下的大氣壓力／密度指數變化推導。 | 作為 `rocket_physics.py` 指數大氣密度模型的理論背景；程式採用固定的 $\rho_0$ 與 $H$，沒有逐層計算標準大氣。 | 
| OpenStax, [Newton's Law of Universal Gravitation](https://openstax.org/books/university-physics-volume-1/pages/13-1-newtons-law-of-universal-gravitation)；[Newton's Second Law](https://openstax.org/books/physics/pages/4-3-newtons-second-law-of-motion) | 萬有引力反平方關係及 $F_{\text{net}}=ma$。 | 對應 `rocket_physics.py` 的高度重力修正，以及 `trajectory_sim.py` 的垂直方向受力平衡。 | 
| MIT OpenCourseWare, [Numerical Methods](https://ocw.mit.edu/courses/18-03sc-differential-equations-fall-2011/pages/unit-i-first-order-differential-equations/numerical-methods/)；[Numerical Integration and the Trapezoidal Rule](https://ocw.mit.edu/courses/18-335j-introduction-to-numerical-methods-spring-2019/resources/mit18_335js19_lec33_1/) | 尤拉法近似微分方程解，以及梯形法近似定積分。 | 對應 `trajectory_sim.py` 的速度／高度時間步進及阻力功率能量積分。 | 

### 本專題的整合、修改與新增功能

1. 整合分級軌跡模型：將高度相關的大氣與重力模型、各級火箭資料、逐步飛行模擬及圖表輸出拆成模組，再由 `main.py` 串接。

2. 處理燃料與級間邊界：每一步更新燃料和火箭質量，燃料不足一個時間步時按剩餘量調整推力，燃盡後切換級數並從後續質量排除已分離級。

3. 建立可比較的驗證流程：使用真空解析解對照模擬速度，再在相同總起飛質量和酬載條件下比較不同級數。

4. 加入重量比例最佳化：逐一模擬二級火箭第一級質量比例的離散候選值，依模擬最高高度選出搜尋範圍中的最大值。

5. 計算阻力能量並視覺化：由阻力和速度求功率，以梯形法累積能量，再將軌跡資料輸出成圖表。