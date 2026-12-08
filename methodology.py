"""In-app explanation of HeatWise's data and calculations."""
import streamlit as st

from canopy import CANOPY_LAYER, CANOPY_YEAR
from data_utils import BOUNDARY_DATASET_PAGE, DATASET_PAGE, HVI_YEAR, SNAPSHOT_DATE


def show_research_methods():
    st.header("Research methods")
    st.subheader("What the measures mean")
    st.write(
        f"**{HVI_YEAR} Heat Vulnerability Index (HVI).** NYC Health groups areas from 1 (lowest relative vulnerability) to 5 (highest). "
        "The index draws on historical surface temperature, vegetation, income, home air conditioning, and racial inequities. "
        "The numbered categories are ordered. The gap between categories has no fixed size in degrees or risk."
    )
    st.write(
        f"**{CANOPY_YEAR} tree canopy.** NYC Parks and partners use a 2017–2021 LiDAR analysis to estimate the share of land under tree crowns. "
        "The 2017 vegetation measure used by HVI also includes shrubs and grass."
    )
    st.markdown(f"[NYC Health HVI methods and source]({DATASET_PAGE}) · [NYC Parks canopy layer]({CANOPY_LAYER})")

    st.subheader("Why coverage varies")
    st.write(
        "A Neighborhood Tabulation Area (NTA) is a City Planning statistical area. "
        "HeatWise matches each source to the exact 2020 NTA code. Statistical areas can include parks, airports, and other non-residential land."
    )
    st.write(
        f"The verification on {SNAPSHOT_DATE} found 262 official areas with canopy and 197 with published HVI. "
        "The other 65 could appear in a report with canopy but cannot appear in a chart that needs both measurements. "
        "When a value is unavailable, it stays blank or is labeled unavailable."
    )
    st.markdown(f"[NYC City Planning boundaries and definitions]({BOUNDARY_DATASET_PAGE})")

    st.subheader("How HeatWise compares areas")
    st.write(
        "The **median** is the middle value after sorting. When there are two middle values, their average is the median. "
        "The NYC reference gives each area with both measurements equal weight. A **percentage point** is the difference between two percentages."
    )
    st.write(
        "Borough summaries group scored areas by borough and HVI. Each group shows its median canopy, how many areas contributed, "
        "and how many had no canopy value. The optional highlight marks areas with HVI 4 or 5 and canopy strictly below the fixed reference median."
    )
    st.subheader("What these data can tell you")
    st.write(
        "These are historical area-level measurements. Observation years, statistical boundaries, missing data, and differences within neighborhoods limit interpretation. "
        "The comparisons describe patterns and support further questions. They cannot establish causes, forecast heat, or identify feasible sites for an intervention."
    )
