from materials import compare_materials
from reports import (
    build_calculations_csv,
    build_calculations_pdf_bytes,
    build_materials_csv,
    build_materials_pdf_bytes,
)


def test_csv_and_pdf_exports() -> None:
    sample_history = [
        {
            "timestamp": "2026-12-14 18:00:00",
            "module": "Basic Shaft Design (Torsion)",
            "inputs": "T=500 N*m, tau_allow=60 MPa",
            "results": "d_min=34.882 mm",
            "interpretation": "Preliminary minimum shaft diameter is 34.882 mm.",
        }
    ]
    calc_csv = build_calculations_csv(sample_history)
    assert "Basic Shaft Design (Torsion)" in calc_csv
    assert "d_min=34.882 mm" in calc_csv

    calc_pdf = build_calculations_pdf_bytes(sample_history)
    assert isinstance(calc_pdf, bytes)
    assert calc_pdf.startswith(b"%PDF")

    mat_df = compare_materials(sort_by="yield_strength_mpa", ascending=False)
    mat_csv = build_materials_csv(mat_df)
    assert "aluminum_6061_t6" in mat_csv

    mat_pdf = build_materials_pdf_bytes(mat_df)
    assert isinstance(mat_pdf, bytes)
    assert mat_pdf.startswith(b"%PDF")