from calculations import (
    calculate_factor_of_safety,
    calculate_min_shaft_diameter,
    calculate_normal_stress_strain,
    calculate_torque_power_speed,
    calculate_youngs_modulus,
)


def test_stage3_calculations() -> None:
    r1 = calculate_normal_stress_strain(50000.0, 0.0005, 0.5, 0.00025)
    assert round(float(r1["stress_mpa"]), 4) == 100.0
    assert round(float(r1["strain"]), 6) == 0.0005

    r2 = calculate_youngs_modulus(float(r1["stress_pa"]), float(r1["strain"]))
    assert round(float(r2["youngs_modulus_gpa"]), 4) == 200.0

    r3 = calculate_factor_of_safety(250e6, 100e6)
    assert round(float(r3["factor_of_safety"]), 4) == 2.5

    r4 = calculate_torque_power_speed(torque_nm=None, power_w=10000.0, speed_rpm=1500.0)
    assert round(float(r4["torque_nm"]), 2) == 63.66

    r5 = calculate_min_shaft_diameter(500.0, 60e6)
    assert round(float(r5["min_diameter_mm"]), 2) == 34.88