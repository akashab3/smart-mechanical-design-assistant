"""Normal stress, normal strain, and Young's modulus calculations (SI units)."""

import math
import numpy as np


def _validate_positive_finite(value: float, name: str, allow_zero: bool = False) -> float:
    """Validate that a numeric input is finite and meets positivity constraints."""
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a valid number.") from exc

    if not math.isfinite(num):
        raise ValueError(f"{name} must be a finite number.")

    if allow_zero:
        if num < 0.0:
            raise ValueError(f"{name} cannot be negative.")
    else:
        if num <= 0.0:
            raise ValueError(f"{name} must be greater than zero.")

    return num


def calculate_normal_stress_strain(
    force_n: float,
    area_m2: float,
    original_length_m: float,
    delta_length_m: float,
) -> dict[str, float | str]:
    """Calculate normal stress (Pa, MPa), normal strain (dimensionless), and interpretation.

    Assumptions: Uniform axial stress over cross-sectional area A and small axial deformation.
    """
    force = _validate_positive_finite(force_n, "Axial force (N)", allow_zero=True)
    area = _validate_positive_finite(area_m2, "Cross-sectional area (m^2)", allow_zero=False)
    length_0 = _validate_positive_finite(
        original_length_m, "Original length (m)", allow_zero=False
    )

    try:
        delta_l = float(delta_length_m)
    except (TypeError, ValueError) as exc:
        raise ValueError("Change in length (m) must be a valid number.") from exc

    if not math.isfinite(delta_l):
        raise ValueError("Change in length (m) must be a finite number.")

    stress_pa = float(force / area)
    stress_mpa = stress_pa / 1e6
    strain = float(delta_l / length_0)

    if delta_l > 0:
        loading_mode = "tensile elongation"
    elif delta_l < 0:
        loading_mode = "compressive contraction"
    else:
        loading_mode = "zero axial deformation"

    interpretation = (
        f"Under an axial load of {force:.3g} N over {area:.3g} m^2, the preliminary normal stress "
        f"is {stress_mpa:.4g} MPa ({stress_pa:.4g} Pa) with a normal strain of {strain:.4g} "
        f"({strain * 100:.4g}%), corresponding to {loading_mode}."
    )

    return {
        "stress_pa": stress_pa,
        "stress_mpa": stress_mpa,
        "strain": strain,
        "strain_percent": strain * 100.0,
        "interpretation": interpretation,
    }


def calculate_youngs_modulus(
    stress_pa: float,
    strain: float,
) -> dict[str, float | str]:
    """Calculate Young's modulus E (Pa, GPa) from normal stress and normal strain.

    Assumptions: Material operates in its linear elastic regime (Hooke's law) at uniform temperature.
    """
    stress = _validate_positive_finite(stress_pa, "Normal stress (Pa)", allow_zero=True)

    try:
        eps = float(strain)
    except (TypeError, ValueError) as exc:
        raise ValueError("Normal strain must be a valid number.") from exc

    if not math.isfinite(eps):
        raise ValueError("Normal strain must be a finite number.")
    if abs(eps) <= 1e-15:
        raise ValueError("Normal strain must be non-zero to compute Young's modulus.")

    modulus_pa = float(np.abs(stress / eps))
    modulus_gpa = modulus_pa / 1e9

    if modulus_gpa >= 150.0:
        stiffness_note = "relatively high stiffness (typical of steels/refractory alloys)"
    elif modulus_gpa >= 50.0:
        stiffness_note = "moderate stiffness (typical of aluminium or copper alloys)"
    else:
        stiffness_note = "lower stiffness (typical of polymers/elastomers or specialized alloys)"

    interpretation = (
        f"The apparent Young's modulus is {modulus_gpa:.4g} GPa ({modulus_pa:.4g} Pa), indicating "
        f"{stiffness_note} assuming linear elastic behavior."
    )

    return {
        "youngs_modulus_pa": modulus_pa,
        "youngs_modulus_gpa": modulus_gpa,
        "interpretation": interpretation,
    }