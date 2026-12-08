"""Editable, session-only community project drafts."""
import pandas as pd
import streamlit as st

from activity_views import start_project_activity
from canopy import CANOPY_YEAR
from data_utils import HVI_YEAR
from planning_guidance import GUIDANCE
from proposal import make_proposal
from reports import report_date

TEMPLATES = {
    "Shade assessment": (
        "Neighborhood shade assessment", "Identify places where people wait or walk in direct sun.",
        "Residents and people who use the route",
        "Choose a short walking route.\nRecord shade near crossings, stops and places to rest.\nDiscuss the findings with residents.",
        "Neighborhood groups, disability advocates, and a school club",
        "Week 1: Choose a route.\nWeek 2: Observe it.\nWeek 3: Share findings.",
        "Number of locations assessed; number of participants",
    ),
    "Tree stewardship and feasibility": (
        "Tree stewardship and feasibility study", "Find ways to care for existing trees and learn how planting sites are evaluated.",
        "Neighbors and local volunteers",
        "Locate existing tree-care programs.\nObserve tree pits from public paths.\nPrepare site questions for NYC Parks.",
        "NYC Parks stewardship staff and park conservancies",
        "Week 1: Find a program.\nWeek 2: Review the route.\nWeek 3: Discuss follow-up.",
        "Number of tree pits assessed; number of volunteers",
    ),
    "Extreme-heat awareness": (
        "Neighborhood heat awareness campaign", "Help people find current official hot-weather information and cooling options.",
        "Residents who use the library or community center",
        "Review NYC Heat guidance.\nCreate a short resource handout.\nAsk a community group to check its clarity.",
        "Libraries, tenant groups, and local service organizations",
        "Week 1: Verify sources.\nWeek 2: Draft material.\nWeek 3: Review and share.",
        "Number of materials distributed; number of residents reached",
    ),
    "Environmental education and outreach": (
        "Neighborhood heat and canopy workshop", "Help participants interpret historical heat vulnerability and canopy data.",
        "Students and community group members",
        "Compare two neighborhood profiles.\nDiscuss the difference between HVI and temperature.\nCollect anonymous feedback on the activity.",
        "Educators, libraries, and youth or community groups",
        "Week 1: Prepare examples.\nWeek 2: Hold a workshop.\nWeek 3: Summarize feedback.",
        "Number of participants; number of anonymous feedback responses",
    ),
}
FIELDS = {
    "title": ("Project title", 120),
    "objective": ("Project objective", 1200),
    "audience": ("Intended audience", 600),
    "activities": ("Proposed activities", 2400),
    "partners": ("Potential partners", 900),
    "timeline": ("Proposed timeline", 1200),
    "metrics": ("Proposed success measures", 1200),
}
STATE_KEY = "heatwise_project_draft"
PREPARED_KEY = "heatwise_prepared_proposal"
WIDGET_PREFIX = "_planner_"


def new_draft() -> dict:
    category = next(iter(TEMPLATES))
    return {"area": None, "category": category, **dict(zip(FIELDS, TEMPLATES[category], strict=True))}


def select_template(draft: dict, category: str) -> dict:
    return {**draft, "category": category, **dict(zip(FIELDS, TEMPLATES[category], strict=True))}


def draft_errors(draft: dict, valid_codes) -> list[str]:
    errors = []
    if draft.get("area") not in valid_codes:
        errors.append("Choose a neighborhood.")
    if draft.get("category") not in TEMPLATES:
        errors.append("Choose a project category.")
    for field in ("title", "objective"):
        if not draft[field].strip():
            errors.append(f"Enter a {FIELDS[field][0].lower()}.")
    for field, (label, limit) in FIELDS.items():
        if len(draft[field]) > limit:
            errors.append(f"{label} must be {limit} characters or fewer.")
    return errors


def save_field(field: str):
    st.session_state.pop(PREPARED_KEY, None)
    st.session_state[STATE_KEY][field] = st.session_state[WIDGET_PREFIX + field]


def update_fields(draft: dict, fields):
    st.session_state.pop(PREPARED_KEY, None)
    st.session_state[STATE_KEY] = draft
    for field in fields:
        st.session_state[WIDGET_PREFIX + field] = draft[field]


def apply_selected_template():
    draft = st.session_state[STATE_KEY]
    if draft["category"] in TEMPLATES:
        update_fields(select_template(draft, draft["category"]), FIELDS)


def reset_draft():
    draft = new_draft()
    update_fields(draft, draft)
    st.session_state["_planner_confirm_reset"] = False


def open_planner(code: str):
    draft = st.session_state.setdefault(STATE_KEY, new_draft())
    update_fields({**draft, "area": code}, ("area",))
    st.session_state["heatwise_view"] = "Project Planner"


