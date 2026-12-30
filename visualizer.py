import numpy as np
import matplotlib.pyplot as plt

def plot_stage_comparison(names, all_results, save_path="fig1_stage_comparison.png"):
    """圖 1：比較單級、二級、三級火箭的高度與速度時間曲線"""
    colors = ["tab:blue", "tab:green", "tab:red"]
    plt.figure(figsize=(12, 5))

    # 左圖：高度 vs. 時間
    plt.subplot(1, 2, 1)
    for i in range(len(names)):
        res = all_results[i]
        plt.plot(res["t"], res["h"] / 1000.0, color=colors[i], linewidth=2, label=names[i])
        plt.scatter(res["sep_times"], res["sep_alts"] / 1000.0,
                    color=colors[i], edgecolor="black", zorder=5)
    plt.title("Altitude vs. Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Altitude (km)")
    plt.grid(True, alpha=0.3, linestyle="--")
    plt.legend()

    # 右圖：速度 vs. 時間
    plt.subplot(1, 2, 2)
    for i in range(len(names)):
        res = all_results[i]
        plt.plot(res["t"], res["v"] / 1000.0, color=colors[i], linewidth=2, label=names[i])
        plt.scatter(res["sep_times"], res["sep_vels"] / 1000.0,
                    color=colors[i], edgecolor="black", zorder=5)
    plt.title("Velocity vs. Time")
    plt.xlabel("Time (s)")
    plt.ylabel("Velocity (km/s)")
    plt.grid(True, alpha=0.3, linestyle="--")
    plt.legend()

    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()


def plot_fuel_optimization(f1_pct_arr, alt_km_arr, best_f1, best_alt,
                           save_path="fig2_fuel_allocation.png"):
    """圖 2：二級火箭第一級比例 f1 與最高飛行高度的最佳化曲線"""
    plt.figure(figsize=(8, 5))
    plt.plot(f1_pct_arr, alt_km_arr, "o-", linewidth=2, markersize=4)
    plt.scatter([best_f1], [best_alt], color="red", s=90, zorder=5,
                label=f"Best: f1={best_f1}% ({best_alt:.1f} km)")
    plt.axvline(best_f1, color="red", linestyle="--", alpha=0.6)
    plt.title("2-Stage Rocket Fuel Allocation Optimization")
    plt.xlabel("Stage 1 Mass Ratio f1 (%)")
    plt.ylabel("Max Altitude (km)")
    plt.grid(True, alpha=0.3, linestyle="--")
    plt.legend()
    plt.tight_layout()
    plt.savefig(save_path, dpi=150)
    plt.close()