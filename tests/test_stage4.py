import pytest
from materials import (
    MATERIAL_CONDITION_DISCLAIMER,
    get_material_by_id,
    get_materials_dataframe,
    list_material_families,
)


def test_material_database() -> None:
    families = list_material_families()
    assert families == [
        "Mild Steel",
        "Stainless Steel",
        "Aluminium Alloys",
        "Cast Iron",
        "Copper Alloys",
    ]

    df = get_materials_dataframe()
    assert len(df) == 5
    for col in [
        "family",
        "grade",
        "density_kg_m3",
        "youngs_modulus_gpa",
        "yield_strength_mpa",
        "ultimate_tensile_strength_mpa",
    ]:
        assert col in df.columns

    al6061 = get_material_by_id("aluminum_6061_t6")
    assert al6061["density_kg_m3"] == 2700.0
    assert al6061["youngs_modulus_gpa"] == 69.0
    assert len(MATERIAL_CONDITION_DISCLAIMER) > 20

    with pytest.raises(KeyError):
        get_material_by_id("nonexistent_alloy")