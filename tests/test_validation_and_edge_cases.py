import math
import pandas as pd
import pytest

from calculations import (
    calculate_factor_of_safety,
    calculate_min_shaft_diameter,
    calculate_normal_stress_strain,
    calculate_torque_power_speed,
    calculate_youngs_modulus,
)
from materials import compare_materials, filter_materials
from reports import (
    build_calculations_csv,
    build_calculations_pdf_bytes,
    build_materials_csv,
    build_materials_pdf_bytes,
)


def test_stress_strain_and_youngs_modulus_validation() -> None:
    # Compressive contraction (negative delta_L) is valid and produces negative strain
    comp = calculate_normal_stress_strain(
        force_n=20000.0,
        area_m2=0.001,
        original_length_m=1.0,
        delta_length_m=-0.0005,
    )
    assert float(comp["stress_mpa"]) == pytest.approx(20.0)
    assert float(comp["strain"]) == pytest.approx(-0.0005)

    ym = calculate_youngs_modulus(stress_pa=20e6, strain=-0.0005)
    assert float(ym["youngs_modulus_gpa"]) == pytest.approx(40.0)

    # Zero area, zero original length, negative force, or zero strain must raise ValueError
    with pytest.raises(ValueError):
        calculate_normal_stress_strain(1000.0, 0.0, 1.0, 0.001)
    with pytest.raises(ValueError):
        calculate_normal_stress_strain(1000.0, 0.001, 0.0, 0.001)
    with pytest.raises(ValueError):
        calculate_normal_stress_strain(-1000.0, 0.001, 1.0, 0.001)
    with pytest.raises(ValueError):
        calculate_normal_stress_strain(1000.0, 0.001, 1.0, math.nan)
    with pytest.raises(ValueError):
        calculate_youngs_modulus(100e6, 0.0)


def test_fos_torque_power_speed_and_shaft_validation() -> None:
    fos_low = calculate_factor_of_safety(strength_limit_pa=120e6, working_stress_pa=150e6)
    assert float(fos_low["factor_of_safety"]) == pytest.approx(0.8)

    # Solve for power when torque and speed are given
    res_p = calculate_torque_power_speed(torque_nm=100.0, power_w=None, speed_rpm=1200.0)
    assert float(res_p["power_w"]) == pytest.approx(100.0 * (2.0 * math.pi * 1200.0 / 60.0))

    # Solve for speed when torque and power are given
    res_n = calculate_torque_power_speed(torque_nm=100.0, power_w=10000.0, speed_rpm=None)
    assert float(res_n["speed_rpm"]) > 0.0

    # Must provide exactly two known values
    with pytest.raises(ValueError):
        calculate_torque_power_speed(torque_nm=100.0, power_w=None, speed_rpm=None)
    with pytest.raises(ValueError):
        calculate_torque_power_speed(torque_nm=100.0, power_w=1000.0, speed_rpm=1000.0)

    # Shaft sizing validation
    with pytest.raises(ValueError):
        calculate_min_shaft_diameter(0.0, 60e6)
    with pytest.raises(ValueError):
        calculate_min_shaft_diameter(500.0, -60e6)


def test_material_edge_cases_and_empty_exports() -> None:
    # Over-restrictive filter returns empty DataFrame without raising
    none_df = filter_materials(min_youngs_modulus_gpa=9999.0)
    assert none_df.empty

    with pytest.raises(ValueError):
        compare_materials(sort_by="invalid_column_name")

    empty_csv = build_calculations_csv([])
    assert "PRELIMINARY DESIGN" in empty_csv

    empty_pdf = build_calculations_pdf_bytes([])
    assert empty_pdf.startswith(b"%PDF")

    empty_mat_csv = build_materials_csv(pd.DataFrame())
    assert len(empty_mat_csv) > 0

    empty_mat_pdf = build_materials_pdf_bytes(pd.DataFrame())
    assert empty_mat_pdf.startswith(b"%PDF")