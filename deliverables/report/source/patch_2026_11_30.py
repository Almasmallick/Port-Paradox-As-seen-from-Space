"""One-off text patch of report.html for the 2026-11-30 revision (backup in ../_previous_2026-11-30/). Every replacement is asserted."""
import re
from pathlib import Path
P = Path(__file__).with_name("report.html"); s = P.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:90])
    s = s.replace(old, new)


# ---- coverage statements -------------------------------------------------
rep("Five are answered in full (Q1, Q3, Q4, Q5, Q9), seven in part (Q2, Q6, Q7, Q10, Q11, Q12, Q14), and two cannot be answered with the data held (Q8 PPP productivity, Q13 capex composition); see Table 1 and Chapter 17.",
    "Six are answered in full (Q1, Q2, Q3, Q4, Q5, Q9) and eight in part (Q6, Q7, Q8, Q10, Q11, Q12, Q13, Q14); none is left unanswered. Q8 (PPP terminals) and Q13 (capex) are answered for the samples that primary sources allow; see Table 1 and Chapter 17. Chapters 18 and 19 extend the outlook to 2047 and to resources from space.")
rep("Five questions are fully answered, seven partly, and two cannot be answered with the available data",
    "Six questions are fully answered and eight in part; none is left unanswered")
rep("a question is marked <b>partly answered</b> when only part of it is supported, and <b>not answerable</b> when the required data do not exist in the project.",
    "a question is marked <b>partly answered</b> when only part of it is supported. Two questions first marked not answerable (Q8, Q13) were re-opened with new primary sources and are now answered for the samples those sources cover.")
rep('<td>Total-cargo share answered; container share of non-major ports not in the data</td><td><span class="st p">Partly</span></td><td>2, 4, 11</td>',
    '<td>Total-cargo share and container-tonne share (BPS Table 3.3.2, FY2012-13 onwards); TEU share not published</td><td><span class="st a">Answered</span></td><td>2, 4, 11, 17</td>')
rep('<td>No terminal-level data; PPP shares cited as context only</td><td><span class="st n">Not answerable</span></td><td>2</td>',
    '<td>JNPA container terminals: CAG audit 2010-15 and port data FY2024-26; mixed CAG results at three other ports; not causal</td><td><span class="st p">Partly</span></td><td>7</td>')
rep('<td>No primary project-level capex source</td><td><span class="st n">Not answerable</span></td><td>17</td>',
    '<td>Port-level actual capex FY2018-19 to FY2024-25 (Notes on Demands for Grants via BPS Table 5.6); composition only for listed projects and an attributed press report</td><td><span class="st p">Partly</span></td><td>7</td>')
rep('<td>Cargo and capacity answered; connectivity sensitivity not modelled</td><td><span class="st p">Partly</span></td><td>9</td>',
    '<td>Cargo and capacity answered to FY2029-30, scenarios to FY2046-47; connectivity sensitivity not modelled</td><td><span class="st p">Partly</span></td><td>9, 18</td>')
rep('<td>Cited outlooks, a descriptive count of PortWatch disruption alerts and a literature scan; no quantified scenarios</td><td><span class="st p">Partly</span></td><td>9, 17</td>',
    '<td>Cited outlooks, PortWatch disruption alerts, energy-transition scenarios to 2047 and a space-resources horizon scan</td><td><span class="st p">Partly</span></td><td>9, 18, 19</td>')
rep("<td>Container share of non-major ports not analysed</td>", "<td>Tonnes, not TEUs; non-major containers sit inside \"others\" before FY2012-13</td>")
rep("Yes for total cargo: the major ports' share of national cargo fell from 64.4% to 53.5%; non-major ports grew 6.3% a year and took 60% of the increase.",
    "Yes, and fastest in containers: the major ports' share of national cargo fell from 64.4% to 53.5%, and their share of container tonnes from 82.8% (FY2012-13) to 55.0% (FY2024-25), with Gujarat's non-major ports holding 93% of non-major container tonnes. Non-major ports grew 6.3% a year and took 60% of total cargo growth.")
