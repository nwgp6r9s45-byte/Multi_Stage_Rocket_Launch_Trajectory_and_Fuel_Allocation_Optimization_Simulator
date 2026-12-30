import numpy as np
from rocket_physics import G0

def make_rocket(total_mass, payload_mass, fractions, struct_ratio=0.10):
    """
    total_mass: 起飛總重 (kg)
    payload_mass: 衛星酬載重量 (kg)
    fractions: 每一級佔可用重量的比例，例如 [0.75, 0.25]
    struct_ratio: 空燃料桶佔該級總重的比例（預設 10%）
    """
    avail_mass = total_mass - payload_mass
    n = len(fractions)

    stage_dry = []      # 每一級的空重 (kg)
    stage_prop = []     # 每一級的燃料重 (kg)
    stage_thrust = []   # 每一級的推力 (N)
    stage_ve = []       # 每一級的噴氣速度 (m/s)

    remaining_mass = total_mass
    for i in range(n):
        stage_total = avail_mass * fractions[i]
        dry = stage_total * struct_ratio
        prop = stage_total * (1.0 - struct_ratio)

        ve = 2850.0 + 250.0 * i         # 噴氣速度 (m/s)，越往高空引擎噴得越快
        twr = 1.5 - 0.15 * i            # 推重比（需 > 1 才飛得起來）
        thrust = twr * remaining_mass * G0

        stage_dry.append(dry)
        stage_prop.append(prop)
        stage_thrust.append(thrust)
        stage_ve.append(ve)

        remaining_mass = remaining_mass - stage_total

    return (
        np.array(stage_dry),
        np.array(stage_prop),
        np.array(stage_thrust),
        np.array(stage_ve),
    )