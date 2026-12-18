# Global Tech Layoffs Analytics (2020–2025)

A complete Python data analytics and visualization project examining global technology sector layoffs from **2020 to 2025**. It brings together data validation, exploratory data analysis (EDA), non-parametric statistical testing, company-clustered regression modeling, and a 6-tab interactive **Streamlit** dashboard.

> **Note on Data**: The primary dataset (`data/layoffs_clean.csv`, `813` records) is synthetically modeled for academic analysis after filtering out `87` incomplete entries (`Age_Group = "Not Disclosed"` or `Company_Financial_Status = "Unknown"`) from an initial `900`-row dataset. All results and regression estimates reflect modeled associations rather than real-world causal claims.

---

## Snapshot & Key Highlights

| Metric | Value |
|---|---|
| **Timeframe** | 2020–2025 |
| **Layoff Events** | 813 records across 486 unique companies |
| **Total Employees Laid Off** | 1,372,880 (`0` missing values, `0` duplicates) |
| **Layoff Severity** | Median `15.32%` (IQR `9.61%–25.81%`) · Mean `19.44%` · Mode `8.32%` |
| **Peak Year** | 2023 (`240` records, `449,520` laid off) |

### Core Analytical Findings
- **Concentration of Impact**: The largest 10% of layoff events account for `59.56%` of all reported job cuts.
- **Shifting Drivers**: `Cost Cutting` is the leading overall reason (`20.8%`), while `Automation / AI Adoption` grows to `39.4%` of layoffs in `2025`.
- **Company Size vs. Cut Severity**: `Startups` face substantially steeper median proportional cuts (`30.65%`) than `Mid-size` (`15.61%`) and `Large Enterprise` (`8.69%`) companies (Kruskal-Wallis $H = 421.27$, $p = 3.33 \times 10^{-92}$, $\epsilon^2 = 0.5176$), whereas large enterprises drive total headcount volume.
- **Financial Health**: Financially unstable (`19.92%` median) and loss-making (`18.96%` median) firms record steeper percentage cuts than profitable (`10.78%`) or revenue-growing (`11.64%`) firms (Kruskal-Wallis $H = 104.25$, $p = 1.22 \times 10^{-21}$).
- **Regression Model**: Company-clustered logit regression (`logit(Layoff_Percentage / 100) ~ Year_centered + Company_Size + Financial_Status`, $N = 813$ across `486` companies) achieves $R^2 = 0.561$ (Adj. $R^2 = 0.557$).

---

## Dashboard Features (`dashboard/app.py`)

Built with **Streamlit** and **Plotly**, the dashboard includes global sidebar filters (`Year`, `Country`, `Industry`, `Company Size`, `Financial Status`) and top-level KPI metrics across six views:

1. **Overview** — Annual layoff volume vs. median layoff % combo chart, country choropleth map, and industry breakdown.
2. **Why (Drivers)** — Ranked layoff reasons, interactive annual reason share (`%`), and `Reason × Financial Status` heatmap.
3. **Who (Depts & Roles)** — Department-level impact, top 15 job roles, age group distribution, and `Department × Age Group` heatmap.
4. **Companies** — Top 15 companies by headcount impact, median layoff % by company tier, log-scale workforce vs. layoff % bubble plot, and searchable table.
5. **Insights & Prevention** — Mitigation strategy breakdown, `Reason × Mitigation` heatmap, and dynamic `Finding → Evidence → Caveat & Action` cards.
6. **Statistical Analysis** — Descriptive statistics (`Mean`, `Median`, `Mode`, `Std Dev`, `IQR`, `Skewness`), quantile tables, Spearman correlations, Kruskal-Wallis + Holm-adjusted post-hoc tests, Chi-Square + Cramér's V, and company-clustered logit regression.

---

## Repository Layout

```text
├── data/
│   └── layoffs_clean.csv            # Clean consolidated dataset (813 rows × 18 columns)
├── dashboard/
│   └── app.py                       # 6-tab interactive Streamlit application
├── notebooks/
│   └── eda.ipynb                    # Exploratory Data Analysis notebook
├── reports/
│   ├── data_quality_note.md         # Validation checks, filtering summary & data caveats
│   ├── analysis.md                  # Full statistical hypothesis tests & regression output
│   └── charts/                      # 16 static PNG charts + 1 interactive Sankey HTML
├── scripts/
│   ├── phase1_prepare.py            # Dataset validation & data quality report generator
│   ├── generate_eda_notebook.py     # Reproducible generator for notebooks/eda.ipynb
│   └── phase5_stats.py              # Statistical testing & regression script
├── plan.md                          # Project execution plan
├── requirements.txt                 # Python dependencies
└── .gitignore
```

---

## Tech Stack

- **Data Processing & Statistics**: Python 3.11+, `pandas`, `numpy`, `scipy`, `statsmodels`, `scikit-learn`
- **Visualization & UI**: `Streamlit`, `Plotly`, `matplotlib`, `seaborn`, `squarify`
- **Notebooks & Export**: `JupyterLab`, `openpyxl`, `XlsxWriter`

---

## Running Locally

```powershell
# 1. Clone the repository
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>

# 2. Set up a virtual environment and install dependencies
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. (Optional) Regenerate validation and statistical reports
python scripts/phase1_prepare.py
python scripts/phase5_stats.py

# 4. Run the Streamlit dashboard
python -m streamlit run dashboard/app.py
```

---

## Documentation & Reports

- **Data Validation & Caveats**: [reports/data_quality_note.md](reports/data_quality_note.md)
- **Statistical & Regression Report**: [reports/analysis.md](reports/analysis.md)
- **EDA Notebook & Charts**: [notebooks/eda.ipynb](notebooks/eda.ipynb) and [reports/charts/](reports/charts/)