rep("<td>Not answerable: there are no terminal-level data. As context, PPP or captive terminals held about 44% of major-port capacity in 2020 (NITI Aayog 2021) and handle about 66% of cargo (FICCI and Kearney 2026, secondary).</td><td>Scope reduced</td>",
    "<td>At JNPA, yes in association: in 2010-15 the PPP terminals averaged 30,000-42,000 t per ship-berth-day against 20,500 t at the port-run JNPCT (CAG 2015); after JNPCT passed to a private operator in 2023, its turnaround fell from 2.95 to about 1.15 days. At three other ports CAG found mixed results. The ministry puts the PPP share of major-port cargo at 66% (2025-26).</td><td>One port for containers; ship size and terminal age not controlled; not causal</td>")
rep("<td>Not answerable: no primary source gives project-level capex by type. The National Monetisation Pipeline lists 31 port projects worth Rs 12,828 crore for FY2022-25, but that is an asset-monetisation pipeline, not capex.</td><td>Scope reduced</td>",
    "<td>Actual capex of the 12 ports was Rs 19,504 crore over FY2020-21 to FY2024-25 (97% of approved outlay); JNPA took 36% while adding 7 MT of stated capacity, and capex ranks only weakly with capacity added (Spearman 0.37). A press report of a ministry review puts 11.4% of a Rs 1.10 lakh crore pipeline in non-core projects.</td><td>Central plan spending only; composition from a press report; return not identifiable</td>")
rep("<li><b>Scope reductions.</b> Q8 (PPP vs public productivity) and Q13 (capex composition) cannot be answered with the data held; Q2, Q6, Q7, Q10, Q11, Q12 and Q14 are answered only in part (Table 1).",
    "<li><b>Scope reductions.</b> Q8 (PPP vs public productivity) is answered for JNPA containers only and Q13 (capex) at port level only; Q6, Q7, Q10, Q11, Q12 and Q14 are also answered only in part (Table 1). The 2047 scenarios (Chapter 18) rest on stated assumptions and a model whose 15-year backtest error was about 50%.")

# ---- exhibits 2 and 15 ---------------------------------------------------
rep('<img class="w80" src="../assets/fig_port_map.png" alt="">', '<img src="../assets/fig_port_map.png" alt="">')
rep("Mumbai and JNPA share one PortWatch location and are offset slightly.", "Mumbai and JNPA share one PortWatch location and are offset slightly. Labels sit outside the coastline and are joined to their port by a line.")
rep('<div class="exh-sub">Year-on-year growth of official overseas cargo (x) vs PortWatch trade estimate (y), 11 geographies × 4 years (%)</div>\n    <img class="w60" src="../assets/figures/D2_cargo_growth_agreement.png" alt="">\n    <div class="note"><b>Note:</b> Shaded quadrants = same direction. Spearman correlation 0.16 (p = 0.31). FY2020-21 is the COVID trough, so FY2021-22 changes are large.</div>',
    '<div class="exh-sub">Year-on-year growth of official overseas cargo | PortWatch trade estimate, by port and year (%); rows sorted by number of agreeing years</div>\n    <img src="../assets/fig_growth_agreement_matrix.png" alt="">\n    <div class="note"><b>Note:</b> Each cell reads "official | satellite". Teal = both series moved the same way; amber and bold = opposite directions. Across all 44 cells the Spearman correlation of the two growth rates is 0.16 (p = 0.31). FY2020-21 is the COVID trough, so FY2021-22 changes are large.</div>')
rep("(<code>D2_cargo_growth_agreement.csv</code>, Chart D2)", "(<code>D2_overseas_cargo_comparison.csv</code>, redrawn as a matrix)")

# ---- matrices after tables 3, 5, 7, 8 ---------------------------------------
for k, m in (("PROBLEMS", "PROBLEMS_M"), ("BENCHMARKS", "BENCH_M"), ("OPPORTUNITIES", "OPP_M"), ("RECS", "RECS_M")):
    rep("{{T:%s}}" % k, "{{T:%s}}\n  {{T:%s}}" % (k, m))

