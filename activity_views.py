"""Local activity tracker UI."""
from datetime import date

import pandas as pd
import streamlit as st

from activities import (
    ACTIVITY_TYPES, COUNT_FIELDS, delete_activity, export_backup, from_form, import_backup, save_activity,
)
from reports import report_date

RECORDS_KEY = "heatwise_activity_records"
REVISION_KEY = "heatwise_activity_revision"
NOTICE_KEY = "heatwise_activity_notice"


def session_records():
    return st.session_state.setdefault(RECORDS_KEY, [])


def update_records(records, notice):
    st.session_state[RECORDS_KEY] = records
    st.session_state[REVISION_KEY] = st.session_state.get(REVISION_KEY, 0) + 1
    st.session_state[NOTICE_KEY] = notice
    st.rerun()


def editor(entry, labels, revision):
    def value(field, default=""):
        return getattr(entry, field) if entry else default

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
        project = st.text_input("Related project title (optional)", value("project"), max_chars=120)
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
            }, labels, today, confirmed=confirmed, activity_id=value("id", None))
            updated = save_activity(session_records(), record)
        except ValueError as exc:
            st.error(str(exc))
        else:
            update_records(updated, "Activity saved as self-reported.")


def show_tracker(areas: pd.DataFrame | None):
    st.header("Activity Tracker")
    st.write("Record community activities that took place. Draft plans and targets stay in Project Planner.")
    st.caption("Records are self-reported and stored only in this session. Leave out names, contact details, and private information. Download JSON to keep a copy.")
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
            "Related project": row.project or None, "Status": row.provenance,
        } for row in records], hide_index=True)
        selected = st.selectbox(
            "Activity to edit or delete", list(by_id), index=None,
            format_func=lambda key: f"{by_id[key].occurred_on} · {by_id[key].kind} · {labels[by_id[key].area]}",
            key=f"activity_edit_{revision}", placeholder="Leave blank to record a new activity",
        )
    else:
        selected = None
        st.info("No activity records in this session.")

    entry = by_id.get(selected)
    st.subheader("Edit activity" if entry else "Record a completed activity")
    editor(entry, labels, revision)
    if entry:
        with st.expander("Delete selected activity"):
            if st.checkbox("Confirm deleting this record", key=f"activity_delete_{revision}_{entry.id}"):
                if st.button("Delete activity"):
                    update_records(delete_activity(records, entry.id), "Activity deleted from this session.")

    with st.expander("Back up or restore activities"):
        st.write("JSON is the editable backup format. Restoring a backup replaces this session’s current list after validation.")
        st.download_button("Download activity backup (JSON)", export_backup(records), "heatwise-activities.json",
                           mime="application/json", on_click="ignore")
        upload = st.file_uploader("Activity backup JSON", type=["json"], max_upload_size=1, key=f"activity_upload_{revision}")
        if upload is not None:
            confirmed = st.checkbox("Replace my current activity list with this backup", key=f"activity_restore_{revision}")
            if confirmed and st.button("Restore activity backup"):
                try:
                    imported = import_backup(upload.getvalue(), labels, report_date())
                except ValueError as exc:
                    st.error(str(exc))
                else:
                    update_records(imported, f"Restored {len(imported)} self-reported activity records.")
