from datetime import datetime
import streamlit as st

from calculations import (
    calculate_factor_of_safety,
    calculate_min_shaft_diameter,
    calculate_normal_stress_strain,
    calculate_torque_power_speed,
    calculate_youngs_modulus,
)
from materials import (
    MATERIAL_CONDITION_DISCLAIMER,
    compare_materials,
    filter_materials,
    get_materials_dataframe,
    list_material_families,
)
from reports import (
    build_calculations_csv,
    build_calculations_pdf_bytes,
    build_materials_csv,
    build_materials_pdf_bytes,
    calculation_history_to_dataframe,
)
from ui_charts import build_material_bar_chart


APP_TITLE = "Smart Mechanical Design Assistant"
APP_SUBTITLE = (
    "Interactive Engineering Calculation and Material Selection "
    "(Preliminary Design & Educational Aid)"
)


def inject_dashboard_styles() -> None:
    """Apply clean, subtle engineering styling and smooth hover transitions."""
    st.markdown(
        """
        <style>
        .hero-card {
            padding: 1.15rem 1.35rem;
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.25);
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.04), rgba(59, 130, 246, 0.06));
            margin-bottom: 1rem;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        .hero-card:hover {
            transform: translateY(-1px);
            border-color: rgba(59, 130, 246, 0.45);
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin: 0 0 0.25rem 0;
        }
        .hero-subtitle {
            font-size: 0.95rem;
            opacity: 0.85;
            margin: 0;
        }
        div[data-testid="stMetric"] {
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 10px;
            padding: 0.75rem 0.9rem;
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.08);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize session state containers for calculation history."""
    if "calculation_history" not in st.session_state:
        st.session_state.calculation_history = []


def record_calculation(
    calc_type: str,
    inputs_summary: str,
    outputs_summary: str,
    interpretation: str,
) -> None:
    """Append a completed calculation record to session history."""
    st.session_state.calculation_history.append(
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "module": calc_type,
            "inputs": inputs_summary,
            "results": outputs_summary,
            "interpretation": interpretation,
        }
    )


def render_disclaimer() -> None:
    """Display scope and preliminary design disclaimer."""
    st.info(
        "**Preliminary Design & Educational Scope:** All calculations and material comparisons "
        "use standard SI units and idealized preliminary models. Real-world mechanical design "
        "requires checking fatigue, buckling, deflection, stress concentrations, exact alloy grade/temper, "
        "operating temperature/environment, applicable design codes, and formal engineering verification."
    )


def render_overview_page() -> None:
    """Render the Overview landing view."""
    st.subheader("Application Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Calculator Tools", "5", "Stress, E, FoS, T-P-N, Shaft")
    col2.metric("Material Families", "5", "Steels, Al, Cast Iron, Cu")
    col3.metric("Session Runs", str(len(st.session_state.calculation_history)), "Current Session")
    col4.metric("Report Formats", "CSV & PDF", "Ready to Export")

    st.markdown(
        """
        ### How to Use This Dashboard
        * **Mechanical Calculator:** Run any of the five engineering calculators with SI-validated inputs, inspect formulas and physical meaning, and log results automatically.
        * **Material Selection:** Filter materials by family, stiffness, strength, or density, compare candidate materials side by side, and view `Matplotlib` charts.
        * **Calculation History:** Review or clear all calculations performed during this session.
        * **Reports & Export:** Download calculation summaries and material comparison tables as **CSV** or **PDF** files.
        """
    )


