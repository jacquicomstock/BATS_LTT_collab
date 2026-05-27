import pandas as pd

bottle_file = r"C:\Users\jacqu\Desktop\Research\Projects\BIOSSCOPE\LTT_Collab\3782_v9_bats_bottle_merged_duplicate.csv"
metadata_file = r"C:\Users\jacqu\Desktop\Research\Projects\BIOSSCOPE\LTT_Collab\BATS_V4_metadata.csv"

outfile = r"C:\Users\jacqu\Desktop\Research\Projects\BIOSSCOPE\LTT_Collab\BATS_V4_metadata_bats_bottle.csv"

bottles = pd.read_csv(bottle_file, na_values=["", "NA", "NaN"])
metadata = pd.read_csv(metadata_file, na_values=["", "NA", "NaN"])

bottles.columns = (
    bottles.columns
    .str.strip()
    .str.replace("\ufeff", "", regex=False)
)

metadata.columns = (
    metadata.columns
    .str.strip()
    .str.replace("\ufeff", "", regex=False)
)

if "Bottle_ID" not in bottles.columns:
    raise ValueError(f"Bottle_ID not found in bottle file. Columns: {bottles.columns.tolist()}")

if "Bottle_ID" not in metadata.columns:
    raise ValueError(f"Bottle_ID not found in metadata file. Columns: {metadata.columns.tolist()}")

bottles["Bottle_ID"] = bottles["Bottle_ID"].astype(str)
metadata["Bottle_ID"] = metadata["Bottle_ID"].astype(str)

merged = bottles.merge(
    metadata,
    on="Bottle_ID",
    how="inner",
    suffixes=("", "_metadata")
)

print(f"Bottle rows before metadata merge: {len(bottles)}")
print(f"Metadata rows: {len(metadata)}")
print(f"Rows after inner merge: {len(merged)}")
print(f"Rows removed: {len(bottles) - len(merged)}")

merged.to_csv(outfile, index=False)

print(f"Saved: {outfile}")
