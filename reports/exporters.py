"""CSV and PDF export helpers for calculation summaries and material comparisons."""

from datetime import datetime
import io
import pandas as pd
from fpdf import FPDF

from materials.database import MATERIAL_CONDITION_DISCLAIMER


PRELIMINARY_REPORT_DISCLAIMER = (
    "PRELIMINARY DESIGN & EDUCATIONAL AID ONLY: Calculations use standard SI units and "
    "idealized assumptions. Actual engineering design requires checking fatigue, buckling, "
    "deflection, stress concentrations, exact alloy/grade, temper/heat treatment, operating "
    "conditions, applicable design codes, and formal engineering verification."
)


def _sanitize_pdf_text(text: str) -> str:
    """Replace common Unicode symbols with ASCII equivalents for built-in PDF fonts."""
    replacements = {
        "·": "*",
        "—": "-",
        "–": "-",
        "±": "+/-",
        "≥": ">=",
        "≤": "<=",
        "→": "->",
        "×": "x",
        "°": " deg ",
        "²": "^2",
        "³": "^3",
        "₀": "0",
        "₁": "1",
        "₂": "2",
        "σ": "sigma",
        "ε": "epsilon",
        "τ": "tau",
        "ω": "omega",
        "ρ": "rho",
        "π": "pi",
    }
    cleaned = str(text)
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)
    return cleaned.encode("latin-1", errors="replace").decode("latin-1")


def calculation_history_to_dataframe(history: list[dict[str, str]]) -> pd.DataFrame:
    """Convert session calculation history entries into a structured Pandas DataFrame."""
    columns = ["timestamp", "module", "inputs", "results", "interpretation"]
    if not history:
        return pd.DataFrame(columns=columns)
    df = pd.DataFrame(history)
    for col in columns:
        if col not in df.columns:
            df[col] = ""
    return df[columns].copy()


def build_calculations_csv(history: list[dict[str, str]]) -> str:
    """Generate a CSV string containing calculation history and a disclaimer header comment."""
    df = calculation_history_to_dataframe(history)
    buffer = io.StringIO()
    buffer.write(f"# {_sanitize_pdf_text(PRELIMINARY_REPORT_DISCLAIMER)}\n")
    df.to_csv(buffer, index=False)
    return buffer.getvalue()


def build_materials_csv(materials_df: pd.DataFrame) -> str:
    """Generate a CSV string of material comparison data with condition disclaimer."""
    buffer = io.StringIO()
    buffer.write(f"# {_sanitize_pdf_text(MATERIAL_CONDITION_DISCLAIMER)}\n")
    if materials_df is None or materials_df.empty:
        pd.DataFrame().to_csv(buffer, index=False)
    else:
        materials_df.to_csv(buffer, index=False)
    return buffer.getvalue()


def _write_wrapped_line(pdf: FPDF, text: str, line_height: float = 5.0) -> None:
    """Write a wrapped line across the full printable width safely."""
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(w=pdf.epw, h=line_height, text=_sanitize_pdf_text(text))


def _init_pdf_document(title: str) -> FPDF:
    """Create and configure a standard A4 portrait PDF report document."""
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(left=15, top=15, right=15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", style="B", size=14)
    _write_wrapped_line(pdf, title, line_height=7.5)

    pdf.set_font("Helvetica", style="", size=9)
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pdf.cell(
        w=0,
        h=6,
        text=_sanitize_pdf_text(f"Generated: {generated_at}"),
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(2)

    pdf.set_font("Helvetica", style="I", size=8.5)
    _write_wrapped_line(pdf, PRELIMINARY_REPORT_DISCLAIMER, line_height=4.5)
    pdf.ln(3)
    return pdf


def build_calculations_pdf_bytes(history: list[dict[str, str]]) -> bytes:
    """Generate a PDF byte payload summarizing recorded mechanical calculations."""
    pdf = _init_pdf_document("Smart Mechanical Design Assistant - Calculation Report")

    pdf.set_font("Helvetica", style="B", size=11)
    pdf.cell(
        w=0,
        h=7,
        text="Calculation Summary",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(1)

    if not history:
        pdf.set_font("Helvetica", style="", size=10)
        _write_wrapped_line(
            pdf, "No calculations were recorded in the current session.", line_height=5.5
        )
        return bytes(pdf.output())

    for idx, entry in enumerate(history, start=1):
        pdf.set_font("Helvetica", style="B", size=10)
        header = f"{idx}. {entry.get('module', 'Calculation')} ({entry.get('timestamp', '')})"
        _write_wrapped_line(pdf, header, line_height=5.5)

        pdf.set_font("Helvetica", style="", size=9.5)
        _write_wrapped_line(pdf, f"Inputs: {entry.get('inputs', '')}", line_height=5.0)
        _write_wrapped_line(pdf, f"Results: {entry.get('results', '')}", line_height=5.0)
        _write_wrapped_line(
            pdf, f"Interpretation: {entry.get('interpretation', '')}", line_height=5.0
        )
        pdf.ln(3)

    return bytes(pdf.output())


def build_materials_pdf_bytes(materials_df: pd.DataFrame) -> bytes:
    """Generate a PDF byte payload for engineering material comparison data."""
    pdf = _init_pdf_document("Smart Mechanical Design Assistant - Material Comparison Report")

    pdf.set_font("Helvetica", style="I", size=8.5)
    _write_wrapped_line(pdf, MATERIAL_CONDITION_DISCLAIMER, line_height=4.5)
    pdf.ln(3)

    pdf.set_font("Helvetica", style="B", size=11)
    pdf.cell(
        w=0,
        h=7,
        text="Material Properties Comparison (SI Units)",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(1)

    if materials_df is None or materials_df.empty:
        pdf.set_font("Helvetica", style="", size=10)
        _write_wrapped_line(
            pdf, "No material rows available for export.", line_height=5.5
        )
        return bytes(pdf.output())

    for idx, (_, row) in enumerate(materials_df.iterrows(), start=1):
        pdf.set_font("Helvetica", style="B", size=10)
        title_line = f"{idx}. {row.get('material_id', '')} - {row.get('grade', '')}"
        _write_wrapped_line(pdf, title_line, line_height=5.5)

        pdf.set_font("Helvetica", style="", size=9)
        props_line = (
            f"Family: {row.get('family', '')} | Condition: {row.get('condition', '')} | "
            f"Density: {row.get('density_kg_m3', '')} kg/m^3 | "
            f"E: {row.get('youngs_modulus_gpa', '')} GPa | "
            f"Yield: {row.get('yield_strength_mpa', '')} MPa | "
            f"UTS: {row.get('ultimate_tensile_strength_mpa', '')} MPa"
        )
        _write_wrapped_line(pdf, props_line, line_height=4.8)
        if "specific_uts_kn_m_per_kg" in row and pd.notna(row["specific_uts_kn_m_per_kg"]):
            _write_wrapped_line(
                pdf,
                f"Specific UTS: {float(row['specific_uts_kn_m_per_kg']):.3f} kN*m/kg",
                line_height=4.8,
            )
        pdf.ln(2.5)

    return bytes(pdf.output())