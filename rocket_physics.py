import numpy as np 
G0 = 9.80665            # 海平面重力加速度 (m/s^2)
R_EARTH = 6371000.0     # 地球半徑 (m)
RHO_0 = 1.225           # 海平面空氣密度 (kg/m^3)
H_SCALE = 8500.0        # 大氣標尺高度 (m)


def get_air_density(h):
    """計算海拔高度 h (m) 的空氣密度 (kg/m^3)"""
    if h < 0:
        return RHO_0
    return RHO_0 * np.exp(-h / H_SCALE)


def get_gravity(h):
    """計算海拔高度 h (m) 的重力加速度 (m/s^2)"""
    if h < 0:
        h = 0.0
    return G0 * (R_EARTH / (R_EARTH + h)) ** 2


def calc_exact_delta_v(stage_dry, stage_prop, stage_ve, payload_mass):
    """
    理想真空下的齊奧爾科夫斯基火箭方程式（標準答案，用來驗證程式）
    Δv = Σ ve * ln(m0 / mf)
    """
    total_dv = 0.0
    num_stages = len(stage_dry)

    for i in range(num_stages):
        upper_mass = payload_mass + np.sum(stage_dry[i + 1:]) + np.sum(stage_prop[i + 1:])
        m0 = stage_dry[i] + stage_prop[i] + upper_mass  # 點火時總重
        mf = stage_dry[i] + upper_mass                  # 燒光時總重
        ve = stage_ve[i]                                # 噴氣速度 (m/s)

        total_dv = total_dv + ve * np.log(m0 / mf)

    return float(total_dv)