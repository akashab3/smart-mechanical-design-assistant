"""Matplotlib chart builders for material comparison in Streamlit."""

import matplotlib.pyplot as plt
import pandas as pd


def build_material_bar_chart(
    df: pd.DataFrame,
    metric_col: str,
    title: str,
    y_label: str,
) -> plt.Figure:
    """Create a clean bar chart comparing a selected SI property across materials."""
    plot_df = df.copy()
    plot_df[metric_col] = pd.to_numeric(plot_df[metric_col], errors="coerce")
    plot_df = plot_df.dropna(subset=[metric_col])

    fig, ax = plt.subplots(figsize=(8.5, 4.2))

    if plot_df.empty:
        ax.text(
            0.5,
            0.5,
            "No numeric values available for the selected metric/filter.",
            ha="center",
            va="center",
            fontsize=11,
        )
        ax.set_axis_off()
        fig.tight_layout()
        return fig

    labels = plot_df["material_id"].astype(str).tolist()
    values = plot_df[metric_col].astype(float).tolist()

    bars = ax.bar(labels, values, width=0.55)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Material ID", fontsize=10)
    ax.set_ylabel(y_label, fontsize=10)
    ax.tick_params(axis="x", rotation=20)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height(),
            f"{val:.3g}",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    fig.tight_layout()
    return fig