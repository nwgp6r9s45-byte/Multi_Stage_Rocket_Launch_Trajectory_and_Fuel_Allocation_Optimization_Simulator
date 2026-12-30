import numpy as np
from rocket_physics import G0
from rocket_physics import get_air_density
from rocket_physics import get_gravity

def simulate_rocket(stage_dry, stage_prop, stage_thrust, stage_ve,
                    payload_mass, diameter=3.0, cd=0.30, dt=0.1, vacuum=False):
    # 迎風截面積 A = π * r^2
    radius = diameter / 2.0
    area = np.pi * radius ** 2
    
    prop_left = stage_prop.copy()
    num_stages = len(stage_dry)
    now_stage = 0   # 目前燒到第幾級（0 = 第一級）

    t = 0.0
    h = 0.0
    v = 0.0

    t_list = []
    h_list = []
    v_list = []
    drag_list = []    # 空氣阻力大小 (N)
    sep_times = []    # 級間分離時間 (s)
    sep_alts = []     # 級間分離高度 (m)
    sep_vels = []     # 級間分離速度 (m/s)

    while t <= 2000.0:
        # 1. 目前總重量（酬載 + 還沒丟掉的每一級）
        total_mass = payload_mass + np.sum(stage_dry[now_stage:]) + np.sum(prop_left[now_stage:])

        # 2. 算推力並扣除這 dt 秒燒掉的燃料
        if now_stage < num_stages:
            if prop_left[now_stage] > 0:
                thrust_max = stage_thrust[now_stage]
                ve = stage_ve[now_stage]
                mdot = thrust_max / ve  # 由 F = mdot * ve 算出每秒燒幾公斤燃料

                if prop_left[now_stage] >= mdot * dt:
                    burn = mdot * dt
                    thrust_now = thrust_max
                else:
                    # 燃料不夠燒滿一步，就把剩下的燒完並按比例縮小推力
                    burn = prop_left[now_stage]
                    thrust_now = thrust_max * (burn / (mdot * dt))

                prop_left[now_stage] = prop_left[now_stage] - burn
            else:
                # 這一級燒完了 → 記錄分離點並丟掉空油箱
                if now_stage < num_stages - 1:
                    sep_times.append(t)
                    sep_alts.append(h)
                    sep_vels.append(v)
                now_stage = now_stage + 1
                continue
        else:
            # 所有級數都燒完，關機慣性滑行
            thrust_now = 0.0

        # 3. 查空氣密度與重力（真空驗證模式時設成 0）
        if vacuum:
            rho = 0.0
            g = 0.0
        else:
            rho = get_air_density(h)
            g = get_gravity(h)

        # 4. 套用牛頓第二定律算加速度與過載
        q_dyn = 0.5 * rho * v * abs(v)
        f_drag = q_dyn * cd * area
        f_grav = total_mass * g
        a = (thrust_now - f_drag - f_grav) / total_mass

        if h <= 0 and v <= 0 and a < 0:
            a = 0.0
            v = 0.0

        # 5. 記錄目前這一步的結果
        t_list.append(t)
        h_list.append(h)
        v_list.append(v)
        drag_list.append(abs(f_drag))

        # 6. 所有燃料燒完且到達最高點開始下墜（v < 0），結束模擬
        if now_stage >= num_stages:
            if v < 0:
                break

        # 7. 尤拉法更新下一刻的速度、高度與時間
        v_old = v
        v = v + a * dt
        h = h + v_old * dt
        if h < 0:
            h = 0.0
        t = t + dt

    # 統一轉成 NumPy 陣列
    t_arr = np.array(t_list)
    h_arr = np.array(h_list)
    v_arr = np.array(v_list)
    drag_arr = np.array(drag_list)

    # 梯形積分計算克服空氣阻力損耗的總能量 (J)
    drag_power = drag_arr * np.abs(v_arr)
    drag_energy = float(np.sum(0.5 * (drag_power[:-1] + drag_power[1:]) * dt))

    return {
        "t": t_arr,
        "h": h_arr,
        "v": v_arr,
        "drag": drag_arr,
        "sep_times": np.array(sep_times),
        "sep_alts": np.array(sep_alts),
        "sep_vels": np.array(sep_vels),
        "max_h": float(np.max(h_arr)),
        "max_v": float(np.max(v_arr)),
        "drag_energy": drag_energy,
    }