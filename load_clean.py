# load_clean.py
import pandas as pd
from pathlib import Path
import re

CSV_PATH = Path("catalog.csv")  # put your catalog.csv in project root

def normalize_number(x):
    """Extract first numeric value from a string and return float, else None."""
    if pd.isna(x):
        return None
    s = str(x).strip()
    # remove commas and common units (keep numbers and decimals)
    s = s.replace(",", "")
    # common replacements: 'kN' -> '000' only if clearly numeric with k prefix? We'll keep simple extraction
    m = re.search(r"[-+]?[0-9]*\.?[0-9]+", s)
    return float(m.group()) if m else None

def clean_df(df: pd.DataFrame) -> pd.DataFrame:
    # Trim whitespace for string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    # Create numeric columns for likely numeric fields
    possible_numeric_tokens = [
        "cost", "price", "lead", "time", "c0", "c ", "c,",
        "dynamic", "static", "load", "torque", "speed", "rpm",
        "od", "id", "width", "thickness", "diameter", "dia"
    ]

    for col in df.columns:
        low = col.lower()
        if any(token in low for token in possible_numeric_tokens):
            new_col = col + "_num"
            try:
                df[new_col] = df[col].apply(normalize_number)
            except Exception:
                df[new_col] = None

    return df

def main():
    if not CSV_PATH.exists():
        print(f"CSV not found at: {CSV_PATH.resolve()}")
        print("Please place your catalog.csv file in the project root folder and re-run.")
        return

    print("Loading:", CSV_PATH)
    df = pd.read_csv(CSV_PATH)
    print("Raw rows:", len(df))
    df_clean = clean_df(df)

    out_path = Path("catalog_cleaned.csv")
    df_clean.to_csv(out_path, index=False)
    print("Saved cleaned CSV to:", out_path.resolve())
    print("Preview (first 5 rows):")
    with pd.option_context('display.max_columns', None):
        print(df_clean.head(5).to_string())

if __name__ == "__main__":
    main()