# ---- Q8 and Q13 in Chapter 7 ------------------------------------------------
CH7_ADD = '''  <h2>At JNPA, PPP terminals out-performed the port-run terminal; elsewhere the record is mixed</h2>
  <p><b>The cleanest test of private operation is inside one port and one cargo.</b> At JNPA, public and private container terminals shared a channel, a hinterland and a customs regime. The Comptroller and Auditor General compared them for 2010-15: the PPP terminals averaged 42,257 t (GTI) and 30,015 t (NSICT) per ship-berth-day against 20,461 t at the port-run JNPCT, with shorter port-account turnaround (0.92 and 1.19 days against 1.91) and less pre-berthing detention (1.4 and 2.4 hours against 10.6) (CAG 2015, para 4.4.1). At Deendayal, Visakhapatnam and Kamarajar the audit found mixed results and concluded it "could not conclude regarding significant improvement in the quality of service" after PPP.</p>
  <figure class="exh">
    <div class="exh-label">Exhibit {{EX}}</div>
    <h4 class="exh-title">PPP terminals at JNPA handled 1.5 to 2 times more cargo per berth-day than the port-run terminal</h4>
    <div class="exh-sub">Left: output per ship-berth-day, '000 tonnes, JNPA container terminals FY2010-11 to FY2014-15. Right: TEU per ship-berth-day by terminal, FY2025-26, with average ship parcel</div>
    <img src="../assets/fig_q8_ppp.png" alt="">
    <div class="note"><b>Note:</b> Association, not causation: PPP berths are newer and serve larger ships (APMT's average parcel is 2.5 times NSFT's), and bigger parcels raise output per berth-day mechanically. NSFT is the former JNPCT, operated privately since February 2023.</div>
    <div class="src"><b>Source:</b> CAG, Report No. 49 of 2015, para 4.4.1(i); JNPA, Operating Performance Profile (FY2024-25 and FY2025-26); author's analysis.</div>
  </figure>
  <p><b>The handover of JNPCT gives a before-and-after view.</b> After a JM Baxi and CMA Terminals joint venture took over JNPCT as NSFT in February 2023, average total turnaround fell from 2.95 days in the transition year to 1.09-1.31 days in FY2023-24 to FY2025-26, and TEUs rose from 562,154 to 837,121. NSFT still trails the larger terminals on output per berth-day, mainly because it serves smaller ships. By 2026 every container terminal at JNPA is privately operated, so no public comparator remains. The ministry reports the PPP share of major-port cargo at about 44% in 2013-14 and 66% in 2025-26, with a target of 85% by 2030 (PIB 2026b); the ministry lists the terminals developed under PPP at each port in the last ten years (PIB 2026c).</p>
  {{T:JNPA_TERM}}
  <h2>Capital spending has risen 2.6-fold in two years and is concentrated at JNPA</h2>
  <p><b>Port capex can now be traced to a primary budget source.</b> Basic Port Statistics Table 5.6 reproduces the approved outlay and actual expenditure of each major port from the Notes on Demands for Grants. Actual spending by the 12 ports totalled Rs 19,504 crore over FY2020-21 to FY2024-25, 97% of approved outlay, and sector spending including inland waterways and shipping companies rose from Rs 3,843 crore (FY2022-23) to Rs 9,903 crore (FY2024-25). JNPA's FY2023-24 figure (Rs 769.32 crore) matches its own administration report.</p>
  <figure class="exh">
    <div class="exh-label">Exhibit {{EX}}</div>
    <h4 class="exh-title">JNPA spent more than a third of all major-port capex but added 7 MT of stated capacity</h4>
    <div class="exh-sub">Central plan actual capital expenditure FY2020-21 to FY2024-25 (Rs crore, nominal), with change in stated capacity FY2019-20 to FY2024-25 (MT)</div>
    <img src="../assets/fig_q13_capex.png" alt="">
    <div class="note"><b>Note:</b> Central plan spending only; investment by PPP concessionaires (for example PSA's Rs 7,915 crore Bharat Mumbai Container Terminal) is excluded. JNPA's FY2024-25 spending (Rs 3,659 crore, 180% of outlay) probably includes outlays linked to Vadhavan; this is not verified. Rank correlation of capex with capacity added is 0.37 and with cargo added 0.44 (12 ports).</div>
    <div class="src"><b>Source:</b> MoPSW, Basic Port Statistics 2024-25, Table 5.6 (from Notes on Demands for Grants 2025-26); capacity and cargo from this report's Chapters 4 and 7; author's analysis.</div>
  </figure>
  <p><b>Composition is visible only in fragments, and the return cannot be identified.</b> A press report of a ministry review puts 280 of 681 planned projects, worth Rs 12,549 crore or 11.4% of a Rs 1.10 lakh crore pipeline, in non-core categories such as housing, offices, cruise and IT, and JNPA's pipeline at 70.5% non-core by value (ET Infra 2026; the underlying document is not public). The ministry's itemised list for Tamil Nadu's ports is mostly berths, dredging and rail links, with a few amenity buildings (PIB 2026a). No ex-post evaluation links any project to later productivity, so the productivity return on capex is not measurable with published data.</p>
  <div class="box side"><h4>Why capital intensity stays unmeasured</h4><p>Basic Port Statistics publishes "capital employed" each year, but 12 of 143 printed port-year values are negative, and the same year is restated between editions (Mumbai FY2022-23: minus Rs 86 crore in one edition, plus Rs 1,674 crore in the next). A ratio built on it would rank accounting choices, not capital use, so Q6's capital side is answered through capex flows above and the depreciation share of cost (JNPA: 14% to 25% of operating expenditure in FY2024-25).</p></div>
'''
rep('''  <div class="take"><b>Takeaway.</b> The question is where capacity sits, not how much exists.''',
    CH7_ADD + '''  <div class="take"><b>Takeaway.</b> The question is where capacity sits, not how much exists.''')
