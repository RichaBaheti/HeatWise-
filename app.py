"""HeatWise, a public-data neighborhood heat vulnerability explorer."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from requests import RequestException

from activity_views import show_impact, show_tracker
from actions import show_community_action
from analysis_utils import comparison_notes
from canopy import CANOPY_LAYER, CANOPY_YEAR, join_canopy, load_canopy

from data_utils import (
    BOROUGHS, BOUNDARY_DATASET_PAGE, DATASET_PAGE, HVI_LEVELS, HVI_YEAR,
    SNAPSHOT_DATE, SURFACE_TEMP_DATE, compare_neighborhoods,
    demo_data, filter_neighborhoods, load_boundaries, load_nyc_data, neighborhood_outline, prepare_hvi,
)

from insights import canopy_benchmark, show_canopy_explorer, show_neighborhood_profile

from planner import show_planner
from methodology import show_research_methods
from reports import make_report, report_date, research_areas

OFFICIAL = "NYC official dataset"
UPLOAD = "Upload CSV"
DEMO = "Fictional demo"
FILTER_DEFAULTS = {"neighborhood": None, "levels": list(HVI_LEVELS), "boroughs": []}
FILTER_PANEL = "heatwise_filter_panel"
FILTERS = "heatwise_filters"
HVI_COLORS = ["#f5dfa1", "#e6b66c", "#cf8655", "#ac5356", "#782f54"]
COLUMNS = {
    "neighborhood": "Neighborhood",
    "nta_code": "NTA code",
    "borough": "Borough",
    "hvi": st.column_config.NumberColumn("HVI (1–5)", format="%d"),
    "canopy_pct": st.column_config.NumberColumn("Tree canopy, 2021 (%)", format="%.2f"),
    "vegetation_pct": st.column_config.NumberColumn("Vegetation (%)", format="%.1f"),
    "surface_temp_f": st.column_config.NumberColumn("Surface temperature (°F)", format="%.1f"),
}


@st.cache_data
def official_data():
    return load_nyc_data()


@st.cache_data
def official_boundaries():
    return load_boundaries()


@st.cache_data(ttl=3600, show_spinner="Loading NYC Parks canopy data…")
def official_canopy():
    return load_canopy()


@st.cache_data(ttl=3600, show_spinner=False)
def official_insights():
    return join_canopy(official_data(), official_canopy(), official_boundaries())


def available_research_areas(hvi):
    try:
        canopy = official_canopy()
    except (OSError, ValueError, RequestException):
        canopy = None
        st.info("NYC Parks canopy data is unavailable. Published HVI values remain available.")
    try:
        return research_areas(hvi, canopy, official_boundaries())
    except (OSError, ValueError, KeyError):
        st.error("The official neighborhood directory could not be read.")
        return None


def activity_directory(hvi):
    try:
        return research_areas(hvi, None, official_boundaries())
    except (OSError, ValueError, KeyError):
        return None


def show_reports(hvi):
    st.header("Neighborhood research reports")
    st.write("Download a letter-size PDF with historical measurements, a comparison and NYC source links.")
    areas = available_research_areas(hvi)
    if areas is None:
        return
    labels = {area.nta_code: f"{area.neighborhood} ({area.nta_code})" for area in areas.itertuples()}
    code = st.selectbox("Report neighborhood", sorted(labels, key=labels.get), format_func=labels.__getitem__,
                        index=None, placeholder="Search by neighborhood or NTA code")
    if code is None:
        return
    area = areas.set_index("nta_code", drop=False).loc[code]
    median, count = canopy_benchmark(areas.dropna(subset=["hvi"]))
    st.subheader(f"Report for {area.nta_code}")
    if pd.isna(area.hvi) or pd.isna(area.canopy_pct):
        st.caption("The report identifies unavailable measurements for this area.")
    digest = make_report(area, median, count, report_date())
    st.download_button("Download research report (PDF)", digest, f"heatwise-{code.lower()}-report.pdf",
                       mime="application/pdf", on_click="ignore")


def available_insights():
    try:
        return official_insights()
    except (OSError, ValueError, RequestException):
        st.info("NYC Parks canopy data is unavailable. Heat vulnerability scores are still available.")
        return None


def show_table(data, official=False):
    if official and "surface_temp_f" in data:
        st.caption("Satellite land surface temperature was observed on August 27, 2020. It describes ground surfaces at the time of the observation.")
    st.dataframe(data, column_config=COLUMNS, hide_index=True)


def show_overview(data, mode):
    st.header("How scores are distributed")
    counts = data.hvi.value_counts().reindex(HVI_LEVELS, fill_value=0)
    chart = go.Figure(go.Bar(
        x=list(HVI_LEVELS), y=counts.tolist(), marker_color=HVI_COLORS,
        text=counts.tolist(), textposition="outside",
        hovertemplate="HVI %{x} · %{y} neighborhoods<extra></extra>",
    ))
    chart.update_layout(
        xaxis_title="HVI score", yaxis_title="Neighborhoods", height=275,
        margin=dict(l=16, r=16, t=18, b=45),
    )
    chart.update_xaxes(tickmode="array", tickvals=list(HVI_LEVELS))
    chart.update_yaxes(range=[0, max(counts) * 1.25 + 0.5], rangemode="tozero")
    summary = ", ".join(f"HVI {score}: {count}" for score, count in counts.items())
    st.plotly_chart(chart, alt=f"Neighborhood counts by HVI score. {summary}.")
    st.caption(summary)

    st.header("Filtered neighborhood data")
    show_table(data, official=mode == OFFICIAL)
    export = data.copy()
    if mode == UPLOAD:
        names = export.neighborhood.astype("string")
        formula = names.str.match(r"^\s*[=+@-]", na=False)
        export["neighborhood"] = names.where(~formula, "'" + names)
    export["data_source"] = mode
    if mode == OFFICIAL:
        export["hvi_year"] = HVI_YEAR
        export["surface_temp_observed"] = SURFACE_TEMP_DATE
        export["snapshot_downloaded"] = SNAPSHOT_DATE
    st.download_button(
        "Download filtered CSV", export.to_csv(index=False).encode("utf-8"),
        file_name="heatwise_filtered_results.csv", mime="text/csv",
    )


def show_comparison(data, mode):
    st.header("Compare neighborhoods")
    key = "nta_code" if "nta_code" in data else "neighborhood"
    labels = dict(zip(data[key], data.neighborhood))
    if key == "nta_code":
        labels = {code: f"{name} ({code})" for code, name in labels.items()}
    options = sorted(labels, key=labels.get)
    selection = st.multiselect(
        "Choose up to 8 neighborhoods", options, format_func=labels.__getitem__, max_selections=8,
    )
    if not selection:
        st.info("Choose neighborhoods from the filtered results to compare their scores.")
        return

    selected = compare_neighborhoods(data, selection)
    names = selected[key].map(labels)
    chart = go.Figure(go.Bar(
        x=selected.hvi, y=names, orientation="h", text=selected.hvi,
        textposition="outside", marker_color=[HVI_COLORS[score - 1] for score in selected.hvi],
        hovertemplate="%{y} · HVI %{x}<extra></extra>",
    ))
    chart.update_layout(xaxis_title="HVI score", height=max(275, len(selected) * 45 + 145))
    chart.update_xaxes(range=[0, 5.6], tickmode="array", tickvals=[0, *HVI_LEVELS])
    chart.update_yaxes(autorange="reversed", automargin=True)
    scores = ", ".join(f"{name}: {score}" for name, score in zip(names, selected.hvi))
    st.plotly_chart(chart, alt=f"Heat vulnerability scores. {scores}.")
    if mode == OFFICIAL:
        insights = available_insights()
        median, count = None, 0
        if insights is not None:
            selected = selected.merge(insights[["nta_code", "canopy_pct"]], on="nta_code", validate="one_to_one")
            median, count = canopy_benchmark(insights)
            st.markdown(f"[NYC Parks tree canopy source]({CANOPY_LAYER})")
        else:
            selected = selected.assign(canopy_pct=float("nan"))
        st.subheader("What the selected values show")
        if median is not None:
            st.caption(f"NYC reference: {median:.2f}% median canopy across {count} scored areas with canopy data.")
        ordered = selected.set_index(key).loc[selection]
        for note in comparison_notes(ordered, median):
            st.write(note)
        st.caption("HVI categories are ordered groups. A difference in categories does not give a fixed change in risk or temperature.")
    show_table(selected, official=mode == OFFICIAL)

    if "vegetation_pct" in selected and selected.vegetation_pct.notna().any():
        points = selected.dropna(subset=["vegetation_pct"])
        chart = px.scatter(
            points, x="vegetation_pct", y="hvi", hover_name="neighborhood",
            labels={"vegetation_pct": "Vegetation cover (%)", "hvi": "HVI score"},
        )
        chart.update_yaxes(range=[0.5, 5.5], tickmode="array", tickvals=list(HVI_LEVELS))
        if mode == OFFICIAL:
            st.caption("Vegetation is an input to NYC’s HVI. This chart describes their relationship and cannot isolate a causal effect.")
        else:
            st.caption("These values came from the uploaded file. Consult its source to learn how the scores were calculated.")
        st.plotly_chart(chart, alt="Scatter chart of vegetation and HVI. Values are in the comparison table.")


def open_mapped_profile(code: str):
    st.session_state["profile_area"] = code
    st.session_state["heatwise_view"] = "Neighborhood profiles"


def show_map(data, mode):
    st.header("Neighborhood map")
    if mode == OFFICIAL:
        try:
            geojson = official_boundaries()
        except (OSError, ValueError):
            st.warning("NYC boundaries could not be loaded. Neighborhood scores are still available in Overview.")
            return

        features = {feature["properties"]["NTA2020"]: feature for feature in geojson["features"]}
        mapped = data[data.nta_code.isin(features)]
        omitted = len(data) - len(mapped)
        if omitted:
            st.warning(f"{omitted} filtered neighborhoods have no matching boundary.")
        if mapped.empty:
            return

        colorscale = [
            [edge, color]
            for index, color in enumerate(HVI_COLORS)
            for edge in (index / len(HVI_COLORS), (index + 1) / len(HVI_COLORS))
        ]
        labels = {row.nta_code: f"{row.neighborhood} ({row.nta_code})" for row in mapped.itertuples()}
        with st.expander("Map options"):
            street_map = st.toggle("Show streets and place names", value=True,
                                   help="Turn off street tiles to use the offline NYC boundary reference.")
            code = st.selectbox("Highlight a mapped neighborhood", sorted(labels, key=labels.get),
                                format_func=labels.__getitem__, index=None, placeholder="Search by neighborhood or NTA code")
        fig = go.Figure(go.Choroplethmap(
            geojson=geojson, featureidkey="properties.NTA2020",
            locations=list(features), z=[0] * len(features), zmin=0, zmax=1,
            colorscale=[[0, "#dee5df"], [1, "#dee5df"]], showscale=False,
            marker=dict(opacity=0.28 if street_map else 1, line=dict(width=0.65, color="#82958e")),
            hovertemplate="NYC reference area · %{location}<extra></extra>",
            name="NYC boundary reference",
        ))
        fig.add_trace(go.Choroplethmap(
            geojson={"type": "FeatureCollection", "features": [features[code] for code in mapped.nta_code]},
            featureidkey="properties.NTA2020",
            locations=mapped.nta_code, z=mapped.hvi, zmin=0.5, zmax=5.5,
            text=mapped.neighborhood, colorscale=colorscale,
            marker=dict(opacity=0.65 if street_map else 1, line=dict(width=0.8, color="#59433d")),
            colorbar=dict(
                title=dict(text="HVI", font=dict(color="#152d24")),
                tickmode="array", tickvals=list(HVI_LEVELS),
                tickfont=dict(color="#152d24"), thickness=15,
            ),
            hovertemplate="%{text}<br>%{location} · HVI %{z}<extra></extra>",
        ))
        if code is not None:
            lon, lat = neighborhood_outline(features[code])
            for color, width in [("#ffffff", 6), ("#173b62", 3)]:
                fig.add_trace(go.Scattermap(
                    lon=lon, lat=lat, mode="lines", line=dict(color=color, width=width),
                    hoverinfo="skip", showlegend=False, name="Selected neighborhood outline",
                ))
            score = mapped.loc[mapped.nta_code.eq(code), "hvi"].iloc[0]
            insights = available_insights()
            canopy = float("nan") if insights is None else insights.loc[insights.nta_code.eq(code), "canopy_pct"].iloc[0]
            cover = "Unavailable" if pd.isna(canopy) else f"{canopy:.2f}%"
            st.write(f"**Selected: {labels[code]}** · {HVI_YEAR} HVI {score} of 5 · {CANOPY_YEAR} tree canopy: {cover}")
            st.caption("The outlined boundary shows the selected statistical area. HVI is a relative category and canopy is a share of land.")
            st.button("Open selected neighborhood profile", on_click=open_mapped_profile, args=(code,))

        street_tiles = []
        if street_map:
            street_tiles.append(dict(
                sourcetype="raster", below="traces",
                source=["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
                sourceattribution='© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>',
            ))
        fig.update_layout(
            map=dict(style="white-bg", layers=street_tiles, center=dict(lat=40.708, lon=-73.974), zoom=8.55),
            height=480, margin=dict(l=4, r=4, t=4, b=4),
        )
        st.plotly_chart(
            fig, config={"scrollZoom": False},
            alt=(f"NYC boundary reference with neighborhoods colored by HVI. Selected outline: {labels[code]}." if code else
                 "NYC boundary reference with neighborhoods colored by HVI. Map values are available in the table below."),
        )
        st.caption(
            "HVI 1 is the lowest relative vulnerability group and 5 is the highest. "
            "Gray areas provide NYC context. They may be filtered out or have no published score. "
            "The boundaries are NYC Neighborhood Tabulation Areas and may differ from locally used neighborhood names."
        )
        with st.expander("View mapped scores as a table"):
            show_table(mapped[["neighborhood", "nta_code", "borough", "hvi"]])
        st.markdown(
            f"Scores from the [NYC Health Department]({DATASET_PAGE}). "
            f"Boundaries from [NYC City Planning’s 2020 NTA dataset]({BOUNDARY_DATASET_PAGE}). "
            "[NYC Council Heat and Cooling Equity map](https://council.nyc.gov/data/heat/) offers separate historical surface-temperature context."
        )
        return

    if mode == UPLOAD and {"latitude", "longitude"} <= set(data.columns):
        points = data[data.latitude.between(-90, 90) & data.longitude.between(-180, 180)]
        if not points.empty:
            st.caption(f"Showing {len(points)} of {len(data)} records with valid supplied coordinates. Markers indicate location.")
            st.map(points, latitude="latitude", longitude="longitude", size=75, color="#ac5356")
            show_table(points[["neighborhood", "hvi", "latitude", "longitude"]])
            return
    st.info("A map is available for the NYC dataset or uploads with valid coordinates.")


def show_methods():
    st.header("How to interpret HVI")
    st.write("HVI groups neighborhood vulnerability into five ordered levels. A gap of one level has no fixed meaning in degrees or change in risk. Scores reflect area-level patterns and should not be used to infer individual risk.")
    st.write("NYC’s published index combines environmental and social factors including surface temperature, vegetation, income, home air conditioning, and the share of residents who are non-Hispanic Black, a measure that reflects structural inequities in access to heat-protective resources.")
    st.write("Displayed surface temperature, where provided, refers to the ground surface. The official satellite observation is from August 27, 2020.")
    st.header("Using the findings")
    st.write("Discuss local priorities with residents and community groups. Explore shade, cooling spaces, and drinking water access, and measure any changes after an intervention.")
    st.markdown(f"[NYC Health Department methodology and data]({DATASET_PAGE})")
    st.markdown(f"[NYC City Planning neighborhood boundary catalog]({BOUNDARY_DATASET_PAGE})")


def remember_filter(name):
    st.session_state[FILTERS][name] = st.session_state[f"_heatwise_filter_{name}"]


def close_filters():
    st.session_state[FILTER_PANEL] = False


def reset_filters():
    st.session_state[FILTERS] = FILTER_DEFAULTS.copy()
    for name, value in FILTER_DEFAULTS.items():
        st.session_state[f"_heatwise_filter_{name}"] = value
    close_filters()


def official_dashboard_filters(data):
    settings = st.session_state.setdefault(FILTERS, FILTER_DEFAULTS.copy())
    for name, value in settings.items():
        st.session_state.setdefault(f"_heatwise_filter_{name}", value)
    neighborhoods = {f"{row.neighborhood} ({row.nta_code})": row.nta_code for row in data.itertuples()}
    panel = st.expander("Filter neighborhoods", key=FILTER_PANEL, on_change="rerun")
    if panel.open:
        render_official_filter_controls(panel, neighborhoods)
    selection = settings["neighborhood"]
    return neighborhoods.get(selection, selection or ""), settings["levels"], settings["boroughs"]


def render_official_filter_controls(panel, neighborhoods):
    with panel:
        first, second = st.columns(2)
        first.selectbox(
            "Search neighborhood or NTA code", sorted(neighborhoods), index=None,
            accept_new_options=True, placeholder="Type a name or NTA code",
            help="Choose a neighborhood, or use Add to search for all matches.",
            key="_heatwise_filter_neighborhood", on_change=remember_filter, args=("neighborhood",),
        )
        second.multiselect("HVI levels", HVI_LEVELS, key="_heatwise_filter_levels",
                           on_change=remember_filter, args=("levels",))
        st.multiselect("Boroughs", sorted(BOROUGHS.values()), key="_heatwise_filter_boroughs",
                       on_change=remember_filter, args=("boroughs",),
                       help="Leave blank to show all boroughs.")
        done, reset = st.columns(2)
        done.button("Done", on_click=close_filters)
        reset.button("Reset to all NYC", on_click=reset_filters)


def show_heat_dashboard(data, mode):
    if mode == OFFICIAL:
        query, levels, boroughs = official_dashboard_filters(data)
    else:
        st.header("Filter neighborhoods")
        first, second = st.columns(2)
        query = first.text_input("Search neighborhood")
        levels = second.multiselect("HVI levels", HVI_LEVELS, default=HVI_LEVELS, key="hvi_levels")
        boroughs = []
    filtered = filter_neighborhoods(data, levels, query, boroughs or None)
    if filtered.empty:
        st.info("No neighborhoods match these filters. Change the search, boroughs, or HVI levels.")
        return

    if mode != OFFICIAL:
        dashboard_metrics(filtered)
    overview, comparison, geographic, methods = st.tabs(
        ["Overview", "Compare", "Map", "Methods"], key="explorer_tab", on_change="rerun",
    )
    if overview.open:
        with overview:
            if mode == OFFICIAL:
                dashboard_metrics(filtered)
            show_overview(filtered, mode)
    if comparison.open:
        with comparison:
            show_comparison(filtered, mode)
    if geographic.open:
        with geographic:
            show_map(filtered, mode)
    if methods.open:
        with methods:
            show_methods()


def dashboard_metrics(filtered):
    left, middle, right = st.columns(3)
    left.metric("Neighborhoods shown", f"{len(filtered):,}")
    middle.metric("Highest HVI shown", f"{filtered.hvi.max()} / 5")
    right.metric("HVI scores of 4–5", f"{filtered.hvi.ge(4).sum():,}")


def main():
    st.set_page_config(page_title="HeatWise | NYC Heat Vulnerability", page_icon="🌳", layout="wide",
                       initial_sidebar_state="collapsed")
    st.markdown("""
        <style>
        .block-container {max-width: 1120px; padding-top: 3.25rem;}
        .heatwise-intro {padding: 1.35rem 1.7rem; background: #123e35;
            border-radius: 1rem; margin-bottom: .7rem;}
        .heatwise-intro h1 {color: #fff; font-size: clamp(2rem, 6vw, 3rem); padding: 0; margin: 0;}
        .heatwise-intro p {color: #e5f1e8; margin: .5rem 0 0;}
        [data-testid="stCaptionContainer"] {opacity: 1;}
        [data-testid="stCaptionContainer"] p {color: #40554b;}
        @media (max-width: 640px) {
            .block-container {padding-inline: 1rem;}
            .heatwise-intro {padding: 1rem;}
        }
        </style>
        <div class="heatwise-intro">
          <h1>HeatWise</h1>
          <p>Explore heat vulnerability and tree canopy across New York City.</p>
        </div>
        """, unsafe_allow_html=True)
    st.write("NYC’s Heat Vulnerability Index (HVI) describes **relative vulnerability to extreme heat** on a scale from 1 to 5. It does not measure temperature or forecast weather.")

    with st.sidebar:
        st.header("Data source")
        mode = st.radio("Choose a dataset", [OFFICIAL, UPLOAD, DEMO])
        st.markdown(f"[NYC Health Department source]({DATASET_PAGE})")

    if mode == OFFICIAL:
        try:
            data = official_data()
        except (OSError, ValueError):
            st.error("The official NYC snapshot could not be read.")
            st.info("Select Fictional demo or Upload CSV in the sidebar to continue.")
            return
        st.caption(f"Historical {HVI_YEAR} HVI · NYC Health Department · 2020 NTA boundaries · Snapshot downloaded {SNAPSHOT_DATE}")
    elif mode == UPLOAD:
        st.warning("User-uploaded data. Verify its source before interpreting the results.")
        uploaded = st.file_uploader("Upload a neighborhood CSV", type="csv", max_upload_size=10)
        st.caption("Required columns: neighborhood and hvi (integer 1–5). Optional: vegetation_pct, surface_temp_f, latitude, longitude.")
        if uploaded is None:
            st.download_button(
                "Download fictional sample CSV",
                demo_data()[["neighborhood", "hvi"]].to_csv(index=False),
                "heatwise_example_format.csv", "text/csv",
            )
            return
        try:
            raw = pd.read_csv(uploaded)
            data = prepare_hvi(raw)
        except (OSError, ValueError) as exc:
            st.error(f"Invalid CSV: {exc}")
            return
        skipped = len(raw) - len(data)
        if skipped:
            st.warning(f"Skipped {skipped} invalid or duplicate rows.")
    else:
        st.warning("Fictional demo with example scores. Do not use these values as research findings.")
        data = demo_data()

    if mode != OFFICIAL:
        show_heat_dashboard(data, mode)
        return

    view = st.radio(
        "Explore HeatWise",
        ["Overview", "Neighborhood profiles", "Canopy explorer", "Community Action", "Project Planner", "Activity Tracker", "Community Impact", "Reports", "Research methods"],
        horizontal=True, key="heatwise_view",
    )
    if view == "Overview":
        show_heat_dashboard(data, mode)
    elif view == "Neighborhood profiles":
        show_neighborhood_profile(data, available_insights())
    elif view == "Canopy explorer":
        show_canopy_explorer(available_insights())
    elif view == "Project Planner":
        show_planner(available_research_areas(data))
    elif view == "Activity Tracker":
        show_tracker(activity_directory(data))
    elif view == "Community Impact":
        show_impact(activity_directory(data))
    elif view == "Reports":
        show_reports(data)
    elif view == "Community Action":
        show_community_action(available_research_areas(data))
    else:
        show_research_methods()


main()
