"""Factor of safety, torque/power/speed, and preliminary solid shaft sizing (SI units)."""

import math
import numpy as np


def _validate_positive(value: float, name: str, allow_zero: bool = False) -> float:
    """Validate that input is finite and satisfies positivity rules."""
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


def calculate_factor_of_safety(
    strength_limit_pa: float,
    working_stress_pa: float,
) -> dict[str, float | str]:
    """Calculate static Factor of Safety (FoS = strength_limit / working_stress).

    Assumptions: Preliminary static stress comparison; does not capture fatigue,
    stress concentrations, buckling, impact, or environmental degradation.
    """
    strength_limit = _validate_positive(
        strength_limit_pa, "Strength limit (Pa)", allow_zero=False
    )
    working_stress = _validate_positive(
        working_stress_pa, "Working stress (Pa)", allow_zero=False
    )

    fos = float(strength_limit / working_stress)

    if fos < 1.0:
        status = "Unsafe / Exceeds limit under idealized static check"
        meaning = (
            f"Factor of Safety is {fos:.3g} (< 1.0), meaning working stress exceeds the specified "
            "strength limit under this simplified check."
        )
    elif fos < 1.5:
        status = "Low preliminary margin"
        meaning = (
            f"Factor of Safety is {fos:.3g}, offering a slim margin; verify load uncertainties, "
            "fatigue, and design codes carefully."
        )
    else:
        status = "Moderate-to-high preliminary margin"
        meaning = (
            f"Factor of Safety is {fos:.3g}, indicating {fos:.3g}x margin against the specified "
            "strength limit under idealized static loading."
        )

    return {
        "factor_of_safety": fos,
        "status": status,
        "interpretation": meaning,
    }


def calculate_torque_power_speed(
    torque_nm: float | None = None,
    power_w: float | None = None,
    speed_rpm: float | None = None,
) -> dict[str, float | str]:
    """Compute the missing variable among torque (N*m), power (W), and speed (rpm).

    Provide any two of the three parameters (with speed_rpm > 0 when computing power/torque).
    Assumptions: Steady-state rotational operation with idealized power transmission.
    """
    provided = {
        "torque": torque_nm is not None,
        "power": power_w is not None,
        "speed": speed_rpm is not None,
    }
    count = sum(provided.values())
    if count != 2:
        raise ValueError(
            "Provide exactly two of torque_nm, power_w, and speed_rpm (set the third to None)."
        )

    if torque_nm is not None:
        t_val = _validate_positive(torque_nm, "Torque (N*m)", allow_zero=True)
    if power_w is not None:
        p_val = _validate_positive(power_w, "Power (W)", allow_zero=True)
    if speed_rpm is not None:
        n_val = _validate_positive(speed_rpm, "Rotational speed (rpm)", allow_zero=False)

    if torque_nm is None:
        omega = float(2.0 * np.pi * n_val / 60.0)
        t_out = float(p_val / omega)
        p_out = p_val
        n_out = n_val
    elif power_w is None:
        omega = float(2.0 * np.pi * n_val / 60.0)
        p_out = float(t_val * omega)
        t_out = t_val
        n_out = n_val
    else:
        if t_val <= 0.0:
            raise ValueError("Torque (N*m) must be greater than zero when computing speed from power.")
        omega = float(p_val / t_val)
        n_out = float(omega * 60.0 / (2.0 * np.pi))
        t_out = t_val
        p_out = p_val

    interpretation = (
        f"At {n_out:.4g} rpm ({omega:.4g} rad/s), a torque of {t_out:.4g} N*m corresponds to "
        f"a transmitted power of {p_out:.4g} W ({p_out / 1000.0:.4g} kW)."
    )

    return {
        "torque_nm": t_out,
        "power_w": p_out,
        "power_kw": p_out / 1000.0,
        "speed_rpm": n_out,
        "angular_velocity_rad_s": omega,
        "interpretation": interpretation,
    }


def calculate_min_shaft_diameter(
    torque_nm: float,
    allowable_shear_stress_pa: float,
) -> dict[str, float | str]:
    """Calculate preliminary minimum solid circular shaft diameter under pure torsion.

    Formula: d_min = (16 * T / (pi * tau_allow))^(1/3)
    Assumptions: Solid circular shaft, uniform pure torsion, no bending/axial/fatigue/keyway factors.
    """
    torque = _validate_positive(torque_nm, "Torque (N*m)", allow_zero=False)
    tau_allow = _validate_positive(
        allowable_shear_stress_pa, "Allowable shear stress (Pa)", allow_zero=False
    )

    diameter_m = float(np.cbrt((16.0 * torque) / (np.pi * tau_allow)))
    diameter_mm = diameter_m * 1000.0

    interpretation = (
        f"For a preliminary pure-torsion check at {torque:.4g} N*m and allowable shear stress "
        f"{tau_allow / 1e6:.4g} MPa, the minimum solid shaft diameter is {diameter_mm:.3f} mm "
        f"({diameter_m:.5g} m). Verify bending, fatigue, keyways, and deflection before final design."
    )

    return {
        "min_diameter_m": diameter_m,
        "min_diameter_mm": diameter_mm,
        "interpretation": interpretation,
    }