rep("Investment need is concentrated in the Mumbai–JNPA cluster and Kolkata; elsewhere the priority is to fill what has been built.</div>",
    "Investment need is concentrated in the Mumbai–JNPA cluster and Kolkata; elsewhere the priority is to fill what has been built. Private operation is associated with higher terminal output where it has been tested, but capex has not been tied to measurable returns.</div>")

# ---- epilogue -> pointer, then Chapters 18 and 19 ---------------------------
i = s.index('  <h2>Epilogue: a horizon scan of resources from space'); j = s.index('  <div class="final">', i)
s = s[:i] + '''  <p><b>Beyond FY2030.</b> Chapter 18 extends the outlook to 2047 under energy-transition and climate scenarios; Chapter 19 assesses resources from space as a speculative horizon.</p>
''' + s[j:]

CH18 = '''
<!-- ===================== CHAPTER 18 ===================== -->
<section class="chapter" id="ch18">
  <div class="ch-num">18</div>
  <div class="ch-kicker">Looking to 2047: models, energy transition and climate</div>
  <h1 class="ch-title">By 2047 the ports' problem is too much capacity, not too little, unless cargo follows policy targets</h1>
  <div class="ch-lead"><p>Long-range models can bound the future, not predict it. Fitted to 34 years of cargo and tested on 10- and 15-year horizons, they put major-port cargo between about 1,160 and 1,650 MT in FY2046-47 depending on the energy transition and policy. Every path fits inside capacity already built or announced.</p></div>
  <h2>Long-range models fail when the economy changes gear</h2>
  <p><b>The first test of a long forecast is how wrong the same method would have been.</b> Three standard time-series models from <code>statsmodels</code> (a log-linear trend, a damped-trend exponential smoothing model and an ARIMA(0,1,1) model with drift) were fitted to major-port cargo from FY1991-92 (Basic Port Statistics Table 3.2.1). Fitted on data to FY2009-10, all three expected the boom of the 2000s to continue and over-forecast FY2024-25 by 74-90%; the stall of FY2011-12 to FY2013-14 broke them. Fitted on data to FY2014-15, the damped-trend model's average error over ten years was 7.4%, and all ten actual years fell inside its 80% range.</p>
  {{T:BACKTEST47}}
  <p>The damped-trend model is therefore the central model. Its forecast for FY2025-26 (880 MT) was 3.8% below the provisional outturn (915 MT). It differs from Chapter 9's port-by-port forecast for FY2029-30 (981 MT against 946 MT) because it uses the national total and a longer history; Chapter 9 remains the report's FY2030 answer.</p>
  <h2>Three paths to 2047</h2>
  <figure class="exh">
    <div class="exh-label">Exhibit {{EX}}</div>
    <h4 class="exh-title">On every path, cargo in FY2046-47 stays below the 1,728 MTPA of capacity in place in 2026</h4>
    <div class="exh-sub">Major-port cargo, million tonnes, FY1991-92 to FY2024-25 (actual) and FY2025-26 to FY2046-47 (scenarios)</div>
    <img src="../assets/fig_2047_fan.png" alt="">
    <div class="note"><b>Note:</b> S1 = damped-trend model with 80% range. S2 = S1 adjusted for an energy transition: coal tonnage peaks in FY2029-30 and then falls 3% a year; crude and products plateau from FY2034-35 and fall 1.5% a year after FY2039-40; green-ammonia exports start in FY2030-31. S3 = the major ports keep their FY2024-25 share (53.5%) of the Maritime India Vision 2030 throughput target of 2,200 MT, then grow at the S1 rate. All S2 and S3 adjustments are assumptions, not forecasts.</div>
    <div class="src"><b>Source:</b> MoPSW, Basic Port Statistics 2024-25, Table 3.2.1; MoPSW monthly cargo bulletin, March 2026 (provisional); PIB (2026a, 2026b); author's model (<code>outputs/extension/</code>).</div>
  </figure>
  {{T:SCEN47}}
  <p><b>The capacity question reverses.</b> The ministry's Maritime Amrit Kaal Vision 2047 aims for more than 10,000 MTPA of port capacity across all ports, against 2,818 MTPA in 2025-26 (MoPSW n.d., pp. 13-14; PIB 2026b). If the major ports kept their present 61% share of that capacity, they would have about 6,130 MTPA, and even the policy-target path would use 27% of it. The 1,728 MTPA already in place would be 67-95% used by FY2046-47. The binding constraints in Chapters 5 and 7 (waiting, landside logistics, where capacity sits) matter more than the total.</p>
  <h2>The energy transition takes tonnes out of the bulk ports</h2>
  <figure class="exh">
    <div class="exh-label">Exhibit {{EX}}</div>
    <h4 class="exh-title">A coal and oil transition would remove about 240 MT by FY2046-47; green ammonia would add back about 28 MT</h4>
    <div class="exh-sub">Coal, crude and products, and green-ammonia exports in the S1 (trend share) and S2 (transition) scenarios, million tonnes, FY2025-26 to FY2046-47</div>
    <img src="../assets/fig_2047_transition.png" alt="">
    <div class="note"><b>Note:</b> Ammonia tonnage assumes half of India's green hydrogen is exported as ammonia: 5 MMT of hydrogen by 2030 (the National Green Hydrogen Mission target) rising to an assumed 10 MMT by 2047. One tonne of hydrogen travels as 5.63 tonnes of ammonia (ratio of molar masses, 17.03/3.02). Coal and oil paths are illustrative assumptions.</div>
    <div class="src"><b>Source:</b> PIB (2025); author's model (<code>X3_2047_scenarios.csv</code>).</div>
  </figure>
  <p><b>Coal and oil are 45% of major-port cargo today and the most exposed.</b> Coal (150 MT) and crude and products (234 MT) made up 45% of FY2024-25 cargo. UNCTAD expects coal to be the only major energy cargo to decline in 2026 and 2027, by about 1% a year, as China and India produce more at home (UNCTAD 2026, <em>Review of Maritime Transport</em>). In the transition scenario, coal at the major ports falls to about 103 MT by FY2046-47 instead of 241 MT, and oil to 272 MT instead of 376 MT. Paradip, Deendayal, Visakhapatnam and Kamarajar carry most of this risk, because coal and oil drove their growth (Chapter 4).</p>
  <p><b>Green hydrogen gives three bulk ports a new role, not a replacement volume.</b> In October 2025 the Ministry of New and Renewable Energy named Deendayal, V.O. Chidambaranar and Paradip as green-hydrogen hubs; Kandla has commissioned a 140-tonne-a-year electrolyser and V.O. Chidambaranar a pilot plant, and a green-methanol bunkering facility is planned for a Kandla–Tuticorin green shipping corridor (PIB 2025). The Vision 2047 aims for hydrogen or ammonia bunkering and carbon-neutral operation at every major port (MoPSW n.d.). Even with half of a 10 MMT hydrogen industry exported as ammonia, the 28 MT that results replaces only about an eighth of the 240 MT of coal and oil tonnes the transition would remove.</p>
  <p><b>The fleet is changing faster than port fuel supply.</b> About 46% of the global orderbook by tonnage was alternative-fuel capable in 2026, while 5.2% of the operating fleet (excluding LNG carriers) was (UNCTAD 2026, <em>Review of Maritime Transport</em>, ch. II). Ports that offer methanol, ammonia or shore power early will matter to these ships; Recommendation 11 (shore-power pilots) is the first step.</p>
  <h2>Climate risk is real at the berth and unquantified at the port</h2>
  <p><b>Cyclones close ports for days, not months.</b> Across 12 port-cyclone pairs (seven cyclones) at Indian major ports between 2019 and 2024 recorded in IMF PortWatch, daily port calls during the storm fell by a median 40% compared with the week before (by 83-100% for Nisarga at Mumbai–JNPA, Yaas at Paradip and Tauktae at Mormugao), and in 10 of the 12 cases recovered to at least the pre-storm level within a week. A five-day storm at the median effect removes about two days of calls, roughly 0.5% of a year, before any catch-up. East-coast ports (Paradip, Haldia, Kolkata) appear in most events.</p>
  <p><b>Sea-level rise is the slower risk, and no Indian port-level estimate exists.</b> The IPCC finds that coastal infrastructure, including ports, faces growing exposure to sea-level rise, storm surge and coastal flooding, and that adaptation needs rise sharply with warming (IPCC 2022, Chapter 6 and Technical Summary). The project's sources contain no quantified flooding or sea-level assessment for any Indian major port, so none is made here; such a study is a precondition for the 2047 capacity plan.</p>
  <div class="box limits"><b>Limits of this chapter.</b> The models extrapolate one national series and ignore prices, GDP and policy except through stated assumptions; their 15-year backtest error was about 50%. The transition paths, the ammonia volumes and the major-port share of future capacity are assumptions chosen to show sensitivity, not forecasts. Port-level 2047 figures are not produced because the port series are too short and volatile.</div>
  <div class="take"><b>Takeaway.</b> Plan the 2047 port system on ranges and triggers: fill and re-purpose bulk capacity exposed to coal and oil, build fuel and power supply for the new fleet, and commission a port-level climate-risk study before adding capacity on vulnerable coasts.</div>
</section>

<!-- ===================== CHAPTER 19 ===================== -->
<section class="chapter" id="ch19">
  <div class="ch-num">19</div>
  <div class="ch-kicker">Horizon scan: resources from space <span class="tag hyp">Speculative</span></div>
  <h1 class="ch-title">Space mining will not move Indian port cargo before 2047; its effects, if any, arrive through minerals and fuels</h1>
  <div class="ch-lead"><p>Extraction of resources from the Moon and asteroids is at the demonstration stage, aimed at use in space, and governed by contested law. Every pathway to Indian ports is indirect, and none can be quantified from the evidence available.</p></div>
  <h2>The industry is a demonstration market measured in single-digit billions</h2>
  <p><b>Hardware has barely left Earth.</b> The start-up AstroForge launched its first asteroid spacecraft, Odin, in February 2025 at a cost of about USD 6.5 million and then lost reliable contact with it; the only asteroid samples returned so far come from state missions such as Japan's Hayabusa probes and NASA's OSIRIS-REx (Sims 2025). Launch costs have fallen from about USD 10,000 per pound fifteen years ago to a few thousand, the change that makes the idea discussable at all (Sims 2025).</p>
  <p><b>The market is small and inward-looking.</b> A commercial market study values space mining at USD 1.44 billion in 2025 and USD 4.07 billion by 2034, with the Moon (61%) and water/ice (51%) the largest segments in 2026 and North America holding 72% of the market (Fortune Business Insights 2026). Water matters because it can become rocket propellant and life support in space; little of the value comes from shipping material to Earth. These are a market-research firm's estimates, not official data.</p>
  <figure class="exh">
    <div class="exh-label">Exhibit {{EX}}</div>
    <h4 class="exh-title">The dated milestones run from demonstration missions to a 2047 port vision, with asteroid mining itself still beyond it</h4>
    <div class="exh-sub">Dated events and forecasts in the sources reviewed, 2025 to 2055</div>
    <img class="w80" src="../assets/fig_space_timeline.png" alt="">
    <div class="note"><b>Note:</b> Forecast values (market sizes, the space economy) are third-party projections reported by the sources; none is endorsed here. Grey marks an item beyond 2047.</div>
    <div class="src"><b>Source:</b> Sims (2025); Fortune Business Insights (2026); Santos and Carvalho (2026); PIB (2025); MoPSW (n.d.).</div>
  </figure>
  <h2>Governance, not technology, sets the pace</h2>
  <p><b>The law is unsettled.</b> The 1967 Outer Space Treaty is the only binding instrument; the United States (2015) and Luxembourg have legislated private rights to extracted resources, while Russia and China read the treaty as prohibiting ownership (Conrad, Taylor and Wells 2024). For China, deep-sea and space resources are framed as strategic goals of becoming a maritime and space power rather than short-term commercial ventures (Yu 2024). Organisation scholars describe space mining as an emerging field shaped by competing entrepreneurial, sustainability and regulatory logics, with its governance regime not yet institutionalised (Modell 2025). A network framework for interplanetary logistics sets out a phased roadmap only to 2040, starting with terrestrial and cislunar logistics (Santos and Carvalho 2026).</p>
  <h2>What it could mean for Indian ports</h2>
  <div class="tblwrap mxwrap">
    <div class="exh-label">Table {{TB}}</div>
    <h4 class="exh-title">Four pathways from space resources to Indian ports, none likely to be material before 2047</h4>
    <table class="mx">
      <thead><tr><th class="corner"></th><th>Mechanism</th><th>Plausibility by 2047</th><th>Effect on major-port cargo</th><th>Evidence</th></tr></thead>
      <tbody>
        <tr><th class="rh">Metals shipped to Earth</th><td>Platinum-group metals or rare earths returned and sold on Earth</td><td><span class="chip lo">Low</span>Sceptics put asteroid mining about 30 years away</td><td><span class="chip lo">Negligible</span>Value per kilogram is high, tonnage tiny (rhodium about USD 183,000/kg)</td><td>Sims 2025</td></tr>
        <tr><th class="rh">Prices of critical minerals</th><td>Credible future supply from space damps prices of minerals India imports by sea</td><td><span class="chip lo">Low</span>No production exists</td><td><span class="chip md">Indirect</span>Through import values, not tonnes</td><td>Inference</td></tr>
        <tr><th class="rh">Space-industry supply chains</th><td>Launch, satellite and lunar hardware moved through container gateways</td><td><span class="chip md">Medium</span>Space economy growing</td><td><span class="chip lo">Small</span>High-value, low-volume container cargo</td><td>Sims 2025 (USD 1.8 trillion space economy forecast quoted)</td></tr>
        <tr><th class="rh">Emissions and the green transition</th><td>Lower-carbon metal supply; if credible, adds to pressure on terrestrial mining and its bulk exports</td><td><span class="chip lo">Low</span>Single study</td><td><span class="chip lo">Negligible</span>by 2047</td><td>A 2018 study cited by Sims (2025): about 150 kg CO<sub>2</sub> per kg of asteroid platinum against 40,000 kg on Earth</td></tr>
      </tbody>
    </table>
    <div class="mxlegend">Plausibility and effect are the author's qualitative judgements from the cited sources; no figure is estimated.</div>
    <div class="src"><b>Source:</b> author's assessment of Sims (2025), Conrad, Taylor and Wells (2024), Yu (2024), Modell (2025), Santos and Carvalho (2026) and Fortune Business Insights (2026).</div>
  </div>
  <p><b>India's interest is strategic and indirect.</b> No source in the library quantifies an effect of space resources on Indian port traffic. The nearer link to the ports is the same one Chapter 18 describes: critical minerals and new fuels for the energy transition. A port system that measures its cargo well and plans on ranges can absorb these changes as they come; none of them justifies capacity today.</p>
  <div class="take"><b>Takeaway.</b> Treat space resources as a watch item: track policy and market milestones, keep them out of capacity planning, and focus on the terrestrial critical-mineral and fuel flows that will reach the ports first.</div>
</section>
'''
k = s.index('<section class="back" id="limitations">')
s = s[:k] + CH18.lstrip("\n") + "\n" + s[k:]