def draft_input(container, field):
    label, limit = FIELDS[field]
    draw = container.text_input if field == "title" else container.text_area
    draw(label, key=WIDGET_PREFIX + field, max_chars=limit, on_change=save_field, args=(field,))


def show_planner(areas: pd.DataFrame | None):
    st.header("Community Project Planner")
    st.write("Choose an area, start with a template, and edit a draft for your school or community group.")
    st.caption("The draft stays in this browser session. Use group roles and public facts. Leave out names, contact details, and private information.")
    if areas is None:
        st.info("The neighborhood directory is unavailable. Your active draft stays in this session.")
        return

    draft = st.session_state.setdefault(STATE_KEY, new_draft())
    by_code = areas.set_index("nta_code", drop=False)
    labels = {row.nta_code: f"{row.neighborhood} ({row.nta_code})" for row in areas.itertuples()}
    for field, value in draft.items():
        st.session_state.setdefault(WIDGET_PREFIX + field, value)

    left, right = st.columns(2)
    code = left.selectbox("Project neighborhood", sorted(labels, key=labels.get),
                          format_func=labels.__getitem__, index=None, key=WIDGET_PREFIX + "area",
                          on_change=save_field, args=("area",))
    right.selectbox("Project category", list(TEMPLATES), index=None, key=WIDGET_PREFIX + "category",
                    on_change=save_field, args=("category",))
    st.caption("Changing the category keeps your edits. Applying its template replaces the draft text below.")
    st.button("Apply selected template", on_click=apply_selected_template, disabled=draft["category"] not in TEMPLATES)
    if code is not None:
        area = by_code.loc[code]
        hvi = "Unavailable" if pd.isna(area.hvi) else f"{int(area.hvi)} of 5"
        cover = "Unavailable" if pd.isna(area.canopy_pct) else f"{area.canopy_pct:.2f}%"
        st.subheader("Historical neighborhood observations")
        st.write(f"{area.borough} · 2020 NTA {code} · {HVI_YEAR} HVI: {hvi} · {CANOPY_YEAR} tree canopy: {cover}")

    guidance = GUIDANCE.get(draft["category"])
    if guidance is None:
        st.info("Choose a project category to view its planning guidance.")
    else:
        with st.expander("Planning guidance and official resources", expanded=True):
            st.write(guidance.purpose)
            st.write(guidance.context)
            st.markdown(f"**Check before starting**  \n{guidance.prerequisites}")
            st.markdown(f"**Possible challenge**  \n{guidance.challenge}")
            st.markdown("**Suggested starting points**")
            st.write(TEMPLATES[draft["category"]][3])
            st.write(f"Potential partners: {TEMPLATES[draft['category']][4]}")
            st.write(f"Proposed activity measures: {TEMPLATES[draft['category']][6]}")
            for label, url in guidance.resources:
                st.markdown(f"[{label}]({url})")
    st.subheader("Draft project details")
    st.caption("Success measures record proposed counts or activities. Enter plans here before any work takes place.")
    draft_input(st, "title")
    draft_input(st, "objective")
    audiences, partners = st.columns(2)
    draft_input(audiences, "audience")
    draft_input(partners, "partners")
    draft_input(st, "activities")
    timeline, metrics = st.columns(2)
    draft_input(timeline, "timeline")
    draft_input(metrics, "metrics")

    st.subheader("Document an activity")
    st.caption("Send the neighborhood and title to a blank activity form when you have something to record. Planned activities and targets stay here.")
    st.button("Start activity from this draft", on_click=start_project_activity,
              args=(code, draft["title"].strip()), disabled=code is None or not draft["title"].strip())
    st.subheader("Download your draft")
    errors = draft_errors(draft, by_code.index)
    if errors:
        for error in errors:
            st.info(error)
    else:
        area = by_code.loc[code]
        observations = tuple(None if pd.isna(value) else value for value in (area.hvi, area.canopy_pct))
        if st.button("Prepare draft proposal"):
            st.session_state[PREPARED_KEY] = (observations, make_proposal(draft, area, guidance, report_date()))
        prepared = st.session_state.get(PREPARED_KEY)
        if prepared is not None and prepared[0] == observations:
            st.download_button("Download draft proposal (PDF)", prepared[1], f"heatwise-{code.lower()}-draft-proposal.pdf",
                               mime="application/pdf", on_click="ignore", key="project_proposal_download")
    st.caption("Review the file before sharing. The PDF labels the project as a draft and keeps potential partners and proposed measures separate from observations.")

    with st.expander("Reset options"):
        st.write("Reset clears the selected area and replaces all edits with the first template.")
        if st.checkbox("I want to discard my edits", key="_planner_confirm_reset"):
            st.button("Reset draft", on_click=reset_draft)
