# Smart Mechanical Design Assistant

An interactive Python and Streamlit engineering calculation and material selection application designed as a **preliminary design and educational aid** using standard **SI units**.

> **Preliminary Design & Educational Scope:** All formulas and material comparisons in this application rely on simplified models, idealized assumptions, and representative reference values. Actual mechanical design depends on exact alloy/grade, heat treatment, temper, manufacturing route, surface finish, stress concentrations, fatigue, buckling, deflection, operating temperature/environment, applicable design codes, and formal engineering verification.

---

## Features

1. **Mechanical Engineering Calculator (`calculations/`)**
   * **Normal Stress & Normal Strain:** $\sigma = F / A$ and $\varepsilon = \Delta L / L_0$ (tension, compression, and zero deformation).
   * **Young's Modulus:** $E = \sigma / \varepsilon$ in the linear elastic regime.
   * **Factor of Safety:** $\text{FoS} = \sigma_{\text{limit}} / \sigma_{\text{working}}$ for preliminary static margin assessment.
   * **Torque, Power & Rotational Speed:** $\omega = 2\pi N / 60$ and $P = T\omega$ (solves for any one variable given the other two).
   * **Basic Shaft Design:** $d_{\min} = \left(\frac{16T}{\pi \tau_{\text{allow}}}\right)^{1/3}$ for preliminary solid circular shaft sizing under pure torsion.

2. **Engineering Material Selection (`materials/`)**
   * Includes representative SI properties (density in $\text{kg/m}^3$, Young's modulus in $\text{GPa}$, yield strength in $\text{MPa}$ where applicable, and ultimate tensile strength in $\text{MPa}$) across:
     * Mild Steel
     * Stainless Steel
     * Aluminium Alloys
     * Cast Iron
     * Copper Alloys
   * Supports requirement filtering, side-by-side comparison, specific UTS calculation ($\text{kN}\cdot\text{m/kg}$), and `Matplotlib` bar charts.

3. **Interactive Streamlit Dashboard (`app.py`, `ui_charts.py`)**
   * Sidebar navigation across **Overview**, **Mechanical Calculator**, **Material Selection**, **Calculation History**, and **Reports & Export**.
   * Input validation, clear error messages, result cards, and session calculation history.

4. **Report Generation & Export (`reports/`)**
   * Exports session calculation summaries and material comparison tables as **CSV** and **PDF** files.

---

## Project Structure

```text
smart-mechanical-design-assistant/
├── app.py
├── ui_charts.py
├── check_env.py
├── requirements.txt
├── README.md
├── .gitignore
├── calculations/
│   ├── __init__.py
│   ├── stress_strain.py
│   └── safety_shaft.py
├── materials/
│   ├── __init__.py
│   ├── database.py
│   └── selection.py
├── reports/
│   ├── __init__.py
│   └── exporters.py
└── tests/
    ├── __init__.py
    ├── test_stage3.py
    ├── test_stage4.py
    ├── test_stage5.py
    ├── test_stage7.py
    └── test_validation_and_edge_cases.py