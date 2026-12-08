"""Descriptive comparisons for verified neighborhood measurements."""
import pandas as pd


def difference_text(first: float, second: float) -> str:
    difference = round(first - second, 2)
    if not difference:
        return "the same canopy percentage at the displayed precision"
    direction = "higher" if difference > 0 else "lower"
    return f"{abs(difference):.2f} percentage points {direction}"


def comparison_notes(areas: pd.DataFrame, median: float | None) -> list[str]:
    """Summarize the first two selections and report the benchmark for each."""
    notes = []
    if len(areas) >= 2:
        first, second = areas.iloc[0], areas.iloc[1]
        if pd.notna(first.hvi) and pd.notna(second.hvi):
            relation = "the same as" if first.hvi == second.hvi else ("higher than" if first.hvi > second.hvi else "lower than")
            notes.append(
                f"{first.neighborhood} has HVI {int(first.hvi)}, {relation} "
                f"{second.neighborhood} (HVI {int(second.hvi)})."
            )
        if pd.notna(first.canopy_pct) and pd.notna(second.canopy_pct):
            notes.append(
                f"Tree canopy is {first.canopy_pct:.2f}% in {first.neighborhood} and {second.canopy_pct:.2f}% in "
                f"{second.neighborhood}. The first value is {difference_text(first.canopy_pct, second.canopy_pct)}."
            )

    for area in areas.itertuples():
        if pd.isna(area.hvi):
            notes.append(f"{area.neighborhood} has no published HVI in this dataset.")
        if pd.isna(area.canopy_pct):
            notes.append(f"{area.neighborhood} has no available tree canopy percentage.")
        elif median is not None:
            notes.append(
                f"{area.neighborhood} has {area.canopy_pct:.2f}% canopy, "
                f"{difference_text(area.canopy_pct, median)} compared with the NYC reference."
            )
    return notes


def canopy_by_borough_and_hvi(data: pd.DataFrame) -> pd.DataFrame:
    """Compare medians of known canopy values within each scored borough/category."""
    scored = data.dropna(subset=["hvi"])
    groups = scored.groupby(["borough", "hvi"], as_index=False).agg(
        areas=("hvi", "size"), with_canopy=("canopy_pct", "count"), median_canopy=("canopy_pct", "median"),
    )
    groups["without_canopy"] = groups.areas - groups.with_canopy
    return groups
