"""Summarize self-reported activity counts without imputing missing measures."""
from collections import Counter, defaultdict
import csv
from io import StringIO

from activities import COUNT_FIELDS, PROVENANCE


def project_key(row):
    return (row.project_id, "") if row.project_id else (None, row.project)


def filter_records(records, kinds, areas, month=None, project=None):
    return [
        row for row in records
        if (not kinds or row.kind in kinds)
        and (not areas or row.area in areas)
        and (month is None or row.occurred_on.startswith(month))
        and (project is None or project_key(row) == project)
    ]


def totals(records):
    result = {}
    for field in COUNT_FIELDS:
        known = [getattr(row, field) for row in records if getattr(row, field) is not None]
        result[field] = (sum(known) if known else None, len(known))
    return result


def neighborhood_totals(records):
    by_area = defaultdict(list)
    for row in records:
        by_area[row.area].append(row)
    return {code: (len(rows), totals(rows)) for code, rows in sorted(by_area.items())}


def breakdowns(records):
    kinds = Counter(row.kind for row in records)
    months = Counter(row.occurred_on[:7] for row in records)
    return sorted(kinds.items()), sorted(months.items())


def summary_csv(records, labels):
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(["nta_code", "neighborhood", "activities", *(
        column for field in COUNT_FIELDS for column in (field, f"{field}_records_reporting")
    ), "provenance"])
    for code, (count, metrics) in neighborhood_totals(records).items():
        writer.writerow([code, labels[code], count, *(
            value for field in COUNT_FIELDS for value in metrics[field]
        ), PROVENANCE])
    return stream.getvalue().encode("utf-8")
