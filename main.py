import numpy as np
from visualizer import plot_stage_comparison
from visualizer import plot_fuel_optimization
from rocket_physics import calc_exact_delta_v
from stage import make_rocket
from trajectory_sim import simulate_rocket
def main():
    TOTAL_MASS = 100000.0    # 總起飛重量：100 噸
    PAYLOAD_MASS = 2000.0    # 衛星酬載：2 噸

    print("=" * 60)
    print(" 多級火箭發射軌跡與燃料最佳化模擬器（噴氣速度版）")
    print("=" * 60)

    # --- 任務 1：用理想真空公式驗證程式 ---
    d2, p2, th2, ve2 = make_rocket(TOTAL_MASS, PAYLOAD_MASS, [0.75, 0.25])
    dv_exact = calc_exact_delta_v(d2, p2, ve2, PAYLOAD_MASS)
    vac_res = simulate_rocket(d2, p2, th2, ve2, PAYLOAD_MASS, dt=0.05, vacuum=True)
    dv_sim = vac_res["max_v"]
    error_pct = abs(dv_sim - dv_exact) / dv_exact * 100.0

    print("\n[1] 真空解析解驗證：")
    print(f"    理論 Δv = {dv_exact:.2f} m/s")
    print(f"    模擬 Δv = {dv_sim:.2f} m/s")
    print(f"    相對誤差 = {error_pct:.4f} %")

    # --- 任務 2：比較單級、二級、三級火箭 ---
    names = ["1-Stage", "2-Stage", "3-Stage"]
    frac_list = [[1.0], [0.75, 0.25], [0.65, 0.25, 0.10]]
    all_results = []

    print("\n[2] 固定 100 噸總重，比較不同級數：")
    for i in range(len(names)):
        dr, pr, th, ve = make_rocket(TOTAL_MASS, PAYLOAD_MASS, frac_list[i])
        res = simulate_rocket(dr, pr, th, ve, PAYLOAD_MASS)
        all_results.append(res)
        print(
            f"    {names[i]} -> 最高高度 = {res['max_h']/1000:.2f} km, "
            f"最大速度 = {res['max_v']/1000:.2f} km/s, "
            f"阻力損耗 = {res['drag_energy']/1e9:.2f} GJ"
        )

    # --- 任務 3：掃描二級火箭的第一級比例 f1（45% ~ 95%） ---
    f1_pct_arr = np.arange(45, 96)
    alt_km_list = []

    for pct in f1_pct_arr:
        f1 = pct / 100.0
        f2 = 1.0 - f1
        dr, pr, th, ve = make_rocket(TOTAL_MASS, PAYLOAD_MASS, [f1, f2])
        res = simulate_rocket(dr, pr, th, ve, PAYLOAD_MASS)
        alt_km_list.append(res["max_h"] / 1000.0)

    alt_km_arr = np.array(alt_km_list)
    best_idx = np.argmax(alt_km_arr)
    best_f1 = int(f1_pct_arr[best_idx])
    best_alt = float(alt_km_arr[best_idx])

    print("\n[3] 二級火箭最佳燃料分配比例：")
    print(f"    最佳第一級比例 f1 = {best_f1} %, 第二級比例 f2 = {100 - best_f1} %")
    print(f"    最高飛行高度      = {best_alt:.2f} km")

    # --- 任務 4：呼叫 visualizer.py 畫出兩張分析圖 ---
    plot_stage_comparison(names, all_results)
    plot_fuel_optimization(f1_pct_arr, alt_km_arr, best_f1, best_alt)

    print("\n[完成] 已產生兩張圖表：")
    print("    fig1_stage_comparison.png")
    print("    fig2_fuel_allocation.png")

if __name__ == "__main__":
    main()
