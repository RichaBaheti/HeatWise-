"""Local activity tracker UI."""
from dataclasses import replace
from datetime import date
from hashlib import sha256

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from activities import (
    ACTIVITY_TYPES, COUNT_FIELDS, delete_activity, export_backup, from_form, import_backup, save_activity,
)
from impact import breakdowns, filter_records, neighborhood_totals, project_key, summary_csv, totals
from reports import report_date

RECORDS_KEY = "heatwise_activity_records"
REVISION_KEY = "heatwise_activity_revision"
NOTICE_KEY = "heatwise_activity_notice"
PREFILL_KEY = "heatwise_activity_prefill"
PROJECT_TITLES_KEY = "heatwise_project_titles"


def go_to_activity_view(view):
    st.session_state["heatwise_view"] = view


def session_records():
    return st.session_state.setdefault(RECORDS_KEY, [])


def project_title(project_id, fallback):
    return st.session_state.get(PROJECT_TITLES_KEY, {}).get(project_id, fallback)


def start_project_activity(area, project, project_id):
    st.session_state[PREFILL_KEY] = {"area": area, "project": project, "project_id": project_id}
    st.session_state[REVISION_KEY] = st.session_state.get(REVISION_KEY, 0) + 1
    st.session_state["heatwise_view"] = "Activity Tracker"


def discard_project_prefill():
    st.session_state.pop(PREFILL_KEY, None)
    st.session_state[REVISION_KEY] = st.session_state.get(REVISION_KEY, 0) + 1


def update_records(records, notice):
    st.session_state[RECORDS_KEY] = records
    st.session_state.pop(PREFILL_KEY, None)
    st.session_state[REVISION_KEY] = st.session_state.get(REVISION_KEY, 0) + 1
    st.session_state[NOTICE_KEY] = notice
    st.rerun()


def editor(entry, labels, revision):
    prefill = st.session_state.get(PREFILL_KEY, {})

    def value(field, default=""):
        return getattr(entry, field) if entry else prefill.get(field, default)

    today = report_date()
    areas = sorted(labels, key=labels.get)
    form_key = f"activity_form_{revision}_{value('id', 'new')}"
    with st.form(form_key):
        kind = st.selectbox("Activity type", ACTIVITY_TYPES, index=ACTIVITY_TYPES.index(value("kind", ACTIVITY_TYPES[0])))
        code = value("area", None)
        area = st.selectbox("Activity neighborhood", areas, index=areas.index(code) if code in labels else None,
                            format_func=labels.__getitem__)
        occurred = st.date_input("Date activity took place", date.fromisoformat(entry.occurred_on) if entry else today, max_value=today)
        description = st.text_area("What happened?", value("description"), max_chars=500)
        project_id = value("project_id", None)
        if project_id is None:
            project = st.text_input("Related project title (optional)", value("project"), max_chars=120)
        else:
            project = project_title(project_id, value("project"))
            st.text(f"Linked project — {project}")
        st.caption("Leave counts blank when unknown or inapplicable. Enter 0 only if the reported count was zero.")
        counts = {}
        for field, label in COUNT_FIELDS.items():
            number = value(field, None)
            counts[field] = st.text_input(label, "" if number is None else str(number), max_chars=7)
        other_label = st.text_input("Other measure name (optional)", value("other_label"), max_chars=80)
        number = value("other_count", None)
        other_count = st.text_input("Other measure count (optional)", "" if number is None else str(number), max_chars=7)
        confirmed = st.checkbox("I confirm this activity took place")
        submitted = st.form_submit_button("Save activity")
    if submitted:
        try:
            record = from_form({
                "kind": kind, "area": area, "occurred_on": occurred.isoformat() if occurred else "", "description": description,
                "project": project, **counts, "other_label": other_label, "other_count": other_count,
            }, labels, today, confirmed=confirmed, activity_id=value("id", None), project_id=project_id)
            updated = save_activity(session_records(), record)
        except ValueError as exc:
            st.error(str(exc))
        else:
            update_records(updated, "Activity saved as self-reported.")


