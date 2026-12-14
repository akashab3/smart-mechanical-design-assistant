import pytest
from materials import compare_materials, filter_materials, get_selection_disclaimer


def test_filter_and_compare_materials() -> None:
    # Lightweight high-yield filter -> should select 6061-T6 Aluminium
    light_strong = filter_materials(
        min_yield_strength_mpa=250.0,
        max_density_kg_m3=3000.0,
    )
    assert len(light_strong) == 1
    assert light_strong.loc[0, "material_id"] == "aluminum_6061_t6"

    # Include cast iron when yield strength isn't required and UTS >= 200 MPa
    with_cast_iron = filter_materials(
        min_uts_mpa=200.0,
        require_defined_yield=False,
    )
    assert "cast_iron_a48_cl30" in set(with_cast_iron["material_id"])

    comp = compare_materials(
        material_ids=["mild_steel_a36", "aluminum_6061_t6"],
        sort_by="specific_uts_kn_m_per_kg",
        ascending=False,
    )
    assert len(comp) == 2
    assert "specific_uts_kn_m_per_kg" in comp.columns
    assert len(get_selection_disclaimer()) > 20

    with pytest.raises(ValueError):
        filter_materials(max_density_kg_m3=-10.0)