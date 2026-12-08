"""Neighborhood environmental views for the official NYC snapshots."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from canopy import CANOPY_LAYER, CANOPY_YEAR
from data_utils import DATASET_PAGE, HVI_YEAR


def canopy_benchmark(data: pd.DataFrame) -> tuple[float | None, int]:
    """Unweighted median among scored NTAs with a verified canopy value."""
    measured = data.canopy_pct.dropna()
    return (float(measured.median()), len(measured)) if not measured.empty else (None, 0)


def show_insight_sources():
    st.markdown(f"[NYC Parks tree canopy, {CANOPY_YEAR}]({CANOPY_LAYER}) · [NYC Health Department HVI, {HVI_YEAR}]({DATASET_PAGE})")


def show_neighborhood_profile(neighborhoods: pd.DataFrame, matched: pd.DataFrame | None):
    st.header("Neighborhood profile")
    labels = {row.nta_code: f"{row.neighborhood} ({row.nta_code})" for row in neighborhoods.itertuples()}
    code = st.selectbox(
        "Choose a neighborhood", sorted(labels, key=labels.get), format_func=labels.__getitem__,
        index=None, placeholder="Search by name or NTA code",
    )
    if code is None:
        st.info("Choose a neighborhood to see its score, tree cover, and source dates.")
        return

    record = neighborhoods.loc[neighborhoods.nta_code.eq(code)].iloc[0]
    st.subheader(record.neighborhood)
    st.caption(f"{record.borough} · 2020 Neighborhood Tabulation Area {code}")

    if matched is None:
        coverage = None
        benchmark, sample_size = None, 0
    else:
        coverage = matched.loc[matched.nta_code.eq(code), "canopy_pct"].iloc[0]
        benchmark, sample_size = canopy_benchmark(matched)

    hvi, canopy = st.columns(2)
    hvi.metric(f"Heat Vulnerability Index ({HVI_YEAR})", f"{record.hvi} of 5")
    canopy.metric(f"Tree canopy ({CANOPY_YEAR})", "Unavailable" if pd.isna(coverage) else f"{coverage:.2f}%")
    st.caption("HVI compares relative vulnerability to extreme heat. A higher score indicates a higher vulnerability group.")

    if pd.notna(coverage) and benchmark is not None:
        st.subheader("Tree canopy compared with the NYC neighborhood median")
        chart = go.Figure(go.Bar(
            x=["This area", "NYC median"], y=[coverage, benchmark],
            text=[f"{coverage:.2f}%", f"{benchmark:.2f}%"], textposition="outside",
            marker_color=["#237456", "#6b7890"], hovertemplate="%{x}: %{y:.2f}%<extra></extra>",
        ))
        chart.update_layout(
            height=255, yaxis_title=f"{CANOPY_YEAR} tree canopy (%)",
            yaxis_range=[0, 100], margin=dict(l=12, r=12, t=16, b=18),
        )
        st.plotly_chart(chart, alt=f"Tree canopy is {coverage:.2f}% here and {benchmark:.2f}% at the reference median.")
        difference = coverage - benchmark
        st.write(f"**{difference:+.2f} percentage points** relative to the median of {sample_size} NYC areas with both HVI and canopy data.")
        st.caption("Each area counts once in the benchmark. Tree canopy is the share of land under tree crowns.")
    else:
        st.info("A verified canopy percentage is unavailable for this area. The historical HVI and available source measurements are shown here.")

    st.subheader("What goes into the heat vulnerability score?")
    st.write(
        "NYC uses land surface temperature, vegetation cover, median household income, access to home air conditioning, "
        "and the share of residents who are non-Hispanic Black. The last factor reflects inequities in access to resources that protect people from heat."
    )
    measurements = []
    if pd.notna(record.vegetation_pct):
        measurements.append(f"**Vegetation cover, 2017:** {record.vegetation_pct:.1f}%. This includes trees, shrubs and grass.")
    if pd.notna(record.surface_temp_f):
        measurements.append(f"**Satellite land surface temperature, August 27, 2020:** {record.surface_temp_f:.1f} °F. This describes the ground surface during the observation.")
    if measurements:
        st.markdown("\n".join(f"- {measurement}" for measurement in measurements))
    st.caption("The measures describe historical conditions. They cannot establish what caused an individual score or predict local temperature changes.")
    show_insight_sources()
