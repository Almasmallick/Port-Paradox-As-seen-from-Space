# Reference repo review (2026-11-27)

Zips in `../Research/pipeline github repos/`. Read as text only; no code from them was run or copied into this project.
Rule: **reuse a library = install it and import it** (its licence then only needs crediting). **Copying code** needs a permissive licence (MIT / BSD / Apache) and the licence notice kept. **No licence = all rights reserved**: read for ideas only.

| Repo | Licence (from its LICENSE file) | What is useful for us | Verdict |
|---|---|---|---|
| pandas | BSD-3 | `melt` / `wide_to_long` for the CLEAN wide → long CSV step | Use as library (already installed) |
| statsmodels | BSD-3 | ExponentialSmoothing / ARIMA + `get_forecast().summary_frame()` intervals (Layer 5a); `STL` decomposition for monthly PortWatch (Q10) | Use as library |
| skforecast | BSD-3 | `backtesting_forecaster` for the FY2019-25 backtest | Optional; statsmodels + a hand-written backtest loop is enough |
| DEAPack (`deapack`, already our DEA library) | **GPL-3.0** | CCR/BCC, scale efficiency, Malmquist | Using it privately is fine. **If the project repo goes public**, GPL code linked into ours is safest under a GPL-3 licence for our code. Alternative: pyDEA (MIT). *Decision for Almas.* |
| pyDEA (araith) | MIT | CCR/BCC via PuLP; GUI + CLI | Fallback DEA library / cross-check of DEAPack results on the same input file |
| pointblank | MIT | validation plans and HTML reports | Skip for now: our checks are a few asserts + a CSV (see `src/build_clean_v1.py`). Revisit only if the validation report needs to look polished |
| dlt | Apache-2.0 | loading into BigQuery | Skip: BigQuery console CSV upload is enough at this size |
| freight-radar | MIT | (1) ArcGIS paging with a **row-count completeness check** (we already do this in `src/fetch_portwatch.py`); (2) STL residual + rolling z-score + PELT change-point gate to flag disruptions (idea for Q10/Q14: date COVID and Red Sea breaks objectively); (3) holiday-window suppression (idea: Diwali/monsoon instead of Lunar New Year); (4) every number carries source + method + date | Learn from; small functions could be adapted with the MIT notice, but rewrite in our simpler style (theirs is async, heavy) |
| watching_trade_public | **none** | `36/37/38_portwatch_*`: pre-committed comparison window, Spearman rank correlation of official vs PortWatch, calibrate first where truth exists | **Ideas only, do not copy.** The method (match like with like, rank correlation, fix the window before looking) is directly relevant to Q9 |
| Maritime-Port-Performance-Analysis-Project | **none** | UNCTAD EDA + Streamlit/PowerBI screenshots, no code | Dashboard layout ideas only |
| Maritime_Vessel_Tracking | MIT | Django live-AIS app | Not relevant (we don't use raw AIS) |
| Excel (DataForScience) | MIT | pandas ↔ Excel teaching notebooks | Learning material only |

## Two findings that affect the project, not just the code
1. **PortWatch redistribution.** The watching_trade_public README states that IMF terms allow research use **with attribution but not redistribution**, so it re-downloads instead of shipping data. If that's right, our raw PortWatch files (`data/raw/portwatch/`, `excel/portwatch_daily_12ports_RAW.csv`, the PortWatch sheets inside the RAW/CLEAN workbooks) must **not** be pushed to a public GitHub repo; ship `src/fetch_portwatch.py` instead. **Verify on the IMF PortWatch terms page before deciding** (this is a third party's reading), including whether aggregated charts on Tableau Public are allowed.
2. **DEAPack is GPL-3** (above).

## Second batch (2026-11-29): `../Research/github repo/`
Read as text only (`unzip -l` / README / LICENSE); nothing run or copied.

| Repo | Licence | What it is | Verdict |
|---|---|---|---|
| Maritime-Port-Efficiency-Analysis | none | Excel workbook + dashboard PNG; 700 global port records, "High efficiency" if turnaround < 1.5 days | Not useful: no code, different data, arbitrary KPI cut-off. Dashboard image = layout idea at most |
| berth-allocation-problems | GPL-3.0 | Berth-allocation optimisation instances (Port of Barcelona 2024) + best known solutions | Out of scope: terminal scheduling, not port-level performance |
| port-dwell-analytics | none | LLM "skill" pipeline on **synthetic** container dwell data; clustering + Holt-Winters with MAPE/RMSE train-test split | Ideas only: same train/test + MAPE pattern we plan for Module E (statsmodels does it natively). Synthetic data, so no findings to cite |
| Maritime-Port-Performance-Analysis-Project | none | (already reviewed above) | — |

Also in `../Research/`: `average_turnaround_time_across_major_ports_in_india_from_financial_year_1991_to_2025_in_days.csv` (Statista, secondary). Possible long-run TRT context chart for the report only, never mixed with BPS values.