def render_calculator_page() -> None:
    """Render the five mechanical engineering calculators."""
    st.subheader("Mechanical Engineering Calculator")

    calc_choice = st.selectbox(
        "Choose a Calculation",
        options=[
            "1. Normal Stress & Normal Strain",
            "2. Young's Modulus (Elasticity)",
            "3. Factor of Safety (Static)",
            "4. Torque, Power & Rotational Speed",
            "5. Basic Shaft Design (Pure Torsion)",
        ],
    )

    if calc_choice == "1. Normal Stress & Normal Strain":
        st.markdown("**Concept & Formula:** $\\sigma = F / A$ and $\\varepsilon = \\Delta L / L_0$")
        st.caption(
            "Assumes uniform axial stress over cross-sectional area A and small axial deformation."
        )
        with st.form("form_stress_strain"):
            force_kn = st.number_input("Axial Force F (kN)", value=50.0, step=1.0)
            area_mm2 = st.number_input("Cross-Sectional Area A (mm²)", min_value=0.0, value=500.0, step=10.0)
            length_0_m = st.number_input("Original Length L₀ (m)", min_value=0.0, value=0.5, step=0.05)
            delta_l_mm = st.number_input("Change in Length ΔL (mm, + tension / - compression)", value=0.25, step=0.05)
            submitted = st.form_submit_button("Calculate Stress & Strain")

        if submitted:
            try:
                res = calculate_normal_stress_strain(
                    force_n=force_kn * 1e3,
                    area_m2=area_mm2 * 1e-6,
                    original_length_m=length_0_m,
                    delta_length_m=delta_l_mm * 1e-3,
                )
                c1, c2, c3 = st.columns(3)
                c1.metric("Normal Stress (MPa)", f"{float(res['stress_mpa']):.4g} MPa")
                c2.metric("Normal Strain", f"{float(res['strain']):.4g}")
                c3.metric("Strain (%)", f"{float(res['strain_percent']):.4g}%")
                st.success(str(res["interpretation"]))
                record_calculation(
                    calc_type="Normal Stress & Strain",
                    inputs_summary=f"F={force_kn} kN, A={area_mm2} mm², L0={length_0_m} m, dL={delta_l_mm} mm",
                    outputs_summary=f"Stress={float(res['stress_mpa']):.4g} MPa, Strain={float(res['strain']):.4g}",
                    interpretation=str(res["interpretation"]),
                )
            except ValueError as err:
                st.error(str(err))

    elif calc_choice == "2. Young's Modulus (Elasticity)":
        st.markdown("**Concept & Formula:** $E = \\sigma / \\varepsilon$ (Hooke's law in the linear elastic region)")
        st.caption(
            "Assumes linear elastic deformation below the proportional/yield limit at uniform temperature."
        )
        with st.form("form_youngs_modulus"):
            stress_mpa = st.number_input("Normal Stress σ (MPa)", min_value=0.0, value=100.0, step=5.0)
            strain_val = st.number_input("Normal Strain ε (dimensionless)", value=0.0005, step=0.0001, format="%.6f")
            submitted = st.form_submit_button("Calculate Young's Modulus")

        if submitted:
            try:
                res = calculate_youngs_modulus(
                    stress_pa=stress_mpa * 1e6,
                    strain=strain_val,
                )
                c1, c2 = st.columns(2)
                c1.metric("Young's Modulus (GPa)", f"{float(res['youngs_modulus_gpa']):.4g} GPa")
                c2.metric("Young's Modulus (Pa)", f"{float(res['youngs_modulus_pa']):.4e} Pa")
                st.success(str(res["interpretation"]))
                record_calculation(
                    calc_type="Young's Modulus",
                    inputs_summary=f"Stress={stress_mpa} MPa, Strain={strain_val}",
                    outputs_summary=f"E={float(res['youngs_modulus_gpa']):.4g} GPa",
                    interpretation=str(res["interpretation"]),
                )
            except ValueError as err:
                st.error(str(err))

    elif calc_choice == "3. Factor of Safety (Static)":
        st.markdown("**Concept & Formula:** $\\text{FoS} = \\sigma_{\\text{limit}} / \\sigma_{\\text{working}}$")
        st.caption(
            "Preliminary static check only; does not account for fatigue, buckling, impact, or stress risers."
        )
        with st.form("form_fos"):
            limit_mpa = st.number_input("Strength Limit σ_limit (MPa)", min_value=0.1, value=250.0, step=10.0)
            working_mpa = st.number_input("Working Stress σ_working (MPa)", min_value=0.1, value=100.0, step=5.0)
            submitted = st.form_submit_button("Calculate Factor of Safety")

        if submitted:
            try:
                res = calculate_factor_of_safety(
                    strength_limit_pa=limit_mpa * 1e6,
                    working_stress_pa=working_mpa * 1e6,
                )
                c1, c2 = st.columns(2)
                c1.metric("Factor of Safety", f"{float(res['factor_of_safety']):.3g}")
                c2.metric("Preliminary Status", str(res["status"]))
                st.success(str(res["interpretation"]))
                record_calculation(
                    calc_type="Factor of Safety",
                    inputs_summary=f"Limit={limit_mpa} MPa, Working={working_mpa} MPa",
                    outputs_summary=f"FoS={float(res['factor_of_safety']):.3g} ({res['status']})",
                    interpretation=str(res["interpretation"]),
                )
            except ValueError as err:
                st.error(str(err))

    elif calc_choice == "4. Torque, Power & Rotational Speed":
        st.markdown("**Concept & Formula:** $\\omega = 2\\pi N / 60$ and $P = T\\omega$")
        st.caption(
            "Assumes steady-state rotational motion with idealized power transmission; solve for any one unknown."
        )
        solve_for = st.radio(
            "Which variable do you want to calculate?",
            options=["Torque T (N·m)", "Power P (kW)", "Speed N (rpm)"],
            horizontal=True,
        )
        with st.form("form_tps"):
            if solve_for == "Torque T (N·m)":
                power_kw = st.number_input("Power P (kW)", min_value=0.0, value=10.0, step=0.5)
                speed_rpm = st.number_input("Rotational Speed N (rpm)", min_value=0.1, value=1500.0, step=50.0)
                torque_arg = None
                power_arg = power_kw * 1e3
                speed_arg = speed_rpm
            elif solve_for == "Power P (kW)":
                torque_nm = st.number_input("Torque T (N·m)", min_value=0.0, value=63.66, step=5.0)
                speed_rpm = st.number_input("Rotational Speed N (rpm)", min_value=0.1, value=1500.0, step=50.0)
                torque_arg = torque_nm
                power_arg = None
                speed_arg = speed_rpm
            else:
                torque_nm = st.number_input("Torque T (N·m)", min_value=0.1, value=63.66, step=5.0)
                power_kw = st.number_input("Power P (kW)", min_value=0.0, value=10.0, step=0.5)
                torque_arg = torque_nm
                power_arg = power_kw * 1e3
                speed_arg = None

            submitted = st.form_submit_button("Calculate Rotational Quantity")

        if submitted:
            try:
                res = calculate_torque_power_speed(
                    torque_nm=torque_arg,
                    power_w=power_arg,
                    speed_rpm=speed_arg,
                )
                c1, c2, c3 = st.columns(3)
                c1.metric("Torque (N·m)", f"{float(res['torque_nm']):.4g} N·m")
                c2.metric("Power (kW)", f"{float(res['power_kw']):.4g} kW")
                c3.metric("Speed (rpm)", f"{float(res['speed_rpm']):.4g} rpm")
                st.success(str(res["interpretation"]))
                record_calculation(
                    calc_type="Torque / Power / Speed",
                    inputs_summary=f"Solved for {solve_for}",
                    outputs_summary=(
                        f"T={float(res['torque_nm']):.4g} N·m, "
                        f"P={float(res['power_kw']):.4g} kW, "
                        f"N={float(res['speed_rpm']):.4g} rpm"
                    ),
                    interpretation=str(res["interpretation"]),
                )
            except ValueError as err:
                st.error(str(err))

    else:
        st.markdown("**Concept & Formula:** $d_{\\min} = (16 T / (\\pi \\tau_{\\text{allow}}))^{1/3}$")
        st.caption(
            "Preliminary solid circular shaft under pure torsion only; check bending, fatigue, keyways, and twist angle."
        )
        with st.form("form_shaft"):
            torque_nm = st.number_input("Transmitted Torque T (N·m)", min_value=0.1, value=500.0, step=25.0)
            tau_allow_mpa = st.number_input("Allowable Shear Stress τ_allow (MPa)", min_value=0.1, value=60.0, step=5.0)
            submitted = st.form_submit_button("Calculate Minimum Shaft Diameter")

        if submitted:
            try:
                res = calculate_min_shaft_diameter(
                    torque_nm=torque_nm,
                    allowable_shear_stress_pa=tau_allow_mpa * 1e6,
                )
                c1, c2 = st.columns(2)
                c1.metric("Min Diameter (mm)", f"{float(res['min_diameter_mm']):.3f} mm")
                c2.metric("Min Diameter (m)", f"{float(res['min_diameter_m']):.5g} m")
                st.success(str(res["interpretation"]))
                record_calculation(
                    calc_type="Basic Shaft Design (Torsion)",
                    inputs_summary=f"T={torque_nm} N·m, tau_allow={tau_allow_mpa} MPa",
                    outputs_summary=f"d_min={float(res['min_diameter_mm']):.3f} mm",
                    interpretation=str(res["interpretation"]),
                )
            except ValueError as err:
                st.error(str(err))


