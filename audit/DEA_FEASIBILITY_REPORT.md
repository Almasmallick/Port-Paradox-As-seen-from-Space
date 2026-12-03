# DEA Feasibility Report: Phase 2

*Audit of `PortParadox_RAW_data_v2.xlsx` (unchanged). No DEA scores are calculated here.*
*Evidence: `PORT_YEAR_COVERAGE.xlsx`, `DATA_QUALITY_AUDIT.xlsx`, `_audit_summary.json`.*

## 1. DEA in one paragraph (for a BBA reader)
Data Envelopment Analysis compares "units" (here: ports, or port-years) that turn **inputs** (labour, capacity, money) into **outputs** (cargo). It draws a "best-practice frontier" from the best performers in the sample, then scores every other port by how far it sits from that frontier (1.00 = on the frontier). Three consequences matter for us:
1. **Scores are relative.** A score of 0.60 means "60% as efficient as the best ports *in this sample*", not 60% efficient in absolute terms.
2. **Garbage in, frontier out.** One wrong input value can make a port look perfect *and* move everyone else's score.
3. **Too many variables, too few units = everyone looks efficient.** The rule of thumb: units ≥ max(inputs × outputs, 3 × (inputs + outputs)).

## 2. Decision-making units (DMUs)
| Option | DMUs | Problem |
|---|---|---|
| 12 port authorities, Kolkata as SMP combined | 12 per year | Finance and ops tables report Kolkata **split** (KDS + HDC); traffic tables report it **combined**. You must aggregate KDS+HDC yourself for split tables. |
| 13 units, Kolkata split into KDS and HDC | 13 per year | Traffic tables (3.2.2, 3.2.3, 3.2.4) only give SMP combined, so there are no KDS/HDC cargo outputs there. Use PERF/ships tables or drop. |
| Pooled port-years (12 × years) | 12 × 9 to 12 × 16 | Assumes one frontier across years (technology unchanged). Use **window DEA** (e.g. 3-year windows) to soften this. |

**With 12 DMUs per year, the rule of thumb allows at most 4 variables (inputs + outputs) in a single-year model.** Pooling or windows relax this.

## 3. Candidate variables: what the data actually supports
| Variable | Role | Years with all 11 non-Kolkata ports | Comparability problems | Verdict |
|---|---|---|---|---|
| Cargo traffic (MT), 3.2.2 | Output | **FY2005-06..2024-25 (20)** | 1 t of coal = 1 t of containers (cargo mix differs hugely) | **Use** (core output) |
| Container tonnes, 3.2.6 | Output | none in v2 | **Extraction bug** (TOTAL filed under UNLOADED) | Fix in RAW v3, then optional 2nd output |
| Ships handled, 3.2.8 | Output | 2018-19..2024-25 (partial) | unaligned rows in older years | Optional / sensitivity |
| Operating expenditure, 3.2.10 | Input (cost) | **20 years** | nominal rupees, so **must deflate**; check whether pensions are inside | **Use** (after deflating) |
| Capacity, Table 9 (CAPUTIL) | Input (infrastructure) | 2009-10..2017-18 continuous; 2018-19 missing; 2022-24 rows **mis-attributed** | rated capacity changes with re-assessment, not only investment | Use **after RAW v3 fix** + capacity series |
| Capacity series 2018-19..2024-25 | Input | none in v2 | **Extraction gap** (only total row parsed) | Fix in RAW v3 |
| Employment, 3.2.12 | Input (labour) | **FY2016-17..2024-25 (9)** | **Not comparable**: landlord ports outsource labour. Kamarajar has 96 staff; Chennai has 2,483. DEA would reward outsourcing, not efficiency. Two headcount tables disagree (VPA 2,272 vs 1,841). | Sensitivity model only |
| Berths (no. / length) | Input | **not extracted** | BPS Table 1.7 has 2021-2025 only in the latest edition | Extract or drop |
| Capital employed | Input (capital) | none (3 editions, ~4 years) | negative values (Chennai −297.60 cr, Cochin −44.96 cr) break DEA, which needs positive inputs | **Drop** |
| TRT / PBDT / OSBD | Undesirable output / ratios | 2009-10..2024-25 (16) | **days→hours break** at FY2020-21; ratios do not belong in standard DEA | Use in benchmarking (Section 6), not DEA |

## 4. CRS or VRS?
- **CRS** (constant returns to scale) assumes a small port could be as productive as a large one just by scaling up.
- **VRS** (variable returns to scale) compares each port with ports of similar size.
- Our sample spans Mormugao (~18 MT, capacity 63 MT) to Deendayal (~150 MT, capacity 296 MT), an 8× size range. **VRS (BCC) is justified as the main model.** Run CRS (CCR) alongside, because CRS ÷ VRS = **scale efficiency**, which shows whether a port's problem is management or size. This matches the published Indian port DEA work (Detwal & Agrawal, BCC input-oriented).
- **Input-oriented** fits the policy question ("could the port handle the same cargo with less capacity or cost?") because ports don't fully control the cargo that arrives.

## 5. Feasibility verdict
**DEA is feasible in a restricted, defensible form, but only after RAW v3 fixes the capacity extraction.**

| Model | Specification | DMUs | Status |
|---|---|---|---|
| **A (core)** | Input-oriented VRS + CRS. Inputs: capacity (MT), real operating expenditure. Output: cargo (MT). | 12 authorities × FY2009-10..2024-25, as 3-year windows | Needs RAW v3 (capacity). Then feasible. |
| **B (sensitivity)** | Model A + employment as a 3rd input | 12 × FY2016-17..2024-25 | Feasible, but report the landlord-model caveat |
| **C (productivity change)** | Malmquist index from Model A (efficiency change vs frontier shift) | consecutive years | Feasible after A |
| Rejected | Capital employed or berths as inputs; TRT/OSBD inside DEA | - | negative values / not extracted / ratios |

**Not defensible right now:** single-year DEA with more than 4 variables, any model using capital employed, and any model using employment before FY2016-17.

## 6. Fallback (and complement): partial productivity benchmarking
If Model A fails the checks (for example, capacity revisions make the input meaningless), use a transparent benchmarking framework. It's easier to explain in an interview anyway:
| Indicator | Formula | Coverage |
|---|---|---|
| Capacity utilisation | cargo ÷ capacity | 2009-10+ (after v3) |
| Real cost per tonne | deflated opex ÷ cargo | 20 years |
| Operating ratio | opex ÷ operating income (as printed) | 20 years |
| Ship productivity | OSBD; TRT (port account); PBDT port account | 16 years (unit-converted) |
| Labour productivity | cargo ÷ employees (landlord caveat) | 9 years |
| Composite | rank-average or PCA index of the above (as RIS DP-300 did) | - |

## 7. Checks to run before any DEA score is believed
1. Every input/output positive and in one unit (MT; ₹ crore at constant prices).
2. Correlation between inputs and outputs is positive (DEA's "isotonicity" assumption).
3. Kolkata handled one way only (SMP **or** KDS+HDC).
4. Sensitivity: drop one input, drop one port (especially JNPA, a pure container landlord port), switch CRS↔VRS, and see whether rankings stay stable.
5. Compare with literature: Detwal & Agrawal find Kamarajar ≈ 0.83, Deendayal ≈ 0.13–0.17 (`Literature_Figures`). A big disagreement must be explained, not hidden.
