# remember to conda activate ltt_collab for the conda workspace for this project

import pandas as pd
import numpy as np

infile = "C:\\Users\\jacqu\\Desktop\\Research\\Projects\\BIOSSCOPE\\LTT_Collab\\3782_v9_bats_bottle_trim.csv"
outfile = "C:\\Users\\jacqu\\Desktop\\Research\\Projects\\BIOSSCOPE\\LTT_Collab\\3782_v9_bats_bottle_merged_duplicate.csv"
depth_tolerance_m = 3

df = pd.read_csv(infile, na_values=["", "NA", "NaN"])

base_cols = ["Cruise_num", "Cast_num"]

print(df.columns.tolist())

df = df.sort_values(base_cols + ["Depth"]).copy()

def assign_depth_groups(g):
    g = g.sort_values("Depth").copy()

    group_id = []
    current_group = 0
    group_start_depth = None

    for depth in g["Depth"]:
        if pd.isna(depth):
            current_group += 1
            group_start_depth = np.nan
        elif group_start_depth is None or pd.isna(group_start_depth):
            group_start_depth = depth
        elif abs(depth - group_start_depth) > depth_tolerance_m:
            current_group += 1
            group_start_depth = depth

        group_id.append(current_group)

    g["depth_merge_group"] = group_id
    return g

parts = []

for _, g in df.groupby(base_cols, dropna=False):
    parts.append(assign_depth_groups(g))

df = pd.concat(parts, ignore_index=True)

group_cols = base_cols + ["depth_merge_group"]

# Keep one output row per original bottle
bottle_rows = df[
    group_cols + ["Bottle_ID", "Bottle_num"]
].copy()

# Optional: preserve the original bottle depth before replacing Depth with merged mean depth
bottle_rows["Original_Depth"] = df["Depth"]

id_cols = {
    "ISO_DateTime_UTC", "Latitude", "Longitude", "Vessel",
    "Cruise_type", "yyyymmdd", "time", "decimal_year"
}

qf_cols = [c for c in df.columns if c.startswith("QF_") or c == "QF_bottle"]

depth_cols = {"Depth", "Depth_target"}

measurement_cols = [
    c for c in df.columns
    if c not in id_cols
    and c not in qf_cols
    and c not in depth_cols
    and c not in group_cols
    and c not in {"Bottle_ID", "Bottle_num"}
    and pd.api.types.is_numeric_dtype(df[c])
]

def first_nonnull(x):
    x = x.dropna()
    return x.iloc[0] if len(x) else np.nan

def unique_join(x):
    vals = x.dropna().astype(str).unique()
    return ";".join(vals) if len(vals) else np.nan

agg = {}

for c in id_cols:
    if c in df.columns:
        agg[c] = first_nonnull

# Merged representative depth
agg["Depth"] = "mean"

if "Depth_target" in df.columns:
    agg["Depth_target"] = "mean"

# Average measurements across replicate bottles
for c in measurement_cols:
    agg[c] = "mean"

# Keep all QC flags seen in the replicate group
for c in qf_cols:
    if c in df.columns:
        agg[c] = unique_join

merged_groups = (
    df
    .groupby(group_cols, dropna=False)
    .agg(agg)
    .reset_index()
)

replicate_info = (
    df
    .groupby(group_cols, dropna=False)
    .agg(
        n_bottles_merged=("Bottle_ID", "count"),
        depth_min=("Depth", "min"),
        depth_max=("Depth", "max"),
    )
    .reset_index()
)

replicate_info["depth_range_m"] = (
    replicate_info["depth_max"] - replicate_info["depth_min"]
)

merged_groups = merged_groups.merge(replicate_info, on=group_cols, how="left")
merged_groups["depth_merge_warning"] = (
    merged_groups["depth_range_m"] > depth_tolerance_m
)

# Repeat the merged values across the original bottle rows
merged = bottle_rows.merge(
    merged_groups,
    on=group_cols,
    how="left"
)

merged.to_csv(outfile, index=False)
