<div align="center">

# The Port Paradox, Seen from Space

### India's 12 major ports moved **50% more cargo** in 14 years.<br>They lost **a sixth of their market share**, and their margins grew by **cutting cost, not by earning more**.<br>Then I checked the official story **from orbit**.

**[▶ Explore the live research site](https://the-port-paradox.vercel.app)** · [Research report (PDF)](https://the-port-paradox.vercel.app/downloads/The_Port_Paradox_Research_Report.pdf) · [Presentation](https://the-port-paradox.vercel.app/downloads/The_Port_Paradox_Presentation.pptx)

![Scope](https://img.shields.io/badge/scope-12%20major%20ports%20·%20FY2010--11→FY2024--25-2c4a38)
![Claims](https://img.shields.io/badge/report%20claims%20re--verified%20on%20every%20build-79%2F79-2c4a38)
![Satellite](https://img.shields.io/badge/IMF%20PortWatch-AIS%20ship--tracking-9a4732)
![Stack](https://img.shields.io/badge/Python%20·%20SQL%20·%20Excel%20·%20Tableau%20·%20React-1f1b16)

</div>

---

## The question

> **Are India's major ports turning cargo growth into operational efficiency and financial strength, and does independent satellite data agree with what they report?**

It started inside one port's accounts. As a finance intern at the Visakhapatnam Port Authority I saw operating income rise about 13% while costs rose faster. This project widens that observation to **all 12 major port authorities, across 15 financial years**, and tests it against an independent witness: ships tracked from space.

---

## The paradox in seven numbers

| | Then → Now | What it means |
|---|---|---|
| 🚢 **Cargo handled**, 12 major ports | **570 → 855 MT** (+50%) | The ports got bigger |
| 📉 **Share of India's port cargo** | **64.4% → 53.5%** | Private and state ports grew 6.3% a year and took **60%** of all new cargo |
| 🎯 **Two ports carry the system** | Paradip + Deendayal = **57%** of the 12-port increase | "System averages" describe two ports more than twelve |
| ⏱ **Ship turnaround**, old definition | **127 → 66 hours** | Easy gains captured before FY2019-20; the revised series has stalled |
| 💰 **Operating ratio** (cost ÷ income) | **65.9% → 42.6%** | Finances look far stronger… |
| 🪙 **Real revenue per tonne** | **₹247.7 → ₹248.5** | …but a tonne earns what it did 14 years ago. Real cost per tonne fell **34%**. |
| 🛰 **Overseas cargo growth**, official vs satellite | **5.78% vs 5.84% a year** | From orbit, the system's growth checks out. Port by port, direction agrees only ~70% of the time. |

**The paradox is not that growth failed to produce financial strength. It is that financial strength never needed growth.** Slow-growing ports improved their ratios as much as fast ones. And one port shows the gap between operations and finance most sharply: **Deendayal's turnaround time doubled (61 → 126 h) while it stayed among the strongest ports financially, using about half its stated capacity.**

---

## Forecasting: where the ports go next

Forecasts are **conditional extrapolations**, not targets. Every model was chosen by **rolling-origin backtest** before it was allowed to forecast.

| | Result |
|---|---|
| **FY2029-30 cargo, 12 ports** | **946 MT**, 80% range **884 – 1,091 MT** (≈2.1% a year, slower than the recent 3.9%) |
| **System model backtest** | **6.0%** average error vs **9.2%** for a "no change" guess |
| **System capacity used, FY2029-30** | **56%**: plenty of room *overall*… |
| **…but pressure is local** (central / high case, at today's capacity) | Mumbai **79% / 104%** · JNPA **70% / 100%** · Kamarajar **64% / 105%** · Kolkata **69% / 83%** |
| **Why 2047 is shown only as scenarios** | Models fitted on data to FY2009-10 **overshot FY2024-25 by 74–90%**. A c.2008 national plan expected **1,595 MT** by 2025-26; the ports handled **855**. |

**Three paths to FY2046-47** (with 1,728 MTPA of capacity in place):

| Scenario | FY2046-47 cargo | Capacity used |
|---|---|---|
| S1 · Trend (damped ETS) | 1,373 MT | 79% |
| S2 · Energy transition + green ammonia | 1,158 MT | 67% |
| S3 · Policy target path (Maritime India Vision) | 1,648 MT | 95% |

Under the transition path, **coal falls to ~103 MT instead of ~241 MT**, and green ammonia adds back about 28 MT: *a new role, not the same tonnes.*

Port-level forecasts for all 12 ports (lower / central / upper) are on each port's page of the [live site](https://the-port-paradox.vercel.app).

---

## The satellite check

Large ships broadcast their position (AIS). The **IMF's PortWatch** turns those signals into daily port calls and trade estimates. I aggregated daily calendar data to Indian financial years and compared it with official **overseas** cargo (satellites cannot see coastal trade).

- ✅ **System level:** 5.78% vs 5.84% growth a year: near-perfect agreement.
- ⚠️ **Port level:** weaker. Deendayal's satellite estimate is only **~31%** of its official overseas tonnes (offshore oil terminals may sit outside the PortWatch boundary: unresolved). **92%** of Paradip's recent growth was coastal, invisible from orbit. Mumbai and JNPA share one PortWatch area.
- **Verdict:** AIS is a powerful *monitoring layer*, not ground truth. It corroborates **activity**, never financial accounts.

---

## How it was built

```
MoPSW Basic Port Statistics (20 editions, PDF) ─┐
Port annual accounts (Mumbai bridge)            ├─► Python + Excel cleaning ─► SQL ─► analysis notebook ─► 80 output tables
IMF PortWatch daily AIS data                    │                                                         │
World Bank GDP deflator                         ┘                                                         ▼
                                    Research report (PDF) · Presentation · Tableau · Website
                                    └─ 79 report claims re-verified automatically on every website build
```

**Analytical modules**

| Module | What it does |
|---|---|
| **A · Growth & operations** | CAGR by period; turnaround, pre-berthing detention, idle time, berth productivity; trend classes with thresholds fixed *before* results |
| **B · Finance** | Operating ratio rebuilt from printed lines; real revenue and cost per tonne (constant FY2024-25 ₹) |
| **C · Capacity** | Utilisation, headroom, capacity-productivity classes |
| **D · From space** | PortWatch → financial years; growth and direction agreement vs official overseas cargo |
| **E · Outlook** | Backtested univariate models (naive, drift, linear, damped ETS); 80% intervals from past errors; FY2030 capacity adequacy |
| **F · Synthesis** | Problem register, root-cause hypotheses, international benchmarks, 11 prioritised recommendations |
| **X · Extension** | 2047 scenarios, energy transition, climate (cyclone disruption from AIS), future-readiness evidence matrix (37 sources) |

**Integrity rules (non-negotiable)**

- 🔒 **Never join broken series.** Turnaround time changed definition in FY2019-20; the two periods are analysed separately.
- 🧾 **Operating surplus ≠ profit.** Mumbai ran operating surpluses yet made a loss in **11 of 15 years**; in FY2024-25 pension and gratuity (₹2,494 cr) were **1.83×** its operating surplus.
- 🏗 **Kolkata is one authority, two docks.** Money is summed; ship times stay dock-level.
- 🏷 **Every figure is labelled** measured, calculated, forecast, scenario or interpretation. Association is not causation.
- ✅ **79 / 79 claims** are re-checked against the analysis tables whenever the site's data are rebuilt. The build refuses to publish if one fails.

---

## The website

**[the-port-paradox.vercel.app](https://the-port-paradox.vercel.app)**: an editorial research site rather than a dashboard.

- **Scroll-scrubbed aerial film** opening the story.
- **Interactive India map** (Survey of India boundary): click a port, the map flies to its coast, its research chapter opens.
- **12 port chapters**: identity and history, operations, finance dashboard, capacity, satellite check, the port's own paradox, diagnosis and outlook with lower / central / upper forecasts.
- **Every chart is inspectable** year by year (pointer, touch or keyboard).
- **Five future themes**: FY2030 outlook, energy transition, capacity, satellite monitoring, resources from space.
- Built with **React 19 · TypeScript · Vite**, no backend, no chart library: hand-built SVG.

```bash
cd website
npm ci
npm run dev        # local site
npm run build      # release guard → typecheck → build → guard on output
npm run data       # (local) rebuild site data from the analysis tables; re-verifies all 79 claims
```

---

## Repository map

| Folder | Contents |
|---|---|
| `data/` | Cleaned panel (raw third-party files stay local) |
| `src/` | Python extraction and cleaning pipeline |
| `notebooks/` | `01_port_analysis.ipynb`: the full analysis |
| `outputs/` | 80 analytical tables, figures, extension outputs |
| `audit/` | Data dictionary, data-quality and coverage audits, PortWatch methodology review |
| `docs/` | Findings register, evidence ledger, methods and limitations, root causes, benchmarks, recommendations |
| `deliverables/` | Research report and presentation sources |
| `website/` | The research website |

---

## Sources

Ministry of Ports, Shipping and Waterways, *Basic Port Statistics of India* (FY2010-11 → FY2024-25) · IMF PortWatch (materially transformed) · World Bank GDP deflator · port authority annual accounts and official histories · DataMeet / Survey of India boundary, Natural Earth, NGA World Port Index · PIB and port-authority releases for future readiness. The full, linked list is on the site's **[Sources](https://the-port-paradox.vercel.app/sources)** page.

**Limitations, stated plainly:** capacity is a five-year series with an unstated basis; PortWatch covers international AIS traffic only; forecasts hold capacity static and ignore new terminals and policy; root causes are hypotheses until tested with call-level data.

---

<div align="center">

### Almas Uddin Mallick

BBA (Hons), Symbiosis Centre for Management Studies · ex-Finance Intern, Visakhapatnam Port Authority<br>
Google Data Analytics Professional Certificate: capstone project, 2026

**Would love to build something together.**

[LinkedIn](https://www.linkedin.com/in/almasuddinmallick-letsconnect) · [Live site](https://the-port-paradox.vercel.app) · [Résumé](https://the-port-paradox.vercel.app/downloads/Almas_Uddin_Mallick_Resume.pdf)

</div>
