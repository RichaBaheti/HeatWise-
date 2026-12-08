"""HeatWise: a public-data neighborhood heat vulnerability explorer."""
from __future__ import annotations
import io
import pandas as pd
import plotly.express as px
import streamlit as st
from data_utils import DATASET_PAGE, HVI_LEVELS, SNAPSHOT_DATE, demo_data, filter_neighborhoods, load_nyc_data, prepare_hvi

st.set_page_config(page_title="HeatWise | Neighborhood Heat Explorer", page_icon="🌳", layout="wide")
st.markdown("""<style>
.block-container {padding-top: 2rem; max-width: 1200px}
.hero {padding:1.4rem 1.6rem;background:linear-gradient(110deg,#123e35,#25795d);border-radius:18px;color:white;margin-bottom:1rem}
.hero h1 {color:white;margin:0;font-size:2.7rem}.hero p {font-size:1.04rem;margin:0.5rem 0 0;color:#e0f2eb}
.smallnote{font-size:0.9rem;color:#6b7280}
</style>""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🌳 HeatWise</h1><p>Explore neighborhood heat vulnerability. Find patterns. Inform local action.</p></div>', unsafe_allow_html=True)

@st.cache_data(ttl=3600, show_spinner=False)
def load_official():
    return load_nyc_data()

with st.sidebar:
    st.header("Explore data")
    mode = st.radio("Data source", ["NYC official dataset", "Upload CSV", "Fictional demo"], index=0)
    st.caption("Official data is historical, not a live weather report.")
    uploaded = st.file_uploader("Choose a CSV", type="csv") if mode == "Upload CSV" else None
    st.markdown("---")
    st.markdown("**What does HVI mean?**")
    st.caption("Heat Vulnerability Index: 1 = lowest relative vulnerability, 5 = highest. It is not a temperature measurement or a prediction.")
    st.markdown(f"[NYC dataset and definitions]({DATASET_PAGE})")

status = ""
if mode == "NYC official dataset":
    try:
        df = load_official()
        status = f"NYC HEALTH DEPARTMENT · HISTORICAL SNAPSHOT · DOWNLOADED {SNAPSHOT_DATE}"
    except (OSError, ValueError):
        st.error("The official NYC snapshot could not be read.")
        st.info("Use **Fictional demo** to explore the app offline, or upload a CSV. No fallback is silently presented as real data.")
        st.stop()
elif mode == "Upload CSV":
    if uploaded is None:
        st.info("Upload a CSV with `neighborhood` and `hvi` (1–5). Optional columns: `vegetation_pct`, `surface_temp_f`, `latitude`, `longitude`.")
        st.download_button("Download sample CSV format (fictional values)", demo_data().to_csv(index=False).encode(), "heatwise_example_format.csv", "text/csv")
        st.stop()
    try:
        df = prepare_hvi(pd.read_csv(uploaded))
        status = "USER-UPLOADED DATA · VERIFY SOURCE"
    except (OSError, ValueError) as exc:
        st.error(f"Invalid CSV: {exc}")
        st.stop()
else:
    df = demo_data()
    status = "FICTIONAL DEMO · NOT REAL MEASUREMENTS"

st.warning(f"**Data status:** {status}") if mode != "NYC official dataset" else st.success(f"**Data status:** {status}")

hvi_choices = st.multiselect("Filter vulnerability levels", [1, 2, 3, 4, 5], default=[1, 2, 3, 4, 5], format_func=lambda v: f"{v} — {'lowest' if v == 1 else 'highest' if v == 5 else 'intermediate'}")
search = st.text_input("Find a neighborhood", placeholder="Search by neighborhood name")
filtered = filter_neighborhoods(df, hvi_choices, search)
if filtered.empty:
    st.info("No neighborhoods match these filters. Adjust your selections.")
    st.stop()

left, middle, right = st.columns(3)
left.metric("Neighborhoods shown", f"{len(filtered):,}")
middle.metric("Highest HVI in selection", f"{filtered.hvi.max()} / 5")
right.metric("Neighborhoods with HVI 4–5", f"{filtered.hvi.ge(4).sum():,}")

overview, compare, map_tab, methods = st.tabs(["📊 Overview", "🔎 Compare", "🗺️ Map", "📖 Methods & action"])

with overview:
    a, b = st.columns([1, 1.6])
    with a:
        counts = filtered.hvi.value_counts().reindex([1, 2, 3, 4, 5], fill_value=0).reset_index()
        counts.columns = ["HVI", "Neighborhoods"]
        fig = px.bar(counts, x="HVI", y="Neighborhoods", color="HVI", color_continuous_scale="YlOrRd", title="Neighborhoods by vulnerability level")
        fig.update_layout(coloraxis_showscale=False, xaxis=dict(dtick=1))
        st.plotly_chart(fig, use_container_width=True)
    with b:
        top = filtered.sort_values(["hvi", "neighborhood"], ascending=[False, True]).head(15)
        fig = px.bar(top.sort_values("hvi"), x="hvi", y="neighborhood", orientation="h", color="hvi", range_color=[1,5], color_continuous_scale="YlOrRd", title="Highest vulnerability among selected neighborhoods", labels={"hvi": "HVI (1–5)", "neighborhood": "Neighborhood"})
        fig.update_layout(coloraxis_showscale=False, yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("⬇️ Download filtered results as CSV", filtered.to_csv(index=False).encode(), "heatwise_filtered_results.csv", "text/csv")

with compare:
    names = filtered.neighborhood.tolist()
    selected = st.multiselect("Select 2–8 neighborhoods", names, default=names[:min(5,len(names))], max_selections=8)
    if selected:
        subset = filtered[filtered.neighborhood.isin(selected)].copy()
        fig = px.bar(subset, x="neighborhood", y="hvi", color="hvi", range_color=[1,5], color_continuous_scale="YlOrRd", title="Heat vulnerability comparison", labels={"neighborhood":"Neighborhood", "hvi":"HVI"})
        fig.update_yaxes(range=[0,5.5], dtick=1)
        st.plotly_chart(fig, use_container_width=True)
        if "vegetation_pct" in subset.columns and subset.vegetation_pct.notna().any():
            fig = px.scatter(subset.dropna(subset=["vegetation_pct"]), x="vegetation_pct", y="hvi", hover_name="neighborhood", title="Vegetation coverage vs. vulnerability (descriptive only)", labels={"vegetation_pct": "Vegetation cover (%)", "hvi": "HVI (1–5)"})
            st.plotly_chart(fig, use_container_width=True)
        if "surface_temp_f" in subset.columns and subset.surface_temp_f.notna().any():
            st.caption("Surface temperature, if supplied, is not the same as air temperature. Source observation date and measurement methods matter.")
            st.dataframe(subset[["neighborhood", "hvi", "surface_temp_f"]], hide_index=True, use_container_width=True)
    else:
        st.info("Choose one or more neighborhoods to compare.")

with map_tab:
    if {"latitude","longitude"}.issubset(filtered.columns):
        pts = filtered.dropna(subset=["latitude","longitude"])
        pts = pts[pts.latitude.between(-90,90) & pts.longitude.between(-180,180)]
        if len(pts):
            st.map(pts, latitude="latitude", longitude="longitude", size=75, color="#d97732")
            st.caption("Map markers represent supplied coordinates, not neighborhood boundaries. Marker size and color do not encode risk. See HVI scores in the table.")
            st.dataframe(pts[["neighborhood","hvi","latitude","longitude"]], hide_index=True, use_container_width=True)
        else:
            st.info("No valid coordinates in this dataset.")
    else:
        st.info("The current dataset has no verified latitude/longitude coordinates. Upload a CSV with neighborhood centroid coordinates to enable the pin map. No locations are fabricated.")

with methods:
    st.subheader("Understanding the index")
    st.write("NYC's Heat Vulnerability Index is an ordinal score from 1 (lowest relative heat vulnerability) to 5 (highest). It combines social and environmental characteristics including surface temperature, vegetation, income, and access to home air conditioning. The city's methodology also accounts for population-level inequities.")
    st.write("**Do not interpret HVI 5 as five times as risky as HVI 1.** HVI scores compare relative vulnerability; they are not measured air temperatures, causality estimates, or a forecast for an individual street.")
    st.subheader("What communities can do")
    st.markdown("""- Discuss high-vulnerability areas with residents and community groups before selecting projects.
- Investigate shade, access to cooling spaces, and safe public drinking water.
- Work with local parks departments to assess where planting and maintaining trees is feasible.
- Check accessibility, pedestrian conditions, soil, underground utilities, and maintenance needs on site.
- Document interventions and measure outcomes rather than claiming tree planting will produce a specific temperature reduction.""")
    st.caption("Do not use this dashboard alone for emergency, clinical, or land-use decisions.")
    st.markdown(f"**Source:** [NYC Open Data — Heat Vulnerability Index Rankings]({DATASET_PAGE})")
    st.markdown("**Suggested citation:** NYC Department of Health and Mental Hygiene, Heat Vulnerability Index Rankings, accessed on the date you downloaded the data. Include original source years in research reports.")

st.divider()
st.caption("HeatWise · Open-source educational prototype · No live forecasts · No invented impact claims")