# ---- references --------------------------------------------------------------
NEW = [
 'CAG (2015). <em>Performance Audit on Public Private Partnership Projects in Major Ports</em>. Report No. 49 of 2015, Comptroller and Auditor General of India, para 4.4.',
 'ET Infra (2026). Manoj, P. <em>Ministry raps major port authorities for spike in non-core projects using own funds</em>. ET Infra, 16 November 2026 (reports a ministry document not made public). <a href="https://infra.economictimes.indiatimes.com/news/ports-shipping/ministry-raps-major-port-authorities-for-spike-in-non-core-projects-using-own-funds/135871125">Link</a>',
 'IPCC (2022). Dodman, D. et al. <em>Cities, Settlements and Key Infrastructure</em>, Chapter 6, and <em>Technical Summary</em>, in Climate Change 2022: Impacts, Adaptation and Vulnerability (AR6 WGII). Cambridge University Press.',
 'JNPA (2026). <em>Operating Performance Profile</em> and <em>Container Terminals</em> web pages, Jawaharlal Nehru Port Authority (accessed 30 November 2026). <a href="https://www.jnport.gov.in/page/operating-performance-profile/VlBENDQ1TFJ3anBGd3ZHNGFYWm12UT09">Link</a>',
 'Modell, S. (2025). Space mining as an emerging organisational field: an institutional logics perspective. <em>Space Policy</em> 74, 101712.',
 'MoPSW (2026). <em>Cargo handled at Major Ports, March 2026</em> (monthly bulletin, PDMP 2.0). Ministry of Ports, Shipping and Waterways.',
 'MoPSW (n.d.). <em>Maritime Amrit Kaal Vision 2047</em>. Ministry of Ports, Shipping and Waterways, pp. 13-14 (strategic aspirations). shipmin.gov.in.',
 'PIB (2025). <em>Unlocking India\'s Green Hydrogen Production Potential</em>. Press Information Bureau, 12 November 2025, Release ID 2189126. <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2189126">Link</a>',
 'PIB (2026a). <em>Port Modernization and Expansion</em> (Rajya Sabha reply). Press Information Bureau, 28 July 2026, Release ID 2290493. <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2290493">Link</a>',
 'PIB (2026b). <em>Maritime India Vision 2030</em> (Rajya Sabha reply). Press Information Bureau, 21 July 2026, Release ID 2286971. <a href="https://www.pib.gov.in/PressReleasePage.aspx?PRID=2286971">Link</a>',
 'PIB (2026c). <em>Ownership of Ports in the Country</em> (Rajya Sabha reply). Press Information Bureau, 21 July 2026, Release ID 2286968. <a href="https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=2286968">Link</a>',
 'Santos, C. C. R. and de Carvalho, L. S. (2026). A network-based framework for interplanetary logistics governance. <em>Transportation Research Interdisciplinary Perspectives</em> 36, 101848.',
 'UNCTAD (2026). <em>Review of Maritime Transport 2026</em>. United Nations Conference on Trade and Development, Geneva (chapter I energy trades; chapter II, figure II.9, fleet and orderbook).',
 'Yu, H. (2024). The development of China\'s extraterritorial mineral resources exploration and exploitation in the deep seabed and outer space. <em>Resources Policy</em> 93, 105060.']
a = s.index('<ol class="refs">') + len('<ol class="refs">'); b = s.index("</ol>", a)
items = re.findall(r"<li>.*?</li>", s[a:b], re.S) + [f"<li>{x}</li>" for x in NEW]
key = lambda li: re.sub(r"<.*?>", "", li).lower()
s = s[:a] + "\n    " + "\n    ".join(sorted(items, key=key)) + "\n  " + s[b:]
P.write_text(s, encoding="utf-8"); print("patched; refs:", len(items))
