"""Sourced community action ideas and neighborhood context."""
import pandas as pd
import streamlit as st

from data_utils import DATASET_PAGE
from insights import canopy_benchmark
from planner import open_planner
from reports import COOL_OPTIONS, TREE_PLANTING

ACTIONS = (
    (
        "Look for gaps in everyday shade",
        "Walk a route with neighbors and note where people wait or rest in direct sun. Shade can make those spaces more comfortable.",
        "Check shade at the hours people use the route. For proposed changes, check ownership, clear walking space, utilities, permits and long-term maintenance. NYC Parks plants street trees on its own cycle.",
        "Residents, accessibility advocates, property owners and NYC Parks.",
        "NYC311 street tree planting guidance", TREE_PLANTING,
    ),
    (
        "Share ways to find a cool place",
        "Share NYC Cool Options with a tenant group, library, community center or school. This can help people find nearby cooling spaces during hot weather.",
        "Confirm current hours, access rules and accessibility directly with the site. Availability can change during heat events.",
        "Residents, libraries, tenant associations and local service organizations.",
        "NYC Cool Options finder", COOL_OPTIONS,
    ),
    (
        "Explore rain garden stewardship",
        "Look for an existing DEP rain garden that can be cared for by volunteers. Rain gardens collect runoff from streets and sidewalks.",
        "Check the agency map and site eligibility. Coordinate maintenance with DEP. A new installation needs an appropriate drainage assessment and permissions.",
        "Neighbors, community groups and NYC Department of Environmental Protection.",
        "NYC DEP guide to street green infrastructure",
        "https://www.nyc.gov/site/dep/water/green-infrastructure-streets-sidewalks.page",
    ),
    (
        "Help care for existing trees",
        "Join an organized tree-care or restoration activity. Caring for existing trees helps sustain the canopy already providing shade.",
        "Check training and permission requirements. Bring damaged trees and work that needs special equipment to the appropriate city service.",
        "Residents, civic groups, NYC Parks and park conservancies.",
        "NYC Parks urban forest and tree services", "https://nycgovparks.org/sub_your_park/trees_greenstreets.html",
    ),
)


def action_context(hvi, canopy, median) -> str:
    if pd.isna(hvi) or pd.isna(canopy) or median is None:
        return "A measurement or reference is unavailable. Use local observations and community input to decide what to investigate."
    if hvi >= 4 and canopy < median:
        return "This area has HVI 4 or 5 and tree canopy below the NYC reference median. Consider checking where residents lack shade or access to cooling."
    return "Use these historical measurements alongside residents’ experiences. Check where people spend time and which cooling resources they can reach."


def show_community_action(areas: pd.DataFrame | None):
    st.header("Community Action")
    st.write("Use local observations and city resources to investigate heat resilience with your neighbors.")
    st.subheader("Understand the neighborhood scores")
    st.write(
        "The Heat Vulnerability Index compares neighborhood vulnerability to extreme heat from 1 (lowest) to 5 (highest). "
        "Tree canopy measures land under tree crowns. The historical measures can hide block-to-block differences."
    )
    st.markdown(f"[NYC Health Department HVI and methods]({DATASET_PAGE}) · "
                "[NYC hot weather information](https://www.nyc.gov/site/doh/health/emergency-preparedness/emergencies-extreme-weather-heat.page)")
    if areas is not None:
        labels = {area.nta_code: f"{area.neighborhood} ({area.nta_code})" for area in areas.itertuples()}
        code = st.selectbox("Neighborhood for action context", sorted(labels, key=labels.get), format_func=labels.__getitem__,
                            index=None, placeholder="Optional: choose a neighborhood")
        if code is not None:
            area = areas.set_index("nta_code").loc[code]
            median, count = canopy_benchmark(areas.dropna(subset=["hvi"]))
            hvi = "Unavailable" if pd.isna(area.hvi) else f"{int(area.hvi)} of 5"
            canopy = "Unavailable" if pd.isna(area.canopy_pct) else f"{area.canopy_pct:.2f}%"
            st.subheader(area.neighborhood)
            st.write(f"**2023 HVI:** {hvi} · **2021 tree canopy:** {canopy}")
            if median is not None:
                st.caption(f"Reference canopy median: {median:.2f}% across {count} scored NYC areas with canopy.")
            st.info(action_context(area.hvi, area.canopy_pct, median))
            st.button("Plan a project for this area", on_click=open_planner, args=(code,))
    st.caption("Use these ideas to start a discussion. Area-level data cannot determine site suitability, show current hazards, or predict cooling from any intervention.")
    for index, (title, description, checks, people, label, url) in enumerate(ACTIONS):
        with st.expander(title, expanded=index == 0):
            st.write(description)
            st.markdown(f"**Before starting**  \n{checks}")
            st.markdown(f"**Who could help**  \n{people}")
            st.markdown(f"[{label}]({url})")
