"""Engineering material database with representative SI properties (preliminary reference)."""

import pandas as pd


MATERIAL_CONDITION_DISCLAIMER = (
    "Material properties are representative textbook/handbook reference values for standard "
    "grades in typical conditions and are for preliminary educational/design use only. Actual "
    "properties depend heavily on exact grade/alloy, temper, heat treatment, manufacturing route, "
    "section size, surface condition, and operating temperature or environment."
)

# Representative SI values for preliminary comparison:
# density_kg_m3: kg/m^3
# youngs_modulus_gpa: GPa (1 GPa = 1e9 Pa)
# yield_strength_mpa: MPa (1 MPa = 1e6 Pa); None where tensile yield point is not applicable
# ultimate_tensile_strength_mpa: MPa (1 MPa = 1e6 Pa)
MATERIALS_DATA: list[dict[str, object]] = [
    {
        "material_id": "mild_steel_a36",
        "family": "Mild Steel",
        "grade": "ASTM A36 (Representative Low-Carbon Structural Steel)",
        "condition": "Hot-rolled as-supplied",
        "density_kg_m3": 7850.0,
        "youngs_modulus_gpa": 200.0,
        "yield_strength_mpa": 250.0,
        "ultimate_tensile_strength_mpa": 400.0,
        "notes": "Common structural and general fabrication steel; ductile and readily weldable.",
    },
    {
        "material_id": "stainless_steel_304",
        "family": "Stainless Steel",
        "grade": "AISI 304 / UNS S30400 (Austenitic)",
        "condition": "Annealed typical",
        "density_kg_m3": 7900.0,
        "youngs_modulus_gpa": 193.0,
        "yield_strength_mpa": 215.0,
        "ultimate_tensile_strength_mpa": 505.0,
        "notes": "Good corrosion resistance and high ductility; work-hardens during forming.",
    },
    {
        "material_id": "aluminum_6061_t6",
        "family": "Aluminium Alloys",
        "grade": "AA 6061-T6 (Al-Mg-Si Alloy)",
        "condition": "Solution heat-treated and artificially aged (T6)",
        "density_kg_m3": 2700.0,
        "youngs_modulus_gpa": 69.0,
        "yield_strength_mpa": 276.0,
        "ultimate_tensile_strength_mpa": 310.0,
        "notes": "Lightweight alloy with favorable strength-to-weight ratio and good corrosion resistance.",
    },
    {
        "material_id": "cast_iron_a48_cl30",
        "family": "Cast Iron",
        "grade": "ASTM A48 Class 30 (Gray Cast Iron)",
        "condition": "As-cast",
        "density_kg_m3": 7150.0,
        "youngs_modulus_gpa": 105.0,
        "yield_strength_mpa": None,
        "ultimate_tensile_strength_mpa": 207.0,
        "notes": "Brittle in tension with good vibration damping and castability; much higher compressive strength.",
    },
    {
        "material_id": "copper_alloy_c36000",
        "family": "Copper Alloys",
        "grade": "C36000 Free-Machining Brass (Cu-Zn-Pb)",
        "condition": "Half-hard / standard bar",
        "density_kg_m3": 8500.0,
        "youngs_modulus_gpa": 97.0,
        "yield_strength_mpa": 310.0,
        "ultimate_tensile_strength_mpa": 390.0,
        "notes": "High machinability and good electrical/thermal conductivity; verify suitability for potable/corrosive service.",
    },
]


def get_materials_dataframe() -> pd.DataFrame:
    """Return a copy of the engineering materials database as a Pandas DataFrame."""
    df = pd.DataFrame(MATERIALS_DATA)
    df["youngs_modulus_pa"] = df["youngs_modulus_gpa"] * 1e9
    df["yield_strength_pa"] = df["yield_strength_mpa"] * 1e6
    df["ultimate_tensile_strength_pa"] = df["ultimate_tensile_strength_mpa"] * 1e6
    return df


def list_material_families() -> list[str]:
    """Return unique material family names in order of appearance."""
    df = get_materials_dataframe()
    return [str(fam) for fam in df["family"].drop_duplicates().tolist()]


def get_material_by_id(material_id: str) -> dict[str, object]:
    """Retrieve a single material record by its material_id, or raise KeyError."""
    for record in MATERIALS_DATA:
        if record["material_id"] == material_id:
            return dict(record)
    raise KeyError(f"Unknown material_id: '{material_id}'")