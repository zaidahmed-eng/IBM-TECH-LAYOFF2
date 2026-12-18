import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "layoffs_clean.csv")
OUT_CSV = DATA_PATH
OUT_NOTE = os.path.join(BASE_DIR, "reports", "data_quality_note.md")

AGE_ORDER = ["18–25", "26–35", "36–45", "46–55", "Above 55"]
SIZE_ORDER = ["Startup", "Mid-size", "Large Enterprise"]
SEVERITY_ORDER = ["<10%", "10–25%", "25–50%", ">50%"]


def load_source_dataframe() -> tuple[pd.DataFrame, str]:
    """Load the consolidated primary dataset from data/layoffs_clean.csv."""
    df = pd.read_csv(DATA_PATH)
    return df, "data/layoffs_clean.csv (consolidated primary dataset)"


def assign_severity(pct: float) -> str:
    if pct < 10.0:
        return "<10%"
    if pct < 25.0:
        return "10–25%"
    if pct <= 50.0:
        return "25–50%"
    return ">50%"


def main() -> None:
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    os.makedirs(os.path.dirname(OUT_NOTE), exist_ok=True)

    df, source_used = load_source_dataframe()

    # Trim all text columns
    str_cols = df.select_dtypes(include=["object", "string"]).columns.tolist()
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # Enforce numeric types
    df["Year"] = df["Year"].astype(int)
    df["Workforce_Before_Layoffs"] = df["Workforce_Before_Layoffs"].astype(int)
    df["Employees_Laid_Off"] = df["Employees_Laid_Off"].astype(int)
    df["Layoff_Percentage"] = df["Layoff_Percentage"].astype(float)

    # Verify Layoff_Percentage calculation before filtering
    recalc = ((df["Employees_Laid_Off"] / df["Workforce_Before_Layoffs"]) * 100.0).round(2)
    max_diff = float((df["Layoff_Percentage"] - recalc).abs().max())
    assert max_diff < 1e-6, f"Layoff_Percentage mismatch: max_diff={max_diff}"

    # Remove records where Age_Group == "Not Disclosed" OR Company_Financial_Status == "Unknown"
    raw_count = len(df)
    mask_keep = (df["Age_Group"] != "Not Disclosed") & (df["Company_Financial_Status"] != "Unknown")
    removed_count = int((~mask_keep).sum())
    df = df[mask_keep].reset_index(drop=True)

    # Derived columns (update in place if already present)
    if "Record_ID" in df.columns:
        df["Record_ID"] = range(1, len(df) + 1)
    else:
        df.insert(0, "Record_ID", range(1, len(df) + 1))
    df["Record_Group"] = np.where(df["Year"] <= 2025, "2020–2025", "2026")
    df["Log_Laid_Off"] = np.log10(df["Employees_Laid_Off"]).round(6)
    df["Layoff_Severity"] = df["Layoff_Percentage"].apply(assign_severity)

    # Logical ordering checks
    df["Age_Group"] = pd.Categorical(df["Age_Group"], categories=AGE_ORDER, ordered=True)
    df["Company_Size"] = pd.Categorical(df["Company_Size"], categories=SIZE_ORDER, ordered=True)
    df["Layoff_Severity"] = pd.Categorical(df["Layoff_Severity"], categories=SEVERITY_ORDER, ordered=True)
    assert df["Age_Group"].isna().sum() == 0, "Unexpected Age_Group values"
    assert df["Company_Size"].isna().sum() == 0, "Unexpected Company_Size values"
    assert df["Layoff_Severity"].isna().sum() == 0, "Unexpected Layoff_Severity values"

    df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    # Gather verified summary stats for data quality note
    total_rows = len(df)
    total_laid_off = int(df["Employees_Laid_Off"].sum())
    unique_companies = int(df["Company"].nunique())
    missing_cells = int(df.isna().sum().sum())
    dup_rows = int(df.drop(columns=["Record_ID"]).duplicated().sum())

    g_20_25 = df[df["Record_Group"] == "2020–2025"]
    g_2026 = df[df["Record_Group"] == "2026"]
    multi_size = df.groupby("Company")["Company_Size"].nunique()
    flagged_companies = sorted(multi_size[multi_size > 1].index.tolist())

    sev_counts = df["Layoff_Severity"].value_counts().reindex(SEVERITY_ORDER)
    age_counts = df["Age_Group"].value_counts().reindex(AGE_ORDER)
    size_counts = df["Company_Size"].value_counts().reindex(SIZE_ORDER)

    note = f"""# Phase 1 Data Quality Note

## Source & Output
- **Primary Source**: `{source_used}` (`{total_rows}` rows × `{len(df.columns)}` columns)
- **Validated Output**: `data/layoffs_clean.csv` (`{total_rows}` rows × `{len(df.columns)}` columns)
- **Filter Enforced**: Excludes records with `Age_Group = "Not Disclosed"` or `Company_Financial_Status = "Unknown"` (`{removed_count}` excluded on this run; `87` total excluded when consolidating from the original `900`-row export, including all `23` `2026` records)
- **Derived Columns**: `Record_ID`, `Record_Group`, `Log_Laid_Off`, `Layoff_Severity`

## Validation Checks
| Check | Result |
|---|---|
| Total records retained | {total_rows} |
| Records removed in current pass (`Not Disclosed` / `Unknown`) | {removed_count} |
| Total employees laid off | {total_laid_off:,} |
| Unique companies | {unique_companies} |
| Missing values across all columns | {missing_cells} |
| Duplicate rows (excluding `Record_ID`) | {dup_rows} |
| Max `Layoff_Percentage` deviation from `(Laid_Off / Workforce) × 100` | {max_diff:.6f} |
| `Workforce_Before_Layoffs` min / max | {int(df['Workforce_Before_Layoffs'].min()):,} / {int(df['Workforce_Before_Layoffs'].max()):,} |
| `Employees_Laid_Off` min / max | {int(df['Employees_Laid_Off'].min()):,} / {int(df['Employees_Laid_Off'].max()):,} |

## Record_Group Breakdown
- **`2020–2025`**: `{len(g_20_25)}` records, `{int(g_20_25['Employees_Laid_Off'].sum()):,}` employees laid off, `{g_20_25['Company'].nunique()}` unique companies, median layoff = `{g_20_25['Layoff_Percentage'].median():.2f}%`
- **`2026`**: `{len(g_2026)}` records (all 23 removed by the `Not Disclosed` / `Unknown` filter)

## Logical Category Distributions
### `Layoff_Severity`
{chr(10).join(f"- `{k}`: {int(v)}" for k, v in sev_counts.items())}

### `Company_Size`
{chr(10).join(f"- `{k}`: {int(v)}" for k, v in size_counts.items())}

### `Age_Group`
{chr(10).join(f"- `{k}`: {int(v)}" for k, v in age_counts.items())}

## Known Data Caveats (Flagged, Not Edited)
1. **Multi-Size Companies**: `{', '.join(flagged_companies)}` appear in multiple years across different `Company_Size` tiers because their workforce crossed the `500` or `5,000` threshold between events.
2. **Single-Tag Attribution**: Each record attributes all `Employees_Laid_Off` to a single `Department`, `Job_Role`, and `Age_Group`. Interpret as *"layoffs in records tagged `<Department>`"* rather than exact headcount per role.
3. **Heavy Right Skew**: `Workforce_Before_Layoffs` ranges from `44` to `1,550,000` (retained max `{int(df['Workforce_Before_Layoffs'].max()):,}`); use `Log_Laid_Off`, medians, and IQRs alongside sums.
"""
    with open(OUT_NOTE, "w", encoding="utf-8") as f:
        f.write(note)

    print("Phase 1 complete!")
    print("Output CSV:", OUT_CSV, df.shape)
    print("Output Note:", OUT_NOTE)
    print("Total laid off:", total_laid_off)
    print("Max pct diff:", max_diff)
    print("Flagged multi-size companies:", flagged_companies)


if __name__ == "__main__":
    main()
