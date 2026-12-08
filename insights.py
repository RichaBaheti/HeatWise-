"""Neighborhood environmental views for the official NYC snapshots."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analysis_utils import canopy_by_borough_and_hvi
from canopy import CANOPY_LAYER, CANOPY_YEAR
from data_utils import BOROUGHS, DATASET_PAGE, HVI_LEVELS, HVI_YEAR, filter_neighborhoods
from planner import open_planner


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
        index=None, placeholder="Search by name or NTA code", key="profile_area",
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
    st.button("Plan a project for this neighborhood", on_click=open_planner, args=(code,),
              help="Opens the planner with this area selected. Existing draft text stays in place.")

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


def high_hvi_low_canopy(data: pd.DataFrame, median: float) -> pd.Series:
    return data.hvi.ge(4) & data.canopy_pct.lt(median)


def show_canopy_explorer(matched: pd.DataFrame | None):
    st.header("Canopy and vulnerability explorer")
    st.write("Explore whether neighborhood tree canopy and heat vulnerability vary together. Each point represents one 2020 neighborhood tabulation area.")
    if matched is None:
        show_insight_sources()
        return

    median, sample_size = canopy_benchmark(matched)
    if median is None:
        st.info("No NYC neighborhoods have both a published HVI score and a verified canopy value.")
        show_insight_sources()
        return

    left, right = st.columns(2)
    boroughs = left.multiselect("Canopy explorer boroughs", sorted(BOROUGHS.values()), help="Leave blank to include all boroughs.")
    levels = right.multiselect("Canopy explorer HVI levels", HVI_LEVELS, default=HVI_LEVELS)
    highlight = st.checkbox("Highlight high HVI and lower canopy")
    st.caption(
        f"The highlight uses HVI 4–5 and canopy below {median:.2f}%, the median of all {sample_size} scored areas with canopy data. "
        "The benchmark stays fixed as you filter."
    )

    filtered = filter_neighborhoods(matched, levels, "", boroughs or None)
    paired = filtered.dropna(subset=["canopy_pct"]).copy()
    omitted = len(filtered) - len(paired)
    if filtered.empty:
        st.info("No neighborhoods match these filters. Select a borough or adjust the HVI levels.")
    elif paired.empty:
        st.info("The selected neighborhoods have no verified canopy percentages.")
    if omitted:
        st.caption(f"{omitted} filtered areas lack canopy percentages and are omitted from the chart.")
    if paired.empty:
        show_insight_sources()
        return

    if highlight:
        flagged = high_hvi_low_canopy(paired, median)
        paired["highlighted"] = flagged.map({True: "Yes", False: "No"})
        groups = [(paired[~flagged], "Other areas", "#276354", "circle"), (paired[flagged], "Highlighted", "#77365f", "diamond")]
        st.write(f"**{len(paired)} areas shown · {flagged.sum()} highlighted**")
    else:
        groups = [(paired, "Neighborhoods", "#276354", "circle")]
        st.write(f"**{len(paired)} areas shown**")

    figure = go.Figure()
    for group, label, color, symbol in groups:
        if group.empty:
            continue
        figure.add_scatter(
            mode="markers", x=group.canopy_pct, y=group.hvi, name=label,
            customdata=group[["neighborhood", "nta_code", "borough"]],
            marker=dict(color=color, symbol=symbol, size=9, opacity=0.77, line=dict(color="white", width=0.6)),
            hovertemplate="%{customdata[0]} (%{customdata[1]})<br>%{customdata[2]}<br>Canopy: %{x:.2f}% · HVI %{y}<extra></extra>",
        )
    figure.update_layout(
        xaxis_title=f"{CANOPY_YEAR} tree canopy (%)", yaxis_title=f"{HVI_YEAR} HVI score",
        height=390, margin=dict(l=12, r=12, t=12, b=20),
        showlegend=highlight, legend=dict(orientation="h", yanchor="bottom", y=1.01, x=0),
    )
    figure.update_xaxes(range=[0, 100])
    figure.update_yaxes(range=[0.65, 5.35], tickmode="array", tickvals=list(HVI_LEVELS))
    st.plotly_chart(
        figure, alt=f"Scatterplot of {len(paired)} neighborhoods with canopy and HVI values. All points are listed in the table below.",
    )
    with st.expander("View canopy and HVI values as a table"):
        columns = ["neighborhood", "nta_code", "borough", "hvi", "canopy_pct"]
        if highlight:
            columns.append("highlighted")
        st.dataframe(
            paired[columns], hide_index=True, column_config={
                "neighborhood": "Neighborhood", "nta_code": "NTA code", "borough": "Borough",
                "hvi": "HVI score", "canopy_pct": st.column_config.NumberColumn("Tree canopy (%)", format="%.2f"),
                "highlighted": "Highlighted by rule",
            },
        )
    st.caption(
        "This historical comparison cannot establish cause, identify feasible planting sites, or predict temperature reductions. "
        "Canopy and HVI use different observation periods, and the HVI already includes a separate vegetation measure."
    )
    show_insight_sources()
    if st.toggle("Show borough summaries", key="borough_summary"):
        show_borough_summary(filtered)


def show_borough_summary(filtered: pd.DataFrame):
    summary = canopy_by_borough_and_hvi(filtered)
    st.subheader("Median tree canopy by borough and HVI category")
    st.write(
        "Each marker is the middle canopy percentage for one borough and score group, using one value per area. "
        "The table counts areas with and without canopy under your filters. Areas without HVI are outside this view. "
        "Small groups can change substantially when an area is added or removed."
    )
    plotted = summary.dropna(subset=["median_canopy"])
    if not plotted.empty:
        chart = px.scatter(
            plotted, x="hvi", y="median_canopy", color="borough", symbol="borough", size="with_canopy",
            hover_data={"with_canopy": True, "without_canopy": True, "median_canopy": ":.2f"},
            labels={
                "hvi": "HVI category", "median_canopy": "Median canopy (%)", "borough": "Borough",
                "with_canopy": "Areas with canopy", "without_canopy": "Areas without canopy",
            },
            color_discrete_sequence=["#17654e", "#854a32", "#534f90", "#13688b", "#77365f"],
        )
        chart.update_layout(height=360, margin=dict(l=12, r=12, t=14, b=22),
                            legend=dict(orientation="h", y=1.14, x=0))
        chart.update_xaxes(tickvals=list(HVI_LEVELS), range=[0.6, 5.4])
        chart.update_yaxes(range=[0, 100])
        st.plotly_chart(chart, alt="Median canopy by borough and HVI. Larger markers represent more measured areas. Values and counts are in the table.")
    st.dataframe(summary, hide_index=True, column_config={
        "borough": "Borough", "hvi": "HVI category", "areas": "Areas",
        "with_canopy": "With canopy", "without_canopy": "Without canopy",
        "median_canopy": st.column_config.NumberColumn("Median canopy (%)", format="%.2f"),
    })
    st.caption("These summaries describe historical observations and do not estimate causal effects.")