def render_material_selection_page() -> None:
    """Render material filtering, comparison table, and bar chart."""
    st.subheader("Engineering Material Selection & Comparison")
    st.warning(MATERIAL_CONDITION_DISCLAIMER)

    all_families = list_material_families()
    all_df = get_materials_dataframe()
    id_to_label = {
        row["material_id"]: f"{row['material_id']} — {row['grade']}"
        for _, row in all_df.iterrows()
    }

    with st.form("form_material_filter"):
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            selected_families = st.multiselect(
                "Material Families (leave empty for all)",
                options=all_families,
                default=[],
            )
            min_e_gpa = st.number_input(
                "Min Young's Modulus (GPa, 0 = no min)", min_value=0.0, value=0.0, step=10.0
            )
            min_sy_mpa = st.number_input(
                "Min Yield Strength (MPa, 0 = no min)", min_value=0.0, value=0.0, step=25.0
            )
        with col_f2:
            min_uts_mpa = st.number_input(
                "Min Ultimate Tensile Strength (MPa, 0 = no min)", min_value=0.0, value=0.0, step=25.0
            )
            max_rho_kg_m3 = st.number_input(
                "Max Density (kg/m³, 0 = no max)", min_value=0.0, value=0.0, step=500.0
            )
            require_yield = st.checkbox(
                "Exclude materials without a defined tensile yield point (e.g., gray cast iron)",
                value=False,
            )

        st.form_submit_button("Filter & Compare Materials")

    try:
        filtered_df = filter_materials(
            min_youngs_modulus_gpa=min_e_gpa if min_e_gpa > 0 else None,
            min_yield_strength_mpa=min_sy_mpa if min_sy_mpa > 0 else None,
            min_uts_mpa=min_uts_mpa if min_uts_mpa > 0 else None,
            max_density_kg_m3=max_rho_kg_m3 if max_rho_kg_m3 > 0 else None,
            families=selected_families if selected_families else None,
            require_defined_yield=require_yield,
        )
    except ValueError as err:
        st.error(str(err))
        return

    st.markdown(f"**Matching Materials:** {len(filtered_df)} of {len(all_df)}")

    if filtered_df.empty:
        st.info("No materials matched your current filter criteria. Relax one or more thresholds.")
        return

    available_ids = filtered_df["material_id"].tolist()
    chosen_ids = st.multiselect(
        "Select Materials to Compare",
        options=available_ids,
        default=available_ids,
        format_func=lambda mid: id_to_label.get(mid, mid),
    )

    sort_metric = st.selectbox(
        "Sort Comparison By",
        options=[
            "yield_strength_mpa",
            "ultimate_tensile_strength_mpa",
            "youngs_modulus_gpa",
            "density_kg_m3",
            "specific_uts_kn_m_per_kg",
        ],
    )

    try:
        comp_df = compare_materials(
            material_ids=chosen_ids if chosen_ids else None,
            sort_by=sort_metric,
            ascending=False,
        )
    except ValueError as err:
        st.error(str(err))
        return

    display_cols = [
        "material_id",
        "family",
        "grade",
        "condition",
        "density_kg_m3",
        "youngs_modulus_gpa",
        "yield_strength_mpa",
        "ultimate_tensile_strength_mpa",
        "specific_uts_kn_m_per_kg",
    ]
    st.dataframe(comp_df[display_cols], width="stretch")

    chart_metric = st.selectbox(
        "Chart Property",
        options=[
            ("youngs_modulus_gpa", "Young's Modulus (GPa)", "Young's Modulus Comparison"),
            ("yield_strength_mpa", "Yield Strength (MPa)", "Yield Strength Comparison"),
            ("ultimate_tensile_strength_mpa", "Ultimate Tensile Strength (MPa)", "UTS Comparison"),
            ("density_kg_m3", "Density (kg/m³)", "Density Comparison"),
            ("specific_uts_kn_m_per_kg", "Specific UTS (kN·m/kg)", "Specific Tensile Strength Comparison"),
        ],
        format_func=lambda item: item[1],
    )

    fig = build_material_bar_chart(
        df=comp_df,
        metric_col=chart_metric[0],
        title=chart_metric[2],
        y_label=chart_metric[1],
    )
    st.pyplot(fig)


