// Port Paradox companion deck. Run: node build_deck.js <data.json> <out.pptx> <repoRoot> <skillDir>
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const RDS = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa6");

const [, , DATA, OUT, ROOT, SKILL] = process.argv;
const D = JSON.parse(fs.readFileSync(DATA, "utf8"));
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));

const HEX = {
  ink: "0B2233", deep: "1D4E5F", teal: "0F7C8C", orange: "E0702F", steel: "8A9BA8",
  mist: "EEF3F5", line: "E1E8EB", green: "2E8B57", red: "B23A48", night: "081A30", muted: "5B6B78",
};
const THEME = {
  name: "Port Paradox",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.ink, lt1: "FFFFFF", dk2: HEX.deep, lt2: HEX.mist,
    accent1: HEX.teal, accent2: HEX.orange, accent3: HEX.steel, accent4: "C9D6DC",
    accent5: HEX.green, accent6: HEX.red, hlink: HEX.teal, folHlink: HEX.deep,
  },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "The Port Paradox, Seen from Space";
pres.author = "Almas Mallick";
const C = pres.SchemeColor;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "COVER", background: { color: HEX.night },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 1.7, w: 6.6, h: 1.9, fontSize: 44, bold: true, color: "FFFFFF", fontFace: "Cambria", valign: "bottom", margin: 0, align: "left" }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.7, y: 3.8, w: 6.2, h: 1.4, fontSize: 18, color: "CFE3EA", valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 28, bold: true, color: C.text1, fontFace: "Cambria", valign: "top", margin: 0, align: "left" }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: HEX.steel, align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING", background: { color: HEX.night },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.7, y: 0.6, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: "FFFFFF", fontFace: "Cambria", margin: 0, align: "left" }, text: "" } },
  ],
});

// ---------- helpers ----------
async function icon(Comp, color = "FFFFFF") {
  const svg = RDS.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: 256 }));
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}
async function iconCircle(slide, Comp, x, y, d, fill, name) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name + " circle" });
  const p = d * 0.25;
  slide.addImage({ data: await icon(Comp), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, altText: name, objectName: name + " icon" });
}
function sub(slide, text) {
  slide.addText(text, { x: 0.6, y: 1.15, w: 12.1, h: 0.5, fontSize: 17, color: C.text2, margin: 0, isTextBox: true, objectName: "Plain-words line" });
}
function src(slide, text) {
  slide.addText(text, { x: 0.6, y: 7.0, w: 11.4, h: 0.3, fontSize: 10, color: HEX.steel, margin: 0, isTextBox: true, objectName: "Source" });
}
// "Expert lens": the second reading layer on every content slide
function lens(slide, x, y, w, h, text) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Expert lens box" });
  slide.addText([
    { text: "EXPERT LENS", options: { bold: true, color: HEX.orange, fontSize: 11, charSpacing: 2, breakLine: true } },
    { text, options: { color: C.text1, fontSize: 14 } },
  ], { x: x + 0.25, y: y + 0.18, w: w - 0.5, h: h - 0.36, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, objectName: "Expert lens text" });
}
function stat(slide, x, y, w, big, label, color = HEX.teal, bigSize = 44) {
  slide.addText(big, { x, y, w, h: 0.8, fontSize: bigSize, bold: true, color, fontFace: "Cambria", margin: 0, valign: "bottom", isTextBox: true, objectName: "Stat " + big });
  slide.addText(label, { x, y: y + 0.85, w, h: 0.6, fontSize: 14, color: C.text2, margin: 0, valign: "top", isTextBox: true, objectName: "Stat label" });
}
const axis = () => ({
  catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted,
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt",
  valGridLine: { color: HEX.line, size: 0.75 }, catGridLine: { style: "none" },
  catAxisLineShow: false, valAxisLineShow: false,
  titleFontSize: 13, titleColor: HEX.ink, legendFontSize: 12, legendColor: HEX.muted, dataLabelFontSize: 11,
});
const content = (sec, title) => {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: sec });
  s.addText(title, { placeholder: "title" });
  return s;
};
const BPS = "Source: MoPSW Basic Port Statistics FY2010-11 to FY2024-25; author's analysis";

