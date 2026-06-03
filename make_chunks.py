# make_chunks.py
import pandas as pd
import json
from pathlib import Path
from tqdm import tqdm

CLEAN_CSV = Path("catalog_cleaned.csv")   # output from load_clean.py
OUT_DIR = Path("chunks")
OUT_DIR.mkdir(exist_ok=True)

OUT_FILE = OUT_DIR / "catalog_chunks.jsonl"

def row_to_chunk(row, idx):
    part_no = row.get("part_number") or row.get("part_no") or row.get("part")
    manufacturer = row.get("manufacturer") or row.get("supplier") or ""
    desc = row.get("description") or row.get("type") or ""

    lines = []
    lines.append(f"Part: {part_no}")
    if manufacturer:
        lines.append(f"Manufacturer: {manufacturer}")
    if desc and desc != "nan":
        lines.append(f"Description: {desc}")

    numeric_keys = []
    for col in row.index:
        if col.endswith("_num"):
            numeric_keys.append(col)
        elif any(t in col.lower() for t in ["torque","load","speed","rpm","power","cost","diameter","bore","width","length"]):
            val = row[col]
            if pd.notna(val) and str(val).strip() != "":
                lines.append(f"{col}: {val}")

    for nk in numeric_keys:
        base = nk[:-4]  # remove _num
        val = row[nk]
        if pd.notna(val):
            lines.append(f"{base}: {val}")

    text = "\n".join(lines)
    metadata = {
        "id": str(idx),
        "part_number": part_no,
        "manufacturer": manufacturer
    }
    return metadata, text

def main():
    if not CLEAN_CSV.exists():
        print("catalog_cleaned.csv missing!")
        return

    df = pd.read_csv(CLEAN_CSV)
    print("Creating chunks for:", len(df), "rows")

    with OUT_FILE.open("w", encoding="utf-8") as f:
        for idx, row in tqdm(df.iterrows(), total=len(df)):
            meta, text = row_to_chunk(row, idx)
            record = {"id": meta["id"], "text": text, "metadata": meta}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("\nChunks saved to:", OUT_FILE.resolve())
    print("First chunk preview:")
    with open(OUT_FILE, "r", encoding="utf-8") as f:
        print(f.readline())

if __name__ == "__main__":
    main()