def show_tracker(areas: pd.DataFrame | None):
    st.header("Activity Tracker")
    st.write("Record community activities that took place. Draft plans and targets stay in Project Planner.")
    st.caption("Records are self-reported and stored only in this session. Leave out names, contact details, and private information. Download JSON to keep a copy.")
    st.button("Open Community Impact", on_click=go_to_activity_view, args=("Community Impact",))
    if areas is None:
        st.info("The neighborhood directory is unavailable. Your current records stay in the session.")
        return
    labels = {area.nta_code: f"{area.neighborhood} ({area.nta_code})" for area in areas.itertuples()}
    records = session_records()
    revision = st.session_state.get(REVISION_KEY, 0)
    notice = st.session_state.pop(NOTICE_KEY, None)
    if notice:
        st.success(notice)

    by_id = {entry.id: entry for entry in records}
    if records:
        st.dataframe([{
            "Date": row.occurred_on, "Activity": row.kind, "Neighborhood": labels[row.area],
            "Related project": project_title(row.project_id, row.project) or None, "Status": row.provenance,
        } for row in records], hide_index=True)
        choices = {
            row.id: f"#{index} · {row.occurred_on} · {row.kind} · {labels[row.area]} · {' '.join(row.description.split())[:48]}"
            for index, row in enumerate(records, 1)
        }
        selected = st.selectbox(
            "Activity to edit or delete", list(by_id), index=None,
            format_func=choices.__getitem__,
            key=f"activity_edit_{revision}", placeholder="Leave blank to record a new activity",
        )
    else:
        selected = None
        st.info("No activity records in this session.")

    entry = by_id.get(selected)
    st.subheader("Edit activity" if entry else "Record a completed activity")
    if entry is None and PREFILL_KEY in st.session_state:
        st.info("The draft supplied a neighborhood and linked project. Enter what actually happened. Nothing has been recorded yet.")
        st.button("Clear project prefill", on_click=discard_project_prefill)
    st.caption("Select Save activity before leaving this form to keep your changes.")
    editor(entry, labels, revision)
    if entry:
        with st.expander("Delete selected activity"):
            if st.checkbox("Confirm deleting this record", key=f"activity_delete_{revision}_{entry.id}"):
                if st.button("Delete activity"):
                    update_records(delete_activity(records, entry.id), "Activity deleted from this session.")

    with st.expander("Back up or restore activities"):
        st.write("JSON is the editable backup format. Restoring a backup replaces this session’s current list after validation.")
        backup_records = [replace(row, project=project_title(row.project_id, row.project)) for row in records]
        st.download_button("Download activity backup (JSON)", export_backup(backup_records), "heatwise-activities.json",
                           mime="application/json", on_click="ignore")
        upload = st.file_uploader("Activity backup JSON", type=["json"], max_upload_size=1, key=f"activity_upload_{revision}")
        if upload is None:
            return
        data = upload.getvalue()
        try:
            imported = import_backup(data, labels, report_date())
        except ValueError as exc:
            st.error(str(exc))
            return

        incoming = f"{len(imported)} {'activity' if len(imported) == 1 else 'activities'}"
        st.info(f"This backup contains {incoming}.")
        if records:
            current = f"{len(records)} {'activity' if len(records) == 1 else 'activities'}"
            st.warning(f"Restoring will replace {current} currently in this session. Download a backup first to keep a copy.")
        else:
            st.caption("This session has no saved activities.")
        backup_key = f"{revision}_{sha256(data).hexdigest()}"
        confirmed = st.checkbox("Replace my current activity list with this backup", key=f"activity_confirm_{backup_key}")
        restore = st.button("Restore activity backup", key=f"activity_restore_{backup_key}", disabled=not confirmed)
        if restore and confirmed:
            update_records(imported, f"Restored {incoming}.")


def show_impact(areas: pd.DataFrame | None):
    st.header("Community Impact")
    st.write("Review self-reported activities from this session. These counts describe recorded work and participation.")
    st.button("Open Activity Tracker", on_click=go_to_activity_view, args=("Activity Tracker",))
    records = session_records()
    if not records:
        st.info("No activity records yet. Record a completed activity in Activity Tracker or restore a JSON backup.")
        return
    if areas is None:
        st.info("The neighborhood directory is unavailable. Your current records stay in the session.")
        return

    labels = dict(zip(areas.nta_code, areas.neighborhood))
    available = sorted({row.area for row in records}, key=labels.get)
    months = sorted({row.occurred_on[:7] for row in records}, reverse=True)
    left, right = st.columns(2)
    kinds = left.multiselect("Filter by activity type", ACTIVITY_TYPES, placeholder="All activity types")
    codes = right.multiselect("Filter by neighborhood", available, format_func=labels.__getitem__, placeholder="All neighborhoods")
    month = st.selectbox("Filter by month", months, index=None, placeholder="All recorded months")
    projects = {project_key(row): project_title(row.project_id, row.project) for row in records if row.project}
    titles = list(projects.values())
    for (project_id, legacy_title), title in projects.items():
        if titles.count(title) > 1:
            projects[(project_id, legacy_title)] = f"{title} ({project_id[:8] if project_id else 'title only'})"
    project = st.selectbox(
        "Filter by related project", sorted(projects, key=projects.get), index=None,
        placeholder="All projects", format_func=projects.__getitem__,
    ) if projects else None
    filtered = filter_records(records, kinds, codes, month, project)
    if not filtered:
        st.info("No activities match these filters. Clear a filter to see more records.")
        return

    metrics = totals(filtered)
    columns = st.columns(4)
    columns[0].metric("Recorded activities", len(filtered))
    for column, (field, label) in zip(columns[1:], COUNT_FIELDS.items()):
        total, present = metrics[field]
        column.metric(label, f"{total:,}" if present else "Unknown")
        column.caption(f"Reported in {present} of {len(filtered)} activities")
    st.caption("Participant counts may include repeat attendance. Blank and inapplicable counts do not contribute to totals. These records have no independent verification.")

    kinds_data, month_data = breakdowns(filtered)
    for title, groups, axis in (
        ("Activities by category", kinds_data, "Activity category"),
        ("Activities by recorded month", month_data, "Month"),
    ):
        st.subheader(title)
        names, counts = zip(*groups)
        fig = go.Figure(go.Bar(x=names, y=counts, marker_color="#237456", text=counts))
        fig.update_layout(height=275, margin=dict(l=8, r=8, t=15, b=18), xaxis_title=axis, yaxis_title="Self-reported activities")
        fig.update_xaxes(type="category", automargin=True)
        fig.update_yaxes(rangemode="tozero", dtick=1 if max(counts) < 10 else None)
        st.plotly_chart(fig, alt=title + ". " + ", ".join(f"{name}: {count}" for name, count in groups))

    st.subheader("Activity by neighborhood")
    table = []
    for code, (count, values) in neighborhood_totals(filtered).items():
        row = {"Neighborhood": labels[code], "NTA": code, "Activities": count}
        for field, label in COUNT_FIELDS.items():
            total, present = values[field]
            row[label] = f"{total:,} ({present}/{count} reported)" if present else "Unknown"
        table.append(row)
    st.dataframe(table, hide_index=True)
    st.download_button("Download filtered summary (CSV)", summary_csv(filtered, labels),
                       "heatwise-activity-summary.csv", "text/csv", on_click="ignore")