(async () => {
  const yrs = D.years.map((y) => "FY" + y);

  // ================= 1. COVER =================
  pres.addSection({ title: "Opening" });
  let s = pres.addSlide({ masterName: "COVER", sectionTitle: "Opening" });
  s.addText("The Port Paradox, Seen from Space", { placeholder: "title" });
  s.addText("Did India's 12 major ports turn 15 years of cargo growth into speed and financial strength? And do satellites agree with the official numbers?", { placeholder: "body" });
  s.addText("Almas Mallick  ·  FY2010-11 to FY2024-25  ·  A short companion to the 90-page research report", { x: 0.7, y: 6.4, w: 7, h: 0.4, fontSize: 13, color: "9FB8C4", margin: 0, isTextBox: true, objectName: "Byline" });
  const crop = await sharp(path.join(ROOT, "deliverables/report/assets/cover_ports.png")).extract({ left: 380, top: 760, width: 1180, height: 1000 }).png().toBuffer();
  s.addImage({ data: "image/png;base64," + crop.toString("base64"), x: 7.6, y: 1.0, w: 5.4, h: 5.4 * 1000 / 1180, altText: "India's major ports glowing as points of light on a dark map", objectName: "Port lights map" });
  s.addText("Each gold light is one major port", { x: 7.6, y: 5.75, w: 5.4, h: 0.3, fontSize: 11, color: "9FB8C4", align: "center", margin: 0, isTextBox: true, objectName: "Map caption" });
  s.addNotes("Open with the question, not the method. One-line answer comes on the next slide. This deck is the short version; every number links back to a chapter of the report.");

  // ================= 2. SHORT ANSWER =================
  s = content("Opening", "The short answer: bigger and leaner, but not more competitive");
  sub(s, "Five things we checked, and what we found");
  const cards = [
    [fa.FaBoxesStacked, "Cargo", "Grew", "570 → 855 million tonnes (+50%)", HEX.green],
    [fa.FaStopwatch, "Speed", "Better, then stuck", "Ship turnaround halved by 2019, no gains since", HEX.orange],
    [fa.FaIndianRupeeSign, "Money", "Stronger", "…by cutting costs, not by earning more per tonne", HEX.green],
    [fa.FaChartPie, "Market position", "Lost ground", "Share of India's cargo 64% → 54%", HEX.red],
    [fa.FaSatellite, "Satellite check", "Total confirmed", "National growth matches; several ports don't", HEX.teal],
  ];
  const cw = 2.25, gap = 0.21;
  for (let i = 0; i < cards.length; i++) {
    const [Ic, head, verdict, line, col] = cards[i];
    const x = 0.6 + i * (cw + gap);
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.9, w: cw, h: 3.6, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: head + " card" });
    await iconCircle(s, Ic, x + 0.25, 2.15, 0.75, col, head);
    s.addText(head.toUpperCase(), { x: x + 0.25, y: 3.05, w: cw - 0.5, h: 0.3, fontSize: 12, bold: true, color: HEX.muted, charSpacing: 1, margin: 0, isTextBox: true });
    s.addText(verdict, { x: x + 0.25, y: 3.4, w: cw - 0.5, h: 0.8, fontSize: 21, bold: true, color: col, fontFace: "Cambria", margin: 0, valign: "top", isTextBox: true });
    s.addText(line, { x: x + 0.25, y: 4.25, w: cw - 0.5, h: 1.1, fontSize: 14, color: C.text1, margin: 0, valign: "top", isTextBox: true });
  }
  s.addText([
    { text: "The report's verdict: ", options: { bold: true, color: C.text1 } },
    { text: "“Partly, and mostly not through growth.”", options: { italic: true, color: HEX.teal } },
  ], { x: 0.6, y: 5.85, w: 12.1, h: 0.5, fontSize: 20, fontFace: "Cambria", margin: 0, isTextBox: true, objectName: "Verdict" });
  src(s, BPS + "; port accounts; IMF PortWatch. Report ch. 1 and 17.");
  s.addNotes("This is the whole talk on one slide. Growth is real; speed improved and then stalled; finances improved through cost control; the major ports lost share to other ports; satellites confirm the national growth but not every port. The rest of the deck is the evidence for each card.");

  // ================= 3. WHY =================
  s = content("Opening", "Why ask: a port can grow and still get weaker");
  sub(s, "The question came from a finance internship at Visakhapatnam Port");
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.9, w: 5.6, h: 4.1, rectRadius: 0.1, fill: { color: HEX.night }, line: { color: HEX.night }, objectName: "Story card" });
  s.addText([
    { text: "What I saw", options: { bold: true, color: HEX.orange, fontSize: 14, breakLine: true } },
    { text: "Revenue grew about 13%, but costs grew faster.", options: { color: "FFFFFF", fontSize: 20, fontFace: "Cambria", breakLine: true } },
    { text: " ", options: { fontSize: 10, breakLine: true } },
    { text: "What it made me ask", options: { bold: true, color: HEX.orange, fontSize: 14, breakLine: true } },
    { text: "Are India's major ports turning cargo growth into faster operations and stronger finances? And can satellite ship-tracking check the official story?", options: { color: "FFFFFF", fontSize: 18 } },
  ], { x: 0.95, y: 2.2, w: 4.9, h: 4.0, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true, objectName: "Story text" });
  s.addText("Three independent ways of looking", { x: 6.7, y: 1.9, w: 6, h: 0.4, fontSize: 18, bold: true, color: C.text1, margin: 0, isTextBox: true });
  const lenses = [
    [fa.FaBookOpen, "Government statistics", "12 ports × 15 years of cargo, ship times and capacity (MoPSW Basic Port Statistics)"],
    [fa.FaFileInvoiceDollar, "Port accounts", "Income and costs, adjusted for inflation to FY2024-25 rupees"],
    [fa.FaSatelliteDish, "Satellites", "IMF PortWatch ship-tracking, FY2020-21 to FY2024-25, as an outside check"],
  ];
  for (let i = 0; i < 3; i++) {
    const y = 2.5 + i * 1.3;
    await iconCircle(s, lenses[i][0], 6.7, y, 0.8, HEX.teal, lenses[i][1]);
    s.addText([
      { text: lenses[i][1], options: { bold: true, fontSize: 16, color: C.text1, breakLine: true } },
      { text: lenses[i][2], options: { fontSize: 14, color: C.text2 } },
    ], { x: 7.75, y: y - 0.05, w: 5.0, h: 1.1, valign: "top", margin: 0, isTextBox: true });
  }
  src(s, "Report ch. 1 to 3. MT = million tonnes. FY = Indian financial year, April to March.");
  s.addNotes("Tell the internship story in 30 seconds. Then the three lenses: statistics for operations, accounts for money, satellites as an independent check. The satellite lens is what 'seen from space' in the title means.");

  // ================= 4. MAP =================
  s = content("Opening", "Meet the 12 major ports, on both coasts");
  sub(s, "Run by central-government port authorities. Other ports (state-run or private, like Mundra) are 'non-major'.");
  s.addImage({ path: path.join(ROOT, "deliverables/report/assets/fig_port_map.png"), x: 0.5, y: 1.85, w: 8.4, h: 8.4 * 600 / 1410, altText: "Map of the 12 major ports with FY2024-25 cargo: Deendayal 150, Paradip 150, JNPA 92, Visakhapatnam 83, Mumbai 69, Kolkata 64, Chennai 55, Kamarajar 48, New Mangalore 46, V.O. Chidambaranar 42, Cochin 38, Mormugao 18 MT", objectName: "Port map" });
  stat(s, 9.4, 1.9, 3.3, "180", "port-years studied (12 ports × 15 years)");
  stat(s, 9.4, 3.45, 3.3, "2", "ports, Deendayal and Paradip, handle 35% of the cargo", HEX.orange);
  lens(s, 9.2, 5.0, 3.55, 1.45, "Kolkata = two docks (Kolkata + Haldia) added together. Mumbai and JNPA share one satellite area.");
  src(s, BPS + ". Circle size = FY2024-25 cargo.");
  s.addNotes("Point at the two big circles: Deendayal (Kandla) on the west and Paradip on the east, about 150 MT each, together 35% of the 855 MT. Mention the two data quirks in the expert box: they matter for the satellite comparison later.");

  // ================= 5. GROWTH vs SHARE =================
  pres.addSection({ title: "Growth" });
  s = content("Growth", "Cargo grew 50%, but India's other ports grew even faster");
  sub(s, "Major ports got bigger, yet their slice of India's cargo shrank");
  s.addChart(pres.charts.BAR, [
    { name: "12 major ports", labels: yrs, values: D.major },
    { name: "Other (non-major) ports", labels: yrs, values: D.nonmajor },
  ], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, barGrouping: "stacked", barGapWidthPct: 45,
    chartColors: [HEX.teal, "C9D6DC"], showLegend: true, legendPos: "t",
    showTitle: true, title: "Cargo handled at all Indian ports, million tonnes",
    valAxisMaxVal: 1800, valAxisMajorUnit: 300, catAxisLabelRotate: -45, ...axis(),
    objectName: "Stacked cargo chart",
  });
  stat(s, 8.9, 1.85, 3.9, "64% → 54%", "major ports' share of India's cargo", HEX.red, 40);
  stat(s, 8.9, 3.3, 3.9, "60%", "of India's cargo increase went to the other ports", HEX.orange, 40);
  lens(s, 8.7, 4.85, 4.05, 1.95, "Other ports grew 6.3% a year vs 2.9% for major ports. In containers, the high-value cargo, the major-port share fell from 82.8% to 55.0% (FY2012-13 to FY2024-25).");
  src(s, BPS + ". Share = major ÷ all-India cargo.");
  s.addNotes("This is the first half of the paradox. Bigger is not the same as winning. Non-major ports, mostly in Gujarat, took 60% of the national increase. Why they win was not tested in this study, so do not claim a cause.");

  // ================= 6. WHO GREW =================
  const cg = D.contrib.filter((r) => r[3].startsWith("FY2010-11")).map((r) => [r[0], r[1]]);
  const NAME = { DPA: "Deendayal", MbPA: "Mumbai", JNPA: "JNPA", MoPA: "Mormugao", NMPA: "New Mangalore", CoPA: "Cochin", VOCPA: "V.O. Chidambaranar", ChPA: "Chennai", KPL: "Kamarajar", VPA: "Visakhapatnam", PPA: "Paradip", SMP: "Kolkata (SMP)" };
  cg.sort((a, b) => a[1] - b[1]);
  s = content("Growth", "Two bulk-cargo ports delivered most of the growth");
  sub(s, "Paradip and Deendayal added 57% of all new cargo. Two ports shrank.");
  s.addChart(pres.charts.BAR, [{ name: "Change in cargo, MT", labels: cg.map((r) => NAME[r[0]]), values: cg.map((r) => r[1]) }], {
    x: 0.5, y: 1.8, w: 7.6, h: 5.1, barDir: "bar", barGapWidthPct: 35,
    chartColors: cg.map((r) => (r[0] === "PPA" || r[0] === "DPA" ? HEX.orange : r[1] < 0 ? HEX.red : HEX.steel)),
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ink, dataLabelFormatCode: "+0;-0",
    showLegend: false, showTitle: true, title: "Change in cargo, FY2010-11 to FY2024-25 (million tonnes)",
    valAxisHidden: true, catAxisLabelPos: "low", ...axis(), objectName: "Growth contribution chart",
  });
  stat(s, 8.6, 1.85, 4.1, "57%", "of the growth came from Paradip (+94 MT) and Deendayal (+68 MT)", HEX.orange);
  lens(s, 8.6, 3.6, 4.15, 2.75, "When people quote the 'system average', they are mostly describing two bulk ports. Paradip's growth is mainly coastal shipping, which matters for the satellite test later. Add Kamarajar (+37 MT) and three ports explain 70% of growth. Mormugao fell 32 MT.");
  src(s, BPS + "; output table A1_growth_contribution.");
  s.addNotes("Ask the room: if one port carries a third of the growth, what does an average tell you? This is why the report goes port by port.");

  // ================= 7. SPEED =================
  pres.addSection({ title: "Speed and money" });
  const trtOld = yrs.map((y) => (D.trt[y.replace("FY", "FY20")]?.[0] === "old" ? D.trt[y.replace("FY", "FY20")][1] : null));
  const trtNew = yrs.map((y) => (D.trt[y.replace("FY", "FY20")]?.[0] === "revised" ? D.trt[y.replace("FY", "FY20")][1] : null));
  s = content("Speed and money", "Ships were handled twice as fast, then progress stopped");
  sub(s, "Turnaround time = hours a ship spends at the port, from arrival to departure. Lower is better.");
  s.addChart(pres.charts.LINE, [
    { name: "Old definition", labels: yrs, values: trtOld },
    { name: "New definition (from FY2019-20)", labels: yrs, values: trtNew },
  ], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, chartColors: [HEX.steel, HEX.teal], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    displayBlanksAs: "gap", showLegend: true, legendPos: "t", showTitle: true, title: "Average ship turnaround, 12 major ports (hours)",
    valAxisMinVal: 0, valAxisMaxVal: 140, valAxisMajorUnit: 20, catAxisLabelRotate: -45, ...axis(), objectName: "Turnaround chart",
  });
  stat(s, 8.8, 1.85, 2.0, "127→66 h", "FY11 to FY19 (halved)", HEX.green, 26);
  stat(s, 10.85, 1.85, 1.9, "51→59 h", "FY20 to FY25 (worse)", HEX.red, 26);
  lens(s, 8.7, 3.55, 4.05, 3.25, "The ministry changed how turnaround is measured in FY2019-20, so the drop from 66 to 51 hours is a change of ruler, not a real gain. The two lines are never joined. The easy national gains are used up; what remains is port-specific. Deendayal went from 61 to 126 hours.");
  src(s, BPS + "; output table A2_TRT_trends.");
  s.addNotes("For students: think of a bus stop. Turnaround is how long the bus waits. It halved, which is huge. Then it stopped improving. For experts: emphasise the definition break; any '127 to 59' claim mixes two rulers.");

  // ================= 8. MONEY PARADOX =================
  const opexReal = D.rev_real.map((r, i) => Math.round((r * D.opratio_calc[i]) / 100));
  s = content("Speed and money", "The paradox: richer without charging more or growing faster");
  sub(s, "After inflation, ports earn the same per tonne as 15 years ago. They now spend far less to earn it.");
  s.addChart(pres.charts.LINE, [
    { name: "Income per tonne", labels: yrs, values: D.rev_real },
    { name: "Operating cost per tonne", labels: yrs, values: opexReal },
  ], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, chartColors: [HEX.teal, HEX.orange], lineSize: 3, lineDataSymbol: "none",
    showLegend: true, legendPos: "t", showTitle: true, title: "Rupees per tonne, in FY2024-25 prices (12 major ports)",
    valAxisMinVal: 0, valAxisMaxVal: 300, valAxisMajorUnit: 50, catAxisLabelRotate: -45, ...axis(), objectName: "Income vs cost per tonne chart",
  });
  stat(s, 8.9, 1.85, 1.9, "₹248", "per tonne, then and now", HEX.teal, 36);
  stat(s, 10.9, 1.85, 1.9, "−34%", "cost per tonne", HEX.orange, 36);
  s.addText([
    { text: "Operating ratio: ", options: { bold: true } },
    { text: "the paise spent to earn ₹1. It fell from 66 to 43 paise." },
  ], { x: 8.9, y: 3.4, w: 3.85, h: 0.75, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Ratio explainer" });
  lens(s, 8.7, 4.3, 4.05, 2.5, "Ports that grew fastest did not improve their ratio more (rank correlation ρ = −0.19 across 12 ports, not significant). Financial strength came from cost discipline, not volume or pricing.");
  src(s, "Source: BPS port finance tables; World Bank GDP deflator. Cost line = income per tonne × operating ratio (calculated).");
  s.addNotes("This is the heart of the deck. Explain 'real' money: without removing inflation, income per tonne looks like it nearly doubled (₹133 to ₹248). After inflation it is flat. Costs did the work. And this did not depend on growth.");

  // ================= 9. MUMBAI =================
  s = content("Speed and money", "Below the line: Mumbai's pensions swallow its operating profit");
  sub(s, "Running the port made money. Paying for past staff wiped it out.");
  s.addChart(pres.charts.BAR, [{ name: "Rs crore", labels: ["Operating surplus", "Pension + gratuity charges", "Final result (deficit)"], values: [1359, 2494, -1032] }], {
    x: 0.5, y: 1.8, w: 7.4, h: 5.0, barGapWidthPct: 55, chartColors: [HEX.teal, HEX.orange, HEX.red],
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ink, dataLabelFormatCode: "#,##0",
    showLegend: false, showTitle: true, title: "Mumbai Port, FY2024-25, Rs crore", valAxisHidden: true, ...axis(), objectName: "Mumbai bar chart",
  });
  stat(s, 8.4, 1.85, 4.3, "1.83×", "pension and gratuity charges vs operating surplus", HEX.orange);
  lens(s, 8.3, 3.6, 4.45, 2.6, "Operating gains don't reach the bottom line while legacy liabilities sit inside the port's accounts. The audit also flags pension under-provision. This is one year only (FY2024-25; 1.36× in FY2023-24). Recommendation REC06: ring-fence these liabilities.");
  src(s, "Source: Mumbai Port Authority annual accounts FY2024-25 (P&L and Schedule XII); output table F2_mumbai_fy2025_bridge.");
  s.addNotes("Bars are rounded. Surplus 1,359; pension 2,177 + gratuity 317; plus other income 370 and other charges 268 give the −1,032 crore deficit. Message for managers: efficiency is necessary but not sufficient.");

  // ================= 10. DEENDAYAL =================
  s = content("Speed and money", "Deendayal: richer on paper, slower in the water");
  sub(s, "India's biggest major port improved its finances while its ships waited twice as long");
  const dd = [
    [fa.FaStopwatch, "61 → 126 h", "ship turnaround, FY2019-20 to FY2024-25", HEX.red],
    [fa.FaIndianRupeeSign, "79% → 38%", "operating ratio (lower = better)", HEX.green],
    [fa.FaWarehouse, "~51%", "of capacity used, so not a space shortage", HEX.teal],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.9, w: 3.8, h: 2.7, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Deendayal card " + (i + 1) });
    await iconCircle(s, dd[i][0], x + 0.3, 2.15, 0.7, dd[i][3], dd[i][1]);
    stat(s, x + 0.3, 2.85, 3.3, dd[i][1], dd[i][2], dd[i][3], 34);
  }
  lens(s, 0.6, 4.95, 12.1, 1.5, "Finance and efficiency can move in opposite directions. The data rule out capacity as the cause, but cannot say what is. Satellites also disagree here (official +7.0% a year vs PortWatch +0.1%), possibly because the satellite boundary misses the offshore Vadinar oil terminal, which is untested. Recommendation REC02: a ship-by-ship diagnostic before building any new berth.");
  src(s, BPS + "; output tables A2, B3, C1, D2.");
  s.addNotes("Do not offer a cause. Say clearly: we know what got worse, we don't know why, and here is the cheapest way to find out.");

  // ================= 11. CAPACITY =================
  pres.addSection({ title: "Capacity and space" });
  const uOrder = ["MbPA", "SMP", "JNPA", "VPA", "PPA", "DPA", "KPL", "CoPA", "NMPA", "ChPA", "VOCPA", "MoPA"];
  s = content("Capacity and space", "Room to grow is not the problem, except in a few places");
  sub(s, "Utilisation = cargo handled ÷ cargo the port can handle. Half of the system's capacity sits unused.");
  s.addChart(pres.charts.BAR, [{ name: "Utilisation %", labels: uOrder.map((k) => NAME[k]), values: uOrder.map((k) => D.util[k]) }], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, barGapWidthPct: 35,
    chartColors: uOrder.map((k) => (D.util[k] >= 60 ? HEX.orange : HEX.steel)),
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ink, dataLabelFormatCode: '0"%"',
    showLegend: false, showTitle: true, title: "Capacity used, FY2024-25 (orange = above 60%)",
    valAxisMinVal: 0, valAxisMaxVal: 100, valAxisHidden: true, catAxisLabelRotate: -45, ...axis(), objectName: "Utilisation chart",
  });
  stat(s, 8.9, 1.85, 3.9, "51%", "capacity used across all 12 ports", HEX.teal);
  lens(s, 8.7, 3.6, 4.05, 2.6, "Pressure is local: Mumbai, Kolkata and JNPA. Elsewhere the rule is 'use before build'. Caution: the ministry doesn't define how capacity is measured, and two editions print last year's figure, so treat levels as indicative.");
  src(s, BPS + "; output table C1_capacity_utilisation.");
  s.addNotes("For students: a car park that is half empty doesn't need more spaces; it needs cars to move faster. For experts: 60% is used as a planning warning line, not a hard limit.");

  // ================= 12. HOW SATELLITES SEE =================
  s = content("Capacity and space", "How can satellites count cargo? By watching how low ships sit");
  sub(s, "Like guessing how full a truck is from how low it sits on its wheels");
  const steps = [
    [fa.FaTowerBroadcast, "1. Ships broadcast", "Every big ship sends a radio signal (AIS) with its name, position and how deep it sits in the water."],
    [fa.FaSatellite, "2. Satellites listen", "Satellites and coast stations pick up the signals, like a phone's location ping, all day, every day."],
    [fa.FaShip, "3. Depth becomes tonnes", "Sits deeper on leaving = cargo loaded. Rises = cargo unloaded. IMF PortWatch turns this into tonnes."],
  ];
  for (let i = 0; i < 3; i++) {
    const x = 0.6 + i * 4.1;
    await iconCircle(s, steps[i][0], x, 1.95, 0.85, HEX.teal, steps[i][1]);
    s.addText([
      { text: steps[i][1], options: { bold: true, fontSize: 17, color: C.text1, breakLine: true } },
      { text: steps[i][2], options: { fontSize: 14, color: C.text2 } },
    ], { x, y: 2.95, w: 3.7, h: 1.6, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true });
  }
  s.addText([{ text: "It CAN check", options: { bold: true, color: HEX.green, fontSize: 15, breakLine: true } },
    { text: "Activity trends: ship visits and international cargo growth, best for the whole country", options: { fontSize: 14, color: C.text1 } }],
  { x: 0.6, y: 4.75, w: 3.8, h: 1.9, valign: "top", margin: 0, isTextBox: true, objectName: "Can check" });
  s.addText([{ text: "It CANNOT check", options: { bold: true, color: HEX.red, fontSize: 15, breakLine: true } },
    { text: "Coastal cargo, waiting times, money, or exact tonnes at one port", options: { fontSize: 14, color: C.text1 } }],
  { x: 4.7, y: 4.75, w: 3.8, h: 1.9, valign: "top", margin: 0, isTextBox: true, objectName: "Cannot check" });
  lens(s, 8.7, 4.6, 4.05, 2.2, "A fair test only. Satellite tonnes are compared with official overseas cargo, never totals. Growth rates, not levels, because PortWatch itself says relative change is its most reliable signal. Daily data are summed to April–March years.");
  src(s, "Source: IMF PortWatch (AIS-based estimates), 1 Jan 2019 onward; report ch. 8.");
  s.addNotes("This slide is the 'seen from space' idea. Keep the truck analogy. The key discipline: compare like with like, so international with international, and growth with growth.");

  // ================= 13. SATELLITE RESULT =================
  const pwOrder = D.pw.filter((r) => !r[0].startsWith("ALL"));
  const PWN = { ...NAME, MBPA_JNPA: "Mumbai + JNPA" };
  s = content("Capacity and space", "From space, the national total checks out. Several ports don't.");
  sub(s, "Average yearly growth of international cargo, FY2020-21 to FY2024-25");
  s.addChart(pres.charts.BAR, [
    { name: "Official figures", labels: pwOrder.map((r) => PWN[r[0]]), values: pwOrder.map((r) => r[1]) },
    { name: "Satellite estimate", labels: pwOrder.map((r) => PWN[r[0]]), values: pwOrder.map((r) => r[2]) },
  ], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, barGapWidthPct: 40, chartColors: [HEX.teal, HEX.orange],
    showLegend: true, legendPos: "t", showTitle: true, title: "Yearly growth, % (international cargo only)",
    valAxisLabelFormatCode: '0"%"', catAxisLabelRotate: -45, ...axis(), objectName: "Official vs satellite growth chart",
  });
  stat(s, 8.9, 1.85, 1.9, "5.78%", "official growth, all ports", HEX.teal, 32);
  stat(s, 10.9, 1.85, 1.9, "5.84%", "satellite growth, all ports", HEX.orange, 32);
  stat(s, 8.9, 3.2, 3.9, "70%", "of port-years agree on whether cargo rose or fell", HEX.deep, 32);
  lens(s, 8.7, 4.6, 4.05, 2.2, "Satellites see about ¾ of official tonnes (0.32× at Deendayal, 1.31× at Visakhapatnam). Port boundaries that miss offshore terminals or include private neighbours could explain gaps, but these are hypotheses that weren't tested.");
  src(s, "Source: IMF PortWatch; BPS overseas cargo; output table D2_cargo_growth_agreement.");
  s.addNotes("The system match is remarkable: 5.78 vs 5.84. That independently confirms the growth premise. At port level, trust it less: Deendayal, Visakhapatnam and Mormugao disagree. Paradip can't be tested because its growth is coastal.");

  // ================= 14. BACKTEST =================
  pres.addSection({ title: "Looking ahead" });
  const wp = D.wape.filter((r) => r[3] === "h=1-5");
  const MN = { naive: "No change (naive)", drift: "Drift", cagr: "Growth rate (CAGR)", linear: "Straight-line trend", holt_damped: "Damped trend (Holt)" };
  const mOrd = ["naive", "drift", "holt_damped", "cagr", "linear"];
  s = content("Looking ahead", "Before trusting a forecast, we tested it on the past");
  sub(s, "Pretend it is an earlier year, forecast the next five years, then check against what really happened");
  const tl = [["Train", "Fit models on years up to, say, FY2017-18"], ["Predict", "Forecast 1 to 5 years ahead, without looking"], ["Score", "Compare with actual cargo, % miss"], ["Repeat", "Move the start year forward, to FY2023-24"]];
  for (let i = 0; i < 4; i++) {
    const y = 1.95 + i * 1.18;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y, w: 0.6, h: 0.6, fill: { color: HEX.teal }, line: { color: HEX.teal }, objectName: "Step " + (i + 1) });
    s.addText(String(i + 1), { x: 0.6, y, w: 0.6, h: 0.6, align: "center", valign: "middle", fontSize: 18, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
    s.addText([{ text: tl[i][0], options: { bold: true, fontSize: 16, color: C.text1, breakLine: true } }, { text: tl[i][1], options: { fontSize: 14, color: C.text2 } }],
      { x: 1.4, y: y - 0.05, w: 3.3, h: 1.05, valign: "top", margin: 0, isTextBox: true });
  }
  s.addChart(pres.charts.BAR, [{ name: "Average miss %", labels: mOrd.map((m) => MN[m]), values: mOrd.map((m) => wp.find((r) => r[1] === m)[2]) }], {
    x: 4.9, y: 1.8, w: 4.3, h: 5.0, barDir: "bar", barGapWidthPct: 40,
    chartColors: mOrd.map((m) => (m === "naive" ? HEX.steel : HEX.teal)),
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ink, dataLabelFormatCode: '0.0"%"',
    showLegend: false, showTitle: true, title: "Average miss, system total, 1–5 years ahead", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 11, ...axis(), objectName: "Backtest error chart",
  });
  lens(s, 9.5, 1.85, 3.25, 4.95, "Metric: WAPE over 25 rolling forecasts. Rule fixed before results: simplest model within 1 point of the best. A fixed holdout (train to FY2018-19) agrees: no-change 9.1% vs 4.1–5.7%. Six ports got 'no change' because no trend beat it. That means no reliable trend, not no growth.");
  src(s, "Source: output tables E2_model_accuracy_summary, E2_model_selection; report ch. 9.");
  s.addNotes("For students: like checking a weather app by asking it to 'predict' last week. For experts: rolling-origin backtest, WAPE, a pre-registered simplicity rule; port-level choices sum bottom-up.");

  // ================= 15. FY2030 =================
  const fcY = D.fc.map((r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9));
  const allY = [...yrs, ...fcY];
  const pad = (arr, before, after) => [...Array(before).fill(null), ...arr, ...Array(after).fill(null)];
  const n = yrs.length;
  s = content("Looking ahead", "By FY2030: about 946 million tonnes, so plan for a range");
  sub(s, "If the past 15 years continue, cargo keeps rising, but more slowly (about 2% a year)");
  s.addChart(pres.charts.LINE, [
    { name: "Actual", labels: allY, values: pad(D.major, 0, 5) },
    { name: "Forecast", labels: allY, values: pad([D.major[n - 1], ...D.fc.map((r) => r[1])], n - 1, 0) },
    { name: "80% range, high", labels: allY, values: pad([D.major[n - 1], ...D.fc.map((r) => r[3])], n - 1, 0) },
    { name: "80% range, low", labels: allY, values: pad([D.major[n - 1], ...D.fc.map((r) => r[2])], n - 1, 0) },
  ], {
    x: 0.5, y: 1.8, w: 7.9, h: 5.0, chartColors: [HEX.ink, HEX.teal, "9FC7CE", "9FC7CE"], lineSize: 3, lineDataSymbol: "none",
    displayBlanksAs: "gap", showLegend: true, legendPos: "t", showTitle: true, title: "Cargo at the 12 major ports, million tonnes",
    valAxisMinVal: 500, valAxisMaxVal: 1100, valAxisMajorUnit: 100, catAxisLabelRotate: -45, ...axis(), objectName: "Forecast chart",
  });
  stat(s, 8.9, 1.85, 3.9, "946 MT", "most likely, FY2029-30 (80% range 884 to 1,091)", HEX.teal);
  stat(s, 8.9, 3.3, 3.9, "5 ports", "pass 60% capacity use if nothing is built: Mumbai, JNPA, Kolkata, Kamarajar, Paradip", HEX.orange, 36);
  lens(s, 8.7, 5.0, 4.05, 1.8, "First real check: FY2025-26 provisional 914.7 MT vs 870 forecast. It was 4.9% too low, but still inside the band. Univariate and conditional: no GDP or policy drivers.");
  src(s, "Source: output tables E3_aggregate_cargo_forecast, E5_capacity_adequacy; MoPSW March-2026 bulletin. Ch. 9 (946 MT) is the official FY2030 answer.");
  s.addNotes("Read it as 'if the past continues'. The band matters more than the line. The early check shows growth ran ahead of the trend, which strengthens the case for trigger-based capacity at Mumbai–JNPA. Don't mix in the 2047 model's 981 MT; it is a different, national model.");

  // ================= 16. PLAN LESSON =================
  s = content("Looking ahead", "Big long-range plans missed by almost half");
  sub(s, "A c.2008 government plan expected far more cargo than arrived, which is why ranges beat single numbers");
  s.addChart(pres.charts.BAR, [{ name: "MT", labels: ["2008 plan for 2025-26", "Actual, FY2024-25"], values: [1595, 855] }], {
    x: 0.5, y: 1.8, w: 6.2, h: 5.0, barGapWidthPct: 60, chartColors: [HEX.steel, HEX.teal],
    showValue: true, dataLabelPosition: "outEnd", dataLabelColor: HEX.ink, dataLabelFormatCode: "#,##0",
    showLegend: false, showTitle: true, title: "Major-port cargo, million tonnes", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 1800, ...axis(), objectName: "Plan vs actual chart",
  });
  stat(s, 7.2, 1.85, 5.5, "680 vs 194 MT", "containers: planned vs actual", HEX.orange, 40);
  lens(s, 7.0, 3.5, 5.75, 2.2, "Roughly 64% of the gap is slower national growth and 36% is lost share to other ports. This split depends on assumptions. The lesson for FY2030 and beyond: publish ranges, set triggers (build when use passes a line) and review yearly, instead of betting on one number.");
  src(s, "Source: Maritime Agenda / Perspective Plan (c.2008); output table F2_perspective_plan_check; report ch. 11.");
  s.addNotes("Optional slide if time is short. It links the forecast back to policy: humility about the future.");

  // ================= 17. RECOMMENDATIONS =================
  pres.addSection({ title: "So what" });
  s = content("So what", "What should change: measure first, then build only where it binds");
  sub(s, "Five low-cost steps for the next 0–2 years (Tier 1 of 11 recommendations)");
  const recs = [
    [fa.FaRulerCombined, "Publish clear definitions", "Fix the measuring rulers: turnaround, capacity, a correction log, and private vs port-run terminals (REC01)"],
    [fa.FaMagnifyingGlass, "Diagnose Deendayal ship by ship", "Find why turnaround doubled before building anything (REC02)"],
    [fa.FaCalendarCheck, "Berth windows and cargo-ready rules", "Cut waiting that isn't the port's fault (REC03)"],
    [fa.FaRecycle, "Use before build", "At ports using less than half their capacity (REC05)"],
    [fa.FaShieldHalved, "Ring-fence Mumbai's pensions", "So operating gains reach the bottom line (REC06)"],
  ];
  for (let i = 0; i < recs.length; i++) {
    const col = i < 3 ? 0 : 1, row = i < 3 ? i : i - 3;
    const x = 0.6 + col * 6.2, y = 1.95 + row * 1.5;
    await iconCircle(s, recs[i][0], x, y, 0.8, i === 4 ? HEX.orange : HEX.teal, recs[i][1]);
    s.addText([{ text: recs[i][1], options: { bold: true, fontSize: 17, color: C.text1, breakLine: true } }, { text: recs[i][2], options: { fontSize: 14, color: C.text2 } }],
      { x: x + 1.0, y: y - 0.05, w: 4.9, h: 1.3, valign: "top", margin: 0, isTextBox: true });
  }
  lens(s, 6.8, 4.95, 5.95, 1.85, "Each port has a different binding constraint: capacity at Mumbai–JNPA, operations at Deendayal, cargo demand at VOCPA and Mormugao, legacy cost at Mumbai and Kolkata. One national fix won't work; no composite 'port score' was built, on purpose.");
  src(s, "Source: report ch. 15 (Table 12) and ch. 16 (Table 15).");
  s.addNotes("Tier 2 (2–5 years) includes trigger-based Mumbai–JNPA capacity, Kolkata restructuring, coastal berths. Mention only if asked.");

  // ================= 18. LIMITS =================
  s = content("So what", "What this study does not prove");
  sub(s, "Being honest about limits is part of the result");
  const lim = [
    ["Why Deendayal slowed", "Capacity is ruled out; the real cause is unknown"],
    ["Why other ports win share", "Not tested in this study"],
    ["That privatisation causes productivity", "One port (JNPA), an association only"],
    ["Growth causes better finances", "All links are associations across 12 ports"],
    ["One efficiency ranking", "No DEA score: private terminals' staff and costs aren't in the data"],
    ["The future", "Forecasts mean 'if the past continues', not predictions of policy"],
  ];
  for (let i = 0; i < lim.length; i++) {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.6 + col * 4.1, y = 1.95 + row * 2.45;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 3.8, h: 2.15, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Limit card " + (i + 1) });
    await iconCircle(s, fa.FaCircleQuestion, x + 0.25, y + 0.25, 0.55, HEX.steel, "Open question");
    s.addText([{ text: lim[i][0], options: { bold: true, fontSize: 16, color: C.text1, breakLine: true } }, { text: lim[i][1], options: { fontSize: 14, color: C.text2 } }],
      { x: x + 0.25, y: y + 0.9, w: 3.3, h: 1.15, valign: "top", margin: 0, isTextBox: true });
  }
  src(s, "Source: report ch. 17 (limitations) and the evidence audit.");
  s.addNotes("Experts will trust the rest more after this slide. Also mention the data limits: turnaround definition break, undefined capacity basis, satellite data only five years and international only.");

  // ================= 19. CLOSING =================
  pres.addSection({ title: "Close" });
  s = pres.addSlide({ masterName: "CLOSING", sectionTitle: "Close" });
  s.addText("Growth is not the same as competitiveness", { placeholder: "title" });
  const take = [
    ["For everyone", "India's major ports moved 50% more cargo and became cheaper to run, but other ports grew faster and ships stopped getting quicker after 2019."],
    ["For port managers", "Profit came from cost control, not volume. The next gains are port-specific: Deendayal's delays, Mumbai's pensions, Mumbai–JNPA's capacity."],
    ["For analysts", "Check definitions before trends, deflate money, test forecasts on the past, and use satellites for growth, not levels."],
  ];
  const takeIcons = [fa.FaUsers, fa.FaAnchor, fa.FaChartLine];
  for (let i = 0; i < 3; i++) {
    const x = 0.7 + i * 4.1;
    await iconCircle(s, takeIcons[i], x, 2.0, 0.8, HEX.teal, take[i][0]);
    s.addText([{ text: take[i][0].toUpperCase(), options: { bold: true, color: HEX.orange, fontSize: 13, charSpacing: 2, breakLine: true } },
      { text: take[i][1], options: { color: "FFFFFF", fontSize: 17 } }],
    { x, y: 3.05, w: 3.7, h: 2.3, valign: "top", margin: 0, paraSpaceAfter: 6, isTextBox: true, objectName: "Takeaway " + (i + 1) });
  }
  s.addText("Full detail, all sources and every calculation: The Port Paradox research report (90 pages, 22 tables, 24 exhibits).", { x: 0.7, y: 5.6, w: 11.9, h: 0.5, fontSize: 15, color: "CFE3EA", margin: 0, isTextBox: true, objectName: "Report pointer" });
  s.addText("Data: MoPSW Basic Port Statistics · port annual accounts · IMF PortWatch · World Bank WDI GDP deflator", { x: 0.7, y: 6.6, w: 11.9, h: 0.35, fontSize: 11, color: "9FB8C4", margin: 0, isTextBox: true, objectName: "Data credits" });
  s.addNotes("End on the three-audience takeaway, then invite questions. Authorship, if asked: research questions, scope and method rules are mine; code was written with an AI assistant at my request and reviewed step by step.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
