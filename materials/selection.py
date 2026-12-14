"""Material filtering and comparison helpers for preliminary engineering selection."""

import math
import pandas as pd

from materials.database import (
    MATERIAL_CONDITION_DISCLAIMER,
    get_materials_dataframe,
)


def _validate_optional_positive(value: float | None, name: str) -> float | None:
    """Validate an optional threshold so it is finite and strictly positive if provided."""
    if value is None:
        return None
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a valid number or None.") from exc

    if not math.isfinite(num) or num <= 0.0:
        raise ValueError(f"{name} must be a finite number greater than zero.")
    return num


def filter_materials(
    min_youngs_modulus_gpa: float | None = None,
    min_yield_strength_mpa: float | None = None,
    min_uts_mpa: float | None = None,
    max_density_kg_m3: float | None = None,
    families: list[str] | None = None,
    require_defined_yield: bool = True,
    df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Filter engineering materials based on preliminary SI requirements.

    Note: Preliminary screening only; verify grade, temper, and operating conditions.
    """
    e_min = _validate_optional_positive(min_youngs_modulus_gpa, "Minimum Young's modulus (GPa)")
    sy_min = _validate_optional_positive(min_yield_strength_mpa, "Minimum yield strength (MPa)")
    uts_min = _validate_optional_positive(min_uts_mpa, "Minimum UTS (MPa)")
    rho_max = _validate_optional_positive(max_density_kg_m3, "Maximum density (kg/m^3)")

    base_df = get_materials_dataframe() if df is None else df.copy()
    if base_df.empty:
        return base_df

    mask = pd.Series(True, index=base_df.index)

    if families:
        allowed = {str(fam) for fam in families}
        mask &= base_df["family"].isin(allowed)

    if e_min is not None:
        mask &= base_df["youngs_modulus_gpa"].notna() & (
            base_df["youngs_modulus_gpa"] >= e_min
        )

    if sy_min is not None:
        mask &= base_df["yield_strength_mpa"].notna() & (
            base_df["yield_strength_mpa"] >= sy_min
        )
    elif require_defined_yield:
        mask &= base_df["yield_strength_mpa"].notna()

    if uts_min is not None:
        mask &= base_df["ultimate_tensile_strength_mpa"].notna() & (
            base_df["ultimate_tensile_strength_mpa"] >= uts_min
        )

    if rho_max is not None:
        mask &= base_df["density_kg_m3"].notna() & (base_df["density_kg_m3"] <= rho_max)

    return base_df.loc[mask].reset_index(drop=True)


def compare_materials(
    material_ids: list[str] | None = None,
    sort_by: str = "yield_strength_mpa",
    ascending: bool = False,
    df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Return a comparison DataFrame of selected materials with derived specific strength."""
    base_df = get_materials_dataframe() if df is None else df.copy()
    if base_df.empty:
        return base_df

    if material_ids is not None:
        if len(material_ids) == 0:
            return base_df.iloc[0:0].copy()
        selected_df = base_df[base_df["material_id"].isin(material_ids)].copy()
    else:
        selected_df = base_df.copy()

    if selected_df.empty:
        return selected_df

    # Specific UTS in kN*m/kg = (UTS_MPa * 1e6 Pa) / (density_kg_m3) / 1000
    selected_df["specific_uts_kn_m_per_kg"] = (
        selected_df["ultimate_tensile_strength_mpa"] * 1e3
    ) / selected_df["density_kg_m3"]

    allowed_sort_cols = {
        "density_kg_m3",
        "youngs_modulus_gpa",
        "yield_strength_mpa",
        "ultimate_tensile_strength_mpa",
        "specific_uts_kn_m_per_kg",
    }
    if sort_by not in allowed_sort_cols:
        raise ValueError(
            f"Unsupported sort_by column '{sort_by}'. Choose from {sorted(allowed_sort_cols)}."
        )

    return selected_df.sort_values(
        by=sort_by, ascending=ascending, na_position="last"
    ).reset_index(drop=True)


def get_selection_disclaimer() -> str:
    """Return the condition and preliminary-design disclaimer for material selection."""
    return MATERIAL_CONDITION_DISCLAIMER