# Source register

Status: ✅ confirmed reachable · 🔍 found, not yet downloaded · ❓ to locate

| Layer | Source | What it gives | Years | Status |
|---|---|---|---|---|
| 4 Space | IMF PortWatch `Daily_Ports_Data` FeatureServer | Daily port calls by vessel type, import/export volume estimates, per port | ~2019 → present (Vizag: 2,881 days) | ✅ script `src/fetch_portwatch.py` |
| 4 Space | IMF PortWatch ports database (`data/raw/portwatch/ports_database.csv`) | Port IDs, names, vessel mix, industries | snapshot | ✅ |
| 1 Ops | MoPSW *Update on the Indian Ports Sector* (half-yearly PDF, shipmin.gov.in) | Port-wise TRT, PBDT (total + port account), OSBD, capacity utilisation, traffic, commodity mix | rolling 4–5 yrs per edition | 🔍 collect every edition back to ~2014 |
| 1 Ops | MoPSW *Basic Port Statistics of India* (annual) | Long-run series used by RIS DP-300 and most DEA papers | 2000s → 2023-24 | ❓ |
| 1 Ops | data.gov.in / OGD (MoPSW datasets: avg PBDT, TRT, OSBD) | Same indicators as CSV | varies | 🔍 |
| 1 Ops | dataful.in datasets 20771 (TRT by vessel type), 20767 (PBDT by vessel type) | Port × year × vessel type, CSV | 2000-01 → 2024-25 | 🔍 secondary — re-derived from MoPSW; cite MoPSW as primary |
| 1 Ops | Port websites (e.g. kamarajarport.in/port-statistics/performance-indicator) | Cross-check | latest | 🔍 |
| 2 Finance | Each port authority's annual report / annual accounts (PDF) | Operating income, operating expenditure, surplus, capex | target 10 yrs | ❓ |
| 3 DEA inputs | Basic Port Statistics / annual reports | Berths, employees, capacity, equipment | | ❓ |
| Literature | `../Research/` PDFs (Detwal & Agrawal; RIS DP-300; PortWatch Methodology + FAQ; etc.) | Variable choice, model spec, limitation language | | ✅ |

## Known data-quality flags (feed the cleaning log)
- PortWatch merges **Mumbai + JNPA** into one port (port776); official stats keep them separate → aggregate official figures before comparing.
- Official SMP Kolkata reports **KDS and HDC separately**, matching PortWatch's two IDs.
- MoPSW Apr–Sep 2025-26 shows **Mumbai OSBD = 152,877 t**, versus about 20,000 in earlier years. Looks like a unit or entry error; verify against another edition before use.
- Paradip PBDT jumps 1.22 → 39.88 h (2023-24 → 2024-25) while port-account PBDT stays ~1.4 h. Total PBDT includes waiting the port isn't responsible for (cargo/shipper); decide which one DEA uses.
- MoPSW all-ports PBDT 2024-25 shows **23.55** in the trend figure but **23.38** in the table, so the same edition disagrees with itself.

## First PortWatch vs official look (FY 2021-22, MT)
PortWatch `import + export` estimate vs official cargo handled (RIS DP-300 Table 1, from MoPSW):
| Port | Official | PortWatch | Hypotheses to test |
|---|---|---|---|
| Deendayal | 127.1 | 31.7 | Vadinar offshore crude SBMs outside port polygon? coastal cargo excluded? |
| Paradip | 116.1 | 64.1 | Coastal coal (Paradip is a big coastal-shipping port) not counted as import/export |
| Kolkata KDS | 15.3 | 1.4 | River port ~200 km upstream; AIS reception / polygon / small vessels below threshold |
| Visakhapatnam | 69.3 | 75.9 | PortWatch polygon may include Gangavaram (private) next door |
- **FY 2025-26 is partial** (Apr 1 – Nov 20, 2026); never compare it with full years.
- PortWatch volume = international trade estimate only; official = overseas + coastal. Compare like-with-like (official *overseas* cargo) before calling any gap a finding.