def render_history_page() -> None:
    """Render session calculation history and clear option."""
    st.subheader("Session Calculation History")
    history = st.session_state.calculation_history

    if not history:
        st.info("No calculations recorded yet in this session. Run a calculation in Mechanical Calculator.")
        return

    if st.button("Clear Calculation History"):
        st.session_state.calculation_history = []
        st.rerun()

    for idx, entry in enumerate(reversed(history), start=1):
        with st.container(border=True):
            st.markdown(f"**#{idx} — {entry['module']}** (`{entry['timestamp']}`)")
            st.write(f"**Inputs:** {entry['inputs']}")
            st.write(f"**Results:** {entry['results']}")
            st.caption(entry["interpretation"])


def render_reports_page() -> None:
    """Render CSV and PDF export controls for calculations and material comparisons."""
    st.subheader("Report Generation & Export (CSV & PDF)")
    st.warning(MATERIAL_CONDITION_DISCLAIMER)

    history = st.session_state.calculation_history
    hist_df = calculation_history_to_dataframe(history)

    st.markdown("### 1. Calculation Summary Export")
    if hist_df.empty:
        st.info("No calculations recorded yet. Run one or more calculators first to include them in the report.")
    else:
        st.dataframe(hist_df, width="stretch")

    calc_csv = build_calculations_csv(history)
    calc_pdf = build_calculations_pdf_bytes(history)

    col_c1, col_c2 = st.columns(2)
    with col_c1:
        st.download_button(
            label="Download Calculation Summary (CSV)",
            data=calc_csv,
            file_name="mechanical_calculations_summary.csv",
            mime="text/csv",
        )
    with col_c2:
        st.download_button(
            label="Download Calculation Summary (PDF)",
            data=calc_pdf,
            file_name="mechanical_calculations_report.pdf",
            mime="application/pdf",
        )

    st.divider()
    st.markdown("### 2. Material Comparison Export")
    mat_comp_df = compare_materials(sort_by="yield_strength_mpa", ascending=False)
    export_cols = [
        "material_id",
        "family",
        "grade",
        "condition",
        "density_kg_m3",
        "youngs_modulus_gpa",
        "yield_strength_mpa",
        "ultimate_tensile_strength_mpa",
        "specific_uts_kn_m_per_kg",
    ]
    mat_export_df = mat_comp_df[export_cols].copy()
    st.dataframe(mat_export_df, width="stretch")

    mat_csv = build_materials_csv(mat_export_df)
    mat_pdf = build_materials_pdf_bytes(mat_export_df)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.download_button(
            label="Download Material Comparison (CSV)",
            data=mat_csv,
            file_name="engineering_materials_comparison.csv",
            mime="text/csv",
        )
    with col_m2:
        st.download_button(
            label="Download Material Comparison (PDF)",
            data=mat_pdf,
            file_name="engineering_materials_report.pdf",
            mime="application/pdf",
        )


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="⚙️",
        layout="wide",
    )
    inject_dashboard_styles()
    init_session_state()

    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select View",
        options=[
            "Overview",
            "Mechanical Calculator",
            "Material Selection",
            "Calculation History",
            "Reports & Export",
        ],
    )
    st.sidebar.divider()
    st.sidebar.caption("Standard SI Units • Preliminary Design Aid")

    st.markdown(
        f"""
        <div class="hero-card">
            <p class="hero-title">⚙️ {APP_TITLE}</p>
            <p class="hero-subtitle">{APP_SUBTITLE}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_disclaimer()

    if page == "Overview":
        render_overview_page()
    elif page == "Mechanical Calculator":
        render_calculator_page()
    elif page == "Material Selection":
        render_material_selection_page()
    elif page == "Calculation History":
        render_history_page()
    else:
        render_reports_page()


if __name__ == "__main__":
    main()