// Port Paradox deck v2 (editorial "harbour ledger" direction).
// Run: NODE_PATH=E:/tools/deck-node/node_modules node build_deck_v2.js <data.json> <out.pptx> <repoRoot> <pptxSkillDir>
// Shapes named a<step>_<name>[_wipeL|_wipeU|_after] get build animations in a later PowerPoint pass (animate.ps1).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const sharp = require("sharp");

const [, , DATA, OUT, ROOT, SKILL] = process.argv;
const D = JSON.parse(fs.readFileSync(DATA, "utf8"));
const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));

const X = {
  ink: "13202E", slate: "51606E", rule: "D5DCE2", mist: "F1F4F6", night: "0B1B2B", night2: "16304A",
  orange: "E8590C", sea: "1F7A8C", seaLt: "8FC3CC", fog: "C9D3DA", red: "B42318", green: "2F7D4F", pale: "9FB3C2",
};
const HEAD = "Bahnschrift SemiBold", BODY = "Segoe UI";
const THEME = {
  name: "Harbour Ledger", headFontFace: HEAD, bodyFontFace: BODY,
  colors: { dk1: X.ink, lt1: "FFFFFF", dk2: X.slate, lt2: X.mist, accent1: X.orange, accent2: X.sea, accent3: X.fog,
    accent4: X.seaLt, accent5: X.green, accent6: X.red, hlink: X.sea, folHlink: X.slate },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };
pres.title = "The Port Paradox, Seen from Space";
pres.author = "Almas Mallick";

const qph = (color) => ({ placeholder: { options: { name: "question", type: "body", x: 0.6, y: 0.42, w: 10.2, h: 0.38, fontSize: 15, bold: true, color, fontFace: BODY, margin: 0, valign: "top", align: "left" }, text: "" } });
const tph = (color) => ({ placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.82, w: 12.1, h: 0.95, fontSize: 28, color, fontFace: HEAD, margin: 0, valign: "top", align: "left" }, text: "" } });
pres.defineSlideMaster({ title: "LIGHT", background: { color: "FFFFFF" }, objects: [qph(X.orange), tph(X.ink)], slideNumber: { x: 12.25, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: X.pale, align: "right", fontFace: BODY } });
pres.defineSlideMaster({ title: "DARK", background: { color: X.night }, objects: [qph(X.orange), tph("FFFFFF")], slideNumber: { x: 12.25, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: "5E7891", align: "right", fontFace: BODY } });
pres.defineSlideMaster({ title: "COVER", background: { color: X.night }, objects: [] });

// ---------- helpers ----------
let S; // current slide
const T = (text, o) => S.addText(text, { margin: 0, isTextBox: true, fontFace: BODY, valign: "top", ...o });
const R = (o) => S.addShape(pres.shapes.RECTANGLE, { line: { color: o.fill?.color || X.rule, width: 0 }, ...o });
const L = (x, y, w, h, o = {}) => S.addShape(pres.shapes.LINE, { x, y, w, h, line: { color: X.rule, width: 1, ...o.line }, objectName: o.name, flipV: o.flipV });
// straight line between two points (pptx lines run top-left to bottom-right unless flipped)
const seg = (x1, y1, x2, y2, line, name) => S.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipV: (x2 > x1) !== (y2 > y1), line, objectName: name });
const O = (x, y, d, color, name, line) => S.addShape(pres.shapes.OVAL, { x: x - d / 2, y: y - d / 2, w: d, h: d, fill: { color }, line: { color: line || color, width: line ? 1.5 : 0 }, objectName: name });
function slide(master, sec, q, title) {
  S = pres.addSlide({ masterName: master, sectionTitle: sec });
  if (q) S.addText(q, { placeholder: "question" });
  if (title) S.addText(title, { placeholder: "title" });
  return S;
}
function marker(n, x, y, dark, name) { // numbered annotation marker, ties a chart spot to a note
  O(x, y, 0.34, dark ? X.night : "FFFFFF", name ? name + "_m" : undefined, X.orange);
  T(String(n), { x: x - 0.17, y: y - 0.17, w: 0.34, h: 0.34, fontSize: 12, bold: true, color: X.orange, align: "center", valign: "middle", objectName: name ? name + "_n" : undefined });
}
function note(n, x, y, w, text, o = {}) { // margin note with numbered marker
  marker(n, x + 0.17, y + 0.17, o.dark, o.name);
  T(text, { x: x + 0.5, y, w: w - 0.5, h: o.h || 1.2, fontSize: 14, color: o.dark ? "D5E0E8" : X.ink, objectName: o.name });
}
function fact(x, y, w, h, text, cite, o = {}) { // sourced "worth knowing" panel
  R({ x, y, w, h, fill: { color: o.dark ? X.night2 : X.night }, objectName: (o.name || "fact") + "_bg" });
  T([{ text: "Worth knowing", options: { bold: true, color: X.orange, fontSize: 13, breakLine: true } },
    { text, options: { color: "FFFFFF", fontSize: o.size || 15, breakLine: true } },
    { text: cite, options: { color: X.pale, fontSize: 10 } }],
  { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.35, paraSpaceAfter: 6, objectName: (o.name || "fact") + "_tx" });
}
const src = (text, dark) => T(text, { x: 0.6, y: 7.02, w: 11.3, h: 0.3, fontSize: 10, color: dark ? "6F8AA3" : X.pale, objectName: "Source" });
const sec = (label, dark) => T(label, { x: 9.7, y: 0.42, w: 3.0, h: 0.3, fontSize: 11, color: dark ? "6F8AA3" : X.pale, align: "right", objectName: "Section marker" });
const axis = (dark) => ({
  catAxisLabelColor: dark ? "9FB3C2" : X.slate, valAxisLabelColor: dark ? "9FB3C2" : X.slate,
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 11, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt", dataLabelFontSize: 11,
  valGridLine: { color: dark ? "22384D" : "E6EBEF", size: 0.75 }, catGridLine: { style: "none" },
  catAxisLineShow: false, valAxisLineShow: false, legendFontSize: 12, legendColor: dark ? "C9D6E0" : X.slate,
  titleFontSize: 13, titleColor: dark ? "FFFFFF" : X.ink,
});
const NAME = { DPA: "Deendayal", MbPA: "Mumbai", JNPA: "JNPA", MoPA: "Mormugao", NMPA: "New Mangalore", CoPA: "Cochin", VOCPA: "V.O. Chidambaranar", ChPA: "Chennai", KPL: "Kamarajar", VPA: "Visakhapatnam", PPA: "Paradip", SMP: "Kolkata", MBPA_JNPA: "Mumbai + JNPA" };
const BPS = "Source: MoPSW Basic Port Statistics, FY2010-11 to FY2024-25; author's analysis";

(async () => {
  const yrs = D.years.map((y) => "FY" + y);

  // ===== 1 COVER =====
  pres.addSection({ title: "Opening" });
  S = pres.addSlide({ masterName: "COVER", sectionTitle: "Opening" });
  const crop = await sharp(path.join(ROOT, "deliverables/report/assets/cover_ports.png")).extract({ left: 360, top: 560, width: 1250, height: 1393 }).png().toBuffer();
  S.addImage({ data: "image/png;base64," + crop.toString("base64"), x: 6.6, y: 0, w: 6.733, h: 7.5, altText: "India's 12 major ports as points of light on a dark map, like a night view from orbit", objectName: "a1_Port lights" });
  T("India's major ports moved 50% more cargo in 15 years.", { x: 0.7, y: 1.55, w: 5.8, h: 0.4, fontSize: 15, bold: true, color: X.orange });
  T("The Port Paradox,\nSeen from Space", { x: 0.7, y: 2.05, w: 6.0, h: 1.9, fontSize: 46, color: "FFFFFF", fontFace: HEAD, objectName: "Cover title" });
  T("Did that growth make them faster, financially stronger and more competitive? And can satellites check the official numbers?", { x: 0.7, y: 4.15, w: 5.5, h: 1.3, fontSize: 18, color: "C9D6E0" });
  T("Almas Mallick   |   FY2010-11 to FY2024-25   |   Companion to the research report", { x: 0.7, y: 6.55, w: 5.8, h: 0.35, fontSize: 11, color: "6F8AA3" });
  S.addNotes("Hook: 50% more cargo sounds like success. The deck asks whether it really was. 'Seen from space' = we test the official numbers against satellite ship-tracking. The lights on the right are the ports, drawn from the project's own coordinates.");

  // ===== 2 LEDGER =====
  slide("LIGHT", "Opening", "If cargo grew 50%, where is the paradox?", "Bigger and leaner, but not more competitive");
  sec("The answer first");
  const cols = [0.6, 3.9, 9.3];
  T("What we measured", { x: cols[0], y: 1.95, w: 3, h: 0.3, fontSize: 12, bold: true, color: X.slate });
  T("What happened, FY2010-11 to FY2024-25", { x: cols[1], y: 1.95, w: 5, h: 0.3, fontSize: 12, bold: true, color: X.slate });
  T("Verdict", { x: cols[2], y: 1.95, w: 3, h: 0.3, fontSize: 12, bold: true, color: X.slate });
  L(0.6, 2.32, 12.1, 0, { line: { color: X.ink, width: 1.25 } });
  const rows = [
    ["Cargo handled", "570 → 855 million tonnes", "Grew by half", X.green],
    ["Ship turnaround", "Halved by FY2018-19 (127 → 66 h). Since the new method in FY2019-20: 51 → 59 h", "Faster, then stuck", X.orange],
    ["Cost of earning ₹1", "66 → 43 paise (2-year averages)", "Much leaner", X.green],
    ["Share of India's cargo", "64% → 54%, as other ports grew faster", "Losing ground", X.red],
    ["Satellite cross-check", "Growth 5.78% a year officially vs 5.84% from space (FY2020-21 to FY2024-25)", "National total confirmed", X.sea],
  ];
  rows.forEach((r, i) => {
    const y = 2.45 + i * 0.82, nm = `a${i + 1}_row${i + 1}`;
    T(r[0], { x: cols[0], y, w: 3.2, h: 0.7, fontSize: 18, bold: true, color: X.ink, fontFace: HEAD, objectName: nm + "_a" });
    T(r[1], { x: cols[1], y: y + 0.02, w: 5.2, h: 0.7, fontSize: 15, color: X.slate, objectName: nm + "_b" });
    T(r[2], { x: cols[2], y, w: 3.4, h: 0.7, fontSize: 20, color: r[3], fontFace: HEAD, objectName: nm + "_c" });
    L(0.6, y + 0.74, 12.1, 0, { name: nm + "_rule" });
  });
  T([{ text: "The report's one-line answer: ", options: { color: X.slate } }, { text: "\u201CPartly, and mostly not through growth.\u201D", options: { color: X.ink, bold: true } }],
    { x: 0.6, y: 6.6, w: 12, h: 0.35, fontSize: 16, objectName: "a6_verdict" });
  src(BPS + "; IMF PortWatch; port accounts.");
  S.addNotes("Reveal one row per click. Say the verdict word, not the numbers. Point out the turnaround row already warns about a change of method; we come back to it. Last click: the one-line answer from the report.");

  // ===== 3 ORIGIN + METHOD =====
  slide("LIGHT", "Opening", "Where did the question come from, and how do you test it?", "One observation, three independent sources, 180 port-years");
  sec("Why and how");
  T([{ text: "The spark", options: { bold: true, color: X.orange, fontSize: 14, breakLine: true } },
    { text: "At Visakhapatnam Port, revenue grew about 13%, but costs grew faster.", options: { fontSize: 22, color: X.ink, fontFace: HEAD, breakLine: true } },
    { text: " ", options: { fontSize: 8, breakLine: true } },
    { text: "If a growing port can get weaker, cargo growth alone says little about how good a port is.", options: { fontSize: 15, color: X.slate } }],
  { x: 0.6, y: 2.0, w: 4.1, h: 2.6, objectName: "a1_spark" });
  fact(0.6, 4.75, 4.1, 2.0, "The same port ranked 19th of the world's container ports for efficiency in 2023, up from 115th in 2022.", "World Bank, Container Port Performance Index 2023; PIB, 2024", { name: "a5_fact" });
  // flow diagram
  const srcs = [["Government statistics", "MoPSW Basic Port Statistics"], ["Port accounts", "Income and costs, inflation-adjusted"], ["Satellite tracking", "IMF PortWatch, FY2020-21 on"]];
  srcs.forEach((s2, i) => {
    const y = 2.05 + i * 1.5;
    R({ x: 5.2, y, w: 2.5, h: 1.15, fill: { color: X.mist }, objectName: `a2_src${i}` });
    T([{ text: s2[0], options: { bold: true, fontSize: 15, color: X.ink, breakLine: true } }, { text: s2[1], options: { fontSize: 12, color: X.slate } }],
      { x: 5.35, y: y + 0.15, w: 2.25, h: 0.9, objectName: `a2_srct${i}` });
    S.addShape(pres.shapes.LINE, { x: 7.75, y: y + 0.57, w: 0.6, h: 0, line: { color: X.slate, width: 1.25, endArrowType: "triangle" }, objectName: `a3_arr${i}` });
  });
  // panel box
  R({ x: 8.45, y: 2.05, w: 1.75, h: 4.15, fill: { color: X.night }, objectName: "a3_panel" });
  T([{ text: "180", options: { fontSize: 40, color: "FFFFFF", fontFace: HEAD, breakLine: true } }, { text: "port-years", options: { fontSize: 14, color: "C9D6E0", breakLine: true } },
    { text: " ", options: { fontSize: 8, breakLine: true } }, { text: "12 ports × 15 financial years, April to March", options: { fontSize: 12, color: X.pale } }],
  { x: 8.6, y: 2.4, w: 1.5, h: 3.6, objectName: "a3_panelt" });
  S.addShape(pres.shapes.LINE, { x: 10.25, y: 4.12, w: 0.45, h: 0, line: { color: X.slate, width: 1.25, endArrowType: "triangle" }, objectName: "a4_arr" });
  const tests = ["Did cargo grow?", "Did ships move faster?", "Did finances improve?", "Do satellites agree?"];
  tests.forEach((t2, i) => {
    T([{ text: String(i + 1).padStart(2, "0") + "  ", options: { color: X.orange, bold: true } }, { text: t2, options: { color: X.ink } }],
      { x: 10.8, y: 2.2 + i * 1.0, w: 2.0, h: 0.8, fontSize: 15, objectName: `a4_test${i}` });
  });
  src("Sources: report ch. 1 to 3; World Bank CPPI 2023 (published June 2024); PIB release on CPPI 2023.");
  S.addNotes("Tell the internship story in two sentences. Then walk the flow: three sources that don't depend on each other, merged into one table of 180 port-years, used to answer four questions. Fun fact: the port that started it all is world-class on container efficiency, which is exactly why one metric is never the whole story.");

  // ===== 4 COAST MAP =====
  slide("LIGHT", "Opening", "Who are the 12 major ports?", "Two coastlines, twelve ports, and two giants");
  sec("The cast");
  const c25 = D.cargo25, dia = (c) => 0.75 * Math.sqrt(c / 150.4);
  const WX = 3.0, EX = 7.0, BY = 6.35, TY = 1.95;
  L(WX, TY, 0, BY - TY, { line: { color: X.fog, width: 6 }, name: "a1_westline" });
  L(WX, BY, EX - WX, 0, { line: { color: X.fog, width: 6 }, name: "a1_southline" });
  L(EX, TY, 0, BY - TY, { line: { color: X.fog, width: 6 }, name: "a1_eastline" });
  T("West coast", { x: WX - 1.5, y: 1.55, w: 3, h: 0.3, fontSize: 12, bold: true, color: X.slate, align: "center", objectName: "a1_wl" });
  T("East coast", { x: EX - 1.5, y: 1.55, w: 3, h: 0.3, fontSize: 12, bold: true, color: X.slate, align: "center", objectName: "a1_el" });
  const west = [["DPA", 2.25], ["MbPA", 3.05], ["JNPA", 3.8], ["MoPA", 4.55], ["NMPA", 5.2], ["CoPA", 5.85]];
  const east = [["SMP", 2.2], ["PPA", 3.05], ["VPA", 3.95], ["KPL", 4.7], ["ChPA", 5.4]];
  const big = (k) => k === "DPA" || k === "PPA";
  west.forEach(([k, y]) => { O(WX, y, dia(c25[k]), big(k) ? X.orange : X.sea, `a2_n${k}`); T(`${NAME[k]}  ${c25[k].toFixed(0)}`, { x: WX - 3.0, y: y - 0.17, w: 2.45, h: 0.34, fontSize: 14, color: X.ink, align: "right", bold: big(k), objectName: `a2_l${k}` }); });
  east.forEach(([k, y]) => { O(EX, y, dia(c25[k]), big(k) ? X.orange : X.sea, `a2_n${k}`); T(`${NAME[k]}  ${c25[k].toFixed(0)}`, { x: EX + 0.55, y: y - 0.17, w: 2.5, h: 0.34, fontSize: 14, color: X.ink, bold: big(k), objectName: `a2_l${k}` }); });
  O(5.0, BY, dia(c25.VOCPA), X.sea, "a2_nVOCPA");
  T(`V.O. Chidambaranar  ${c25.VOCPA.toFixed(0)}`, { x: 3.8, y: BY + 0.3, w: 2.4, h: 0.3, fontSize: 14, color: X.ink, align: "center", objectName: "a2_lVOCPA" });
  T("Million tonnes handled, FY2024-25 (circle area to scale)", { x: 3.6, y: 5.2, w: 2.8, h: 0.6, fontSize: 11, color: X.pale, align: "center", objectName: "a1_cap" });
  T([{ text: "35%", options: { fontSize: 54, color: X.orange, fontFace: HEAD, breakLine: true } },
    { text: "of all major-port cargo goes through just two ports: Deendayal (Kandla) and Paradip.", options: { fontSize: 15, color: X.ink } }],
  { x: 9.75, y: 1.95, w: 3.0, h: 2.2, objectName: "a3_stat" });
  fact(9.75, 4.35, 3.0, 2.4, "Kolkata is India's only riverine major port, about 232 km up the river from the sea pilot station, one of the longest port channels in the world.", "Syama Prasad Mookerjee Port, Kolkata: Brief History", { name: "a4_fact", size: 14 });
  src(BPS + ". 'Major' ports are run by central-government port authorities; others, e.g. Mundra, are 'non-major'.");
  S.addNotes("Read the coast like a metro line: west coast top to bottom, round the southern tip, then up the east coast. Two orange circles carry a third of the cargo. Fun fact on Kolkata: ships sail 232 km up the Hooghly to reach it, which is part of why its costs and depth constraints are different.");

  // ===== 5 GROWTH vs SHARE =====
  pres.addSection({ title: "Growth" });
  slide("LIGHT", "Growth", "Did the major ports win India's cargo boom?", "Up by half, but other ports grew more than twice as fast");
  sec("01  Growth");
  S.addChart(pres.charts.BAR, [
    { name: "12 major ports", labels: yrs, values: D.major },
    { name: "Non-major (state and private) ports", labels: yrs, values: D.nonmajor },
  ], { x: 0.45, y: 1.85, w: 8.2, h: 5.05, barGrouping: "stacked", barGapWidthPct: 40, chartColors: [X.sea, X.fog],
    showLegend: true, legendPos: "t", valAxisMaxVal: 1800, valAxisMajorUnit: 300, catAxisLabelRotate: -45,
    showTitle: false, ...axis(), objectName: "a1_Cargo chart_wipeL" });
  T("Million tonnes", { x: 0.6, y: 1.85, w: 2, h: 0.3, fontSize: 11, color: X.slate, objectName: "a1_unit" });
  T([{ text: "64%", options: { color: X.slate } }, { text: " → ", options: { color: X.pale } }, { text: "54%", options: { color: X.red } }],
    { x: 9.1, y: 1.9, w: 3.6, h: 0.9, fontSize: 48, fontFace: HEAD, objectName: "a2_share" });
  T("major ports' share of all cargo handled in India", { x: 9.1, y: 2.85, w: 3.6, h: 0.6, fontSize: 14, color: X.ink, objectName: "a2_sharel" });
  note(1, 9.1, 3.75, 3.6, "Non-major ports grew 6.3% a year against 2.9%, and took 60% of the national increase.", { name: "a3_note1", h: 1.1 });
  note(2, 9.1, 5.05, 3.6, "In containers, the high-value cargo, the major-port share fell from 82.8% to 55.0% (FY2012-13 to FY2024-25).", { name: "a4_note2", h: 1.4 });
  src(BPS + ". Share = major-port cargo ÷ all-India cargo.");
  S.addNotes("Chart draws in on click. Grey is everyone else. Note 1 for everyone: growth isn't winning. Note 2 for specialists: the loss is sharpest in containers, the most valuable trade. Why other ports win was not tested, so don't claim a cause.");

  // ===== 6 WHO GREW (shape bars) =====
  const cg = D.contrib.filter((r) => r[3].startsWith("FY2010-11")).map((r) => [r[0], r[1]]).sort((a, b) => b[1] - a[1]);
  slide("LIGHT", "Growth", "Whose growth is it?", "Two bulk-cargo ports delivered 57% of all new cargo");
  sec("01  Growth");
  const zx = 4.0, k6 = 4.2 / 94.4;
  T("Change in cargo, FY2010-11 to FY2024-25 (million tonnes)", { x: 0.6, y: 1.9, w: 7, h: 0.3, fontSize: 12, color: X.slate });
  L(zx, 2.3, 0, 4.5, { line: { color: X.slate, width: 1 } });
  cg.forEach(([k, v], i) => {
    const y = 2.38 + i * 0.37, col = big(k) ? X.orange : v < 0 ? X.red : X.fog;
    T(NAME[k], { x: 0.6, y: y, w: zx - 0.75 - (v < 0 ? Math.abs(v) * k6 : 0), h: 0.3, fontSize: 13, color: X.ink, align: "right", bold: big(k), valign: "middle" });
    const w = Math.abs(v) * k6;
    R({ x: v >= 0 ? zx : zx - w, y: y + 0.03, w, h: 0.26, fill: { color: col }, objectName: `a1_bar${k}_wipeL` });
    T((v > 0 ? "+" : "") + v.toFixed(0), { x: v >= 0 ? zx + w + 0.08 : zx + 0.1, y, w: 0.7, h: 0.3, fontSize: 13, color: X.ink, valign: "middle", bold: big(k), objectName: `a1_val${k}` });
  });
  T([{ text: "57%", options: { fontSize: 54, color: X.orange, fontFace: HEAD, breakLine: true } }, { text: "of the increase came from Paradip (+94 MT) and Deendayal (+68 MT).", options: { fontSize: 15, color: X.ink } }],
    { x: 9.1, y: 1.95, w: 3.6, h: 2.0, objectName: "a2_stat" });
  note(1, 9.1, 4.2, 3.6, "So a 'system average' mostly describes two bulk ports. Add Kamarajar and three ports explain 70% of growth.", { name: "a3_n1", h: 1.2 });
  note(2, 9.1, 5.5, 3.6, "Paradip's growth is mainly coastal shipping, which satellites cannot see. That matters later.", { name: "a3_n2", h: 1.2 });
  src(BPS + "; output table A1_growth_contribution.");
  S.addNotes("Bars grow on click. Orange = the two giants. Mormugao fell 32 MT. Note 2 sets up the satellite section: coastal cargo is invisible to PortWatch.");

  // ===== 7 TURNAROUND =====
  pres.addSection({ title: "Speed" });
  const trtOld = yrs.map((y) => (D.trt[y.replace("FY", "FY20")][0] === "old" ? D.trt[y.replace("FY", "FY20")][1] : null));
  const trtNew = yrs.map((y) => (D.trt[y.replace("FY", "FY20")][0] === "revised" ? D.trt[y.replace("FY", "FY20")][1] : null));
  slide("LIGHT", "Speed", "Are ships getting through the ports faster?", "Turnaround halved in eight years, then stopped improving");
  sec("02  Speed");
  const cx7 = 0.45, cy7 = 1.85, cw7 = 8.2, ch7 = 5.05, lay = { x: 0.08, y: 0.1, w: 0.9, h: 0.72 };
  S.addChart(pres.charts.LINE, [{ name: "Old method", labels: yrs, values: trtOld }, { name: "New method", labels: yrs, values: trtNew }], {
    x: cx7, y: cy7, w: cw7, h: ch7, layout: lay, chartColors: [X.fog, X.orange], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    displayBlanksAs: "gap", showLegend: false, valAxisMinVal: 0, valAxisMaxVal: 140, valAxisMajorUnit: 20, catAxisLabelRotate: -45, ...axis(), objectName: "a1_TRT chart_wipeL" });
  T("Average hours a ship spends at the port, 12 major ports", { x: 0.6, y: 1.85, w: 6, h: 0.3, fontSize: 11, color: X.slate, objectName: "a1_unit" });
  const px7 = cx7 + lay.x * cw7, pw7 = lay.w * cw7, py7 = cy7 + lay.y * ch7, ph7 = lay.h * ch7;
  const bx = px7 + (9 / 15) * pw7;
  L(bx, py7, 0, ph7, { line: { color: X.slate, width: 1.25, dashType: "dash" }, name: "a2_break" });
  T("Method changed here", { x: bx + 0.08, y: py7 + 0.05, w: 2.2, h: 0.3, fontSize: 12, bold: true, color: X.slate, objectName: "a2_breakl" });
  T("127 h", { x: px7 + 0.4, y: py7 + ph7 * (1 - 127 / 140) - 0.2, w: 1, h: 0.3, fontSize: 13, bold: true, color: X.slate, objectName: "a1_l127" });
  T("59 h", { x: px7 + pw7 - 0.55, y: py7 + ph7 * (1 - 59 / 140) - 0.45, w: 0.8, h: 0.3, fontSize: 13, bold: true, color: X.orange, objectName: "a1_l59" });
  T([{ text: "Old method", options: { bold: true, color: X.slate, breakLine: true } }, { text: "127 → 66 hours. Halved in eight years (FY11 to FY19).", options: { color: X.ink } }],
    { x: 9.1, y: 1.95, w: 3.6, h: 1.0, fontSize: 15, objectName: "a3_old" });
  T([{ text: "New method", options: { bold: true, color: X.orange, breakLine: true } }, { text: "51 → 59 hours. Slightly worse (FY20 to FY25).", options: { color: X.ink } }],
    { x: 9.1, y: 3.05, w: 3.6, h: 1.0, fontSize: 15, objectName: "a3_new" });
  note(1, 9.1, 4.3, 3.6, "The drop from 66 to 51 hours is a change of ruler, not progress. The two lines must never be joined.", { name: "a4_n1", h: 1.2 });
  note(2, 9.1, 5.55, 3.6, "The national stall hides one outlier: Deendayal went from 61 to 126 hours.", { name: "a4_n2", h: 1.0 });
  src(BPS + "; output table A2_TRT_trends. Turnaround = arrival to departure, including waiting for a berth.");
  S.addNotes("Bus-stop analogy for students: how long the bus sits at the stop. It halved, which is a big achievement. Then the ministry changed how it measures, and on the new ruler it has crept up. Experts: any '127 to 59' claim mixes two methods.");

  // ===== 8 TWO RULERS =====
  slide("LIGHT", "Speed", "The World Bank says Indian ports beat Singapore on turnaround. So who's right?", "0.9 days or 2 days? Both, because they measure different things");
  sec("02  Speed");
  T([{ text: "0.9", options: { fontSize: 66, color: X.sea, fontFace: HEAD } }, { text: " days", options: { fontSize: 22, color: X.sea, fontFace: HEAD } }],
    { x: 0.6, y: 1.95, w: 3.6, h: 1.1, objectName: "a1_wb" });
  T("World Bank, Logistics Performance Index 2023. Ahead of Singapore (1.0), the UAE (1.1) and the USA (1.5).", { x: 0.6, y: 3.05, w: 5.2, h: 0.75, fontSize: 14, color: X.ink, objectName: "a1_wbl" });
  T([{ text: "2.0", options: { fontSize: 66, color: X.orange, fontFace: HEAD } }, { text: " days", options: { fontSize: 22, color: X.orange, fontFace: HEAD } }],
    { x: 6.9, y: 1.95, w: 3.6, h: 1.1, objectName: "a2_mo" });
  T("Ministry statistics, all 12 major ports, FY2022-23 (49 hours). Same country, similar time.", { x: 6.9, y: 3.05, w: 5.6, h: 0.75, fontSize: 14, color: X.ink, objectName: "a2_mol" });
  // ship stay timeline
  const ty = 4.6, tx = 0.6, tw = 12.1, wait = 0.42; // wait share illustrative
  T("A ship's stay at port", { x: tx, y: 4.05, w: 4, h: 0.3, fontSize: 12, bold: true, color: X.slate, objectName: "a3_tl" });
  R({ x: tx, y: ty, w: tw * wait, h: 0.5, fill: { color: X.fog }, objectName: "a3_wait_wipeL" });
  R({ x: tx + tw * wait, y: ty, w: tw * (1 - wait), h: 0.5, fill: { color: X.seaLt }, objectName: "a3_berth_wipeL" });
  T("Waiting at anchor for a berth", { x: tx + 0.15, y: ty + 0.1, w: 4.5, h: 0.3, fontSize: 13, color: X.ink, objectName: "a3_waitl" });
  T("At the berth, loading and unloading", { x: tx + tw * wait + 0.15, y: ty + 0.1, w: 5, h: 0.3, fontSize: 13, color: X.ink, objectName: "a3_berthl" });
  // rulers
  L(tx + tw * wait, ty + 0.75, tw * (1 - wait), 0, { line: { color: X.sea, width: 2.5, beginArrowType: "oval", endArrowType: "oval" }, name: "a4_wbr" });
  T("World Bank ruler: container ships only, from ship-tracking data, time at anchor left out", { x: tx + tw * wait, y: ty + 0.85, w: tw * (1 - wait), h: 0.3, fontSize: 13, color: X.sea, bold: true, objectName: "a4_wbrl" });
  L(tx, ty + 1.35, tw, 0, { line: { color: X.orange, width: 2.5, beginArrowType: "oval", endArrowType: "oval" }, name: "a5_mor" });
  T("Ministry ruler: every ship, bulk and container, from arrival to departure, waiting included", { x: tx, y: ty + 1.45, w: tw, h: 0.3, fontSize: 13, color: X.orange, bold: true, objectName: "a5_morl" });
  src("Sources: PIB, 11 Feb 2025 (World Bank LPI 2023); OECD (2026) on the container-ship turnaround metric; MoPSW BPS FY2022-23. Bar lengths are illustrative.");
  S.addNotes("The surprise slide. Same country, two respectable numbers, more than twice apart. The World Bank figure follows container ships and excludes anchorage waiting; the ministry figure averages every ship, including slow bulk carriers, and counts the wait. Neither is wrong. Lesson that runs through the whole project: check the ruler before comparing numbers. Bar lengths on the timeline are illustrative, not data.");

  // ===== 9 MONEY =====
  pres.addSection({ title: "Money" });
  const opexReal = D.rev_real.map((r, i) => Math.round((r * D.opratio_calc[i]) / 100));
  slide("LIGHT", "Money", "How can ports get richer without charging more?", "Income per tonne stayed flat. The cost of earning it fell by a third");
  sec("03  Money");
  const lay9 = { x: 0.08, y: 0.1, w: 0.82, h: 0.72 };
  S.addChart(pres.charts.LINE, [{ name: "Income per tonne", labels: yrs, values: D.rev_real }, { name: "Operating cost per tonne", labels: yrs, values: opexReal }], {
    x: 0.45, y: 1.85, w: 8.2, h: 5.05, layout: lay9, chartColors: [X.sea, X.orange], lineSize: 3.5, lineDataSymbol: "none", showLegend: false,
    valAxisMinVal: 0, valAxisMaxVal: 300, valAxisMajorUnit: 50, catAxisLabelRotate: -45, ...axis(), objectName: "a1_Money chart_wipeL" });
  T("Rupees per tonne, at FY2024-25 prices (12 major ports)", { x: 0.6, y: 1.85, w: 6, h: 0.3, fontSize: 11, color: X.slate, objectName: "a1_unit" });
  const px9 = 0.45 + lay9.x * 8.2, pw9 = lay9.w * 8.2, py9 = 1.85 + lay9.y * 5.05, ph9 = lay9.h * 5.05;
  const yv = (v) => py9 + ph9 * (1 - v / 300);
  T("Income  ₹248", { x: px9 + pw9 + 0.05, y: yv(248) - 0.16, w: 1.3, h: 0.32, fontSize: 13, bold: true, color: X.sea, objectName: "a1_li" });
  T("Cost  ₹105", { x: px9 + pw9 + 0.05, y: yv(105) - 0.16, w: 1.3, h: 0.32, fontSize: 13, bold: true, color: X.orange, objectName: "a1_lc" });
  T("₹160", { x: px9 - 0.05, y: yv(160) + 0.08, w: 0.8, h: 0.3, fontSize: 12, color: X.orange, objectName: "a1_lc0" });
  T([{ text: "66 → 43", options: { fontSize: 50, color: X.ink, fontFace: HEAD, breakLine: true } }, { text: "paise spent to earn each ₹1 (the operating ratio, 2-year averages)", options: { fontSize: 15, color: X.ink } }],
    { x: 9.75, y: 1.95, w: 3.0, h: 2.1, objectName: "a2_ratio" });
  note(1, 9.75, 4.3, 3.0, "Without removing inflation, income per tonne looks like it nearly doubled (₹133 → ₹248).", { name: "a3_n1", h: 1.15 });
  note(2, 9.75, 5.5, 3.0, "Faster-growing ports did not improve more (ρ = −0.19, 12 ports). Profit didn't need growth.", { name: "a4_n2", h: 1.2 });
  src("Sources: BPS finance tables; World Bank GDP deflator. Cost line = income per tonne × operating ratio (calculated).");
  S.addNotes("This is the paradox itself. Flat real price, falling real cost. Note 1 is why 'real money' matters: nominal figures would tell a false growth story. Note 2 is the punchline for experts: the financial gains were not driven by volume.");

  // ===== 10 MUMBAI WATERFALL (shapes) =====
  slide("LIGHT", "Money", "Does a leaner port always end the year in profit?", "Mumbai's port made money; its pension bills made a loss");
  sec("03  Money");
  const steps = [["Operating surplus", 1359, "pos"], ["Other income", 370, "pos"], ["Pension fund", -2177, "neg"], ["Gratuity fund", -317, "neg"], ["Other charges", -268, "neg"], ["Final result", -1032, "res"]];
  const top = 2.35, hgt = 3.75, vmax = 1729, vmin = -1032, kk = hgt / (vmax - vmin), y0 = top + vmax * kk;
  L(0.6, y0, 8.2, 0, { line: { color: X.slate, width: 1 } });
  T("₹ crore, FY2024-25", { x: 0.6, y: 1.9, w: 3, h: 0.3, fontSize: 11, color: X.slate });
  let run = 0;
  steps.forEach(([lab, v, t], i) => {
    const x = 0.75 + i * 1.37, w = 1.05;
    let a, b;
    if (t === "res") { a = 0; b = v; } else { a = run; b = run + v; run = b; }
    const yTop = y0 - Math.max(a, b) * kk, h = Math.abs(b - a) * kk;
    R({ x, y: yTop, w, h, fill: { color: t === "pos" ? X.sea : t === "neg" ? X.orange : X.red }, objectName: `a1_wf${i}_after` });
    T((v > 0 ? "+" : "−") + Math.abs(v).toLocaleString("en-IN"), { x: x - 0.2, y: v > 0 ? yTop - 0.35 : yTop + h + 0.05, w: w + 0.4, h: 0.3, fontSize: 14, bold: true, align: "center", color: X.ink, objectName: `a1_wfv${i}` });
    T(lab, { x: x - 0.15, y: 6.4, w: w + 0.3, h: 0.5, fontSize: 12, align: "center", color: X.slate, objectName: `a1_wfl${i}` });
  });
  T([{ text: "1.83×", options: { fontSize: 56, color: X.orange, fontFace: HEAD, breakLine: true } }, { text: "pension and gratuity charges compared with the port's operating surplus", options: { fontSize: 15, color: X.ink } }],
    { x: 9.5, y: 1.95, w: 3.25, h: 2.1, objectName: "a2_stat" });
  note(1, 9.5, 4.35, 3.25, "One year only. The year before, the multiple was 1.36×. The auditor also flags pension under-provisioning.", { name: "a3_n1", h: 1.3 });
  note(2, 9.5, 5.7, 3.25, "Running the port better can't fix a legacy bill. Ring-fence it (REC06).", { name: "a3_n2", h: 0.9 });
  src("Source: Mumbai Port Authority annual accounts FY2024-25 (P&L, Schedule XII); output table F2_mumbai_fy2025_bridge.");
  S.addNotes("One click plays the bridge bar by bar. Read it like a bank statement: money in from operations and other income, then pension, gratuity and other charges take it below zero. 1,359 + 370 − 2,177 − 317 − 268 = −1,032 crore.");

  // ===== 11 DEENDAYAL =====
  slide("LIGHT", "Money", "Can a port's books improve while its ships wait longer?", "Deendayal: healthier accounts, ships waiting twice as long");
  sec("03  Money");
  const dT = D.dpa_trt, dR = D.dpa_ratio;
  S.addChart(pres.charts.LINE, [{ name: "Turnaround (hours)", labels: dT.map((r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9)), values: dT.map((r) => r[1]) }], {
    x: 0.45, y: 2.25, w: 6.0, h: 3.0, chartColors: [X.orange], lineSize: 3.5, lineDataSymbol: "circle", lineDataSymbolSize: 7, showLegend: false,
    showValue: true, dataLabelPosition: "t", dataLabelColor: X.ink, dataLabelFormatCode: "0", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 150, ...axis(), objectName: "a1_dT_wipeL" });
  T([{ text: "Ship turnaround: 61 → 126 hours", options: { bold: true, color: X.orange, breakLine: true } }, { text: "FY2019-20 to FY2024-25, new method", options: { color: X.slate, fontSize: 12 } }],
    { x: 0.6, y: 1.85, w: 5.8, h: 0.6, fontSize: 16, objectName: "a1_dTl" });
  S.addChart(pres.charts.LINE, [{ name: "Operating ratio (%)", labels: dR.map((r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9)), values: dR.map((r) => r[1]) }], {
    x: 6.75, y: 2.25, w: 6.1, h: 3.0, chartColors: [X.sea], lineSize: 3.5, lineDataSymbol: "none", showLegend: false, valAxisMinVal: 0, valAxisMaxVal: 100,
    valAxisMajorUnit: 25, catAxisLabelRotate: -45, ...axis(), objectName: "a2_dR_wipeL" });
  T([{ text: "Cost to earn ₹1: 79 → 38 paise", options: { bold: true, color: X.sea, breakLine: true } }, { text: "2-year averages, FY2010-12 to FY2023-25 (lower is better)", options: { color: X.slate, fontSize: 12 } }],
    { x: 6.9, y: 1.85, w: 5.8, h: 0.6, fontSize: 16, objectName: "a2_dRl" });
  R({ x: 0.6, y: 5.5, w: 12.1, h: 1.3, fill: { color: X.mist }, objectName: "a3_strip" });
  T([{ text: "Not a space problem: ", options: { bold: true } }, { text: "about half its capacity was used. " },
    { text: "In FY2024-25 ships waited 68.8 hours for a berth, and 60.5 of those hours were booked to the 'non-port' account ", options: {} },
    { text: "(delays the port attributes to ship or cargo interests). The cause is unproven; a ship-by-ship check comes before any new berth (REC02).", options: {} }],
  { x: 0.85, y: 5.65, w: 11.6, h: 1.05, fontSize: 15, color: X.ink, objectName: "a3_stript" });
  src(BPS + "; output tables A2_TRT_trends, B3_operating_ratio, C1_capacity_utilisation.");
  S.addNotes("Two lines moving in opposite directions at the same port. Be careful with periods: turnaround is the last six years, the ratio is the full 15. Do not offer a cause; the 'non-port account' booking is a clue, not proof.");

  // ===== 12 CAPACITY LOLLIPOP =====
  pres.addSection({ title: "Capacity" });
  const uO = ["MbPA", "SMP", "JNPA", "VPA", "PPA", "DPA", "KPL", "CoPA", "NMPA", "ChPA", "VOCPA", "MoPA"];
  slide("LIGHT", "Capacity", "Does India need to build more port capacity?", "Mostly no: half the system is idle, but three ports are filling up");
  sec("04  Capacity");
  const lx = 3.0, lw = 5.6, ly = 2.3;
  T("Share of capacity used, FY2024-25", { x: 0.6, y: 1.9, w: 5, h: 0.3, fontSize: 12, color: X.slate });
  uO.forEach((k, i) => {
    const y = ly + i * 0.37 + 0.15, v = D.util[k], hot = v >= 60;
    T(NAME[k], { x: 0.6, y: y - 0.15, w: lx - 0.75, h: 0.3, fontSize: 13, color: X.ink, align: "right", valign: "middle", bold: hot });
    L(lx, y, (v / 100) * lw, 0, { line: { color: hot ? X.orange : X.fog, width: 2.5 }, name: `a1_lp${k}_wipeL` });
    O(lx + (v / 100) * lw, y, 0.2, hot ? X.orange : X.slate, `a1_ld${k}`);
    T(v + "%", { x: lx + lw + 0.15, y: y - 0.15, w: 0.6, h: 0.3, fontSize: 12, color: X.ink, valign: "middle", objectName: `a1_lv${k}` });
  });
  const x60 = lx + 0.6 * lw;
  L(x60, ly - 0.05, 0, 12 * 0.37 + 0.25, { line: { color: X.ink, width: 1, dashType: "dash" }, name: "a2_60" });
  T("60%: planning warning line", { x: x60 + 0.08, y: 1.9, w: 2.6, h: 0.3, fontSize: 12, bold: true, color: X.ink, objectName: "a2_60l" });
  T([{ text: "51%", options: { fontSize: 56, color: X.sea, fontFace: HEAD, breakLine: true } }, { text: "of capacity used across all 12 ports", options: { fontSize: 15, color: X.ink } }],
    { x: 9.4, y: 1.95, w: 3.35, h: 1.7, objectName: "a3_stat" });
  note(1, 9.4, 3.8, 3.35, "Pressure is local: Mumbai, Kolkata, JNPA. Elsewhere, use before you build (REC05).", { name: "a3_n1", h: 1.0 });
  fact(9.4, 4.95, 3.35, 1.85, "India's Maritime Amrit Kaal Vision 2047 aims for more than 10,000 MTPA of port capacity, so where it goes matters as much as how much.", "MoPSW, Maritime Amrit Kaal Vision 2047", { name: "a4_fact", size: 13 });
  src("Source: MoPSW BPS FY2024-25; output table C1_capacity_utilisation. Capacity basis is undefined in the source, so levels are indicative.");
  S.addNotes("A car park that's half empty doesn't need more spaces. 60% is a planning trigger, not a hard limit. Specialists: the capacity basis is undefined in the source, and two editions print last year's figure.");

  // ===== 13 AIS DIAGRAM (dark) =====
  pres.addSection({ title: "From space" });
  slide("DARK", "From space", "How can a satellite weigh a ship's cargo?", "It watches how deep the ship sits in the water");
  sec("05  Seen from space", true);
  const wl = 5.05; // water line
  // satellite
  R({ x: 5.55, y: 1.95, w: 0.4, h: 0.4, fill: { color: "C9D6E0" }, objectName: "a1_satb" });
  R({ x: 4.85, y: 2.05, w: 0.62, h: 0.2, fill: { color: X.sea }, objectName: "a1_satl" });
  R({ x: 6.03, y: 2.05, w: 0.62, h: 0.2, fill: { color: X.sea }, objectName: "a1_satr" });
  T("Satellites and coast stations listen", { x: 6.85, y: 1.98, w: 4.2, h: 0.35, fontSize: 14, color: "C9D6E0", objectName: "a1_satt" });
  function ship(cx, lift, nm, label, sub) {
    const hullY = wl - 0.55 - lift;
    S.addShape(pres.shapes.TRAPEZOID, { x: cx - 1.6, y: hullY, w: 3.2, h: 0.75, fill: { color: "D5E0E8" }, line: { color: "D5E0E8", width: 0 }, flipV: true, objectName: nm + "_hull" });
    R({ x: cx + 0.55, y: hullY - 0.55, w: 0.7, h: 0.55, fill: { color: "D5E0E8" }, objectName: nm + "_bridge" });
    R({ x: cx - 1.2, y: hullY - 0.4, w: 1.5, h: 0.4, fill: { color: X.orange }, objectName: nm + "_box" });
    seg(cx + 0.9, hullY - 0.55, 5.75, 2.4, { color: X.orange, width: 1.25, dashType: "sysDash" }, nm + "_sig");
    T([{ text: label, options: { bold: true, color: "FFFFFF", fontSize: 16, breakLine: true } }, { text: sub, options: { color: "C9D6E0", fontSize: 13 } }],
      { x: cx - 1.6, y: 5.75, w: 3.4, h: 0.9, objectName: nm + "_t" });
  }
  // sea drawn after ships so hulls look submerged
  ship(2.6, 0.12, "a2_shipA", "Arrives sitting high", "Light: little cargo on board");
  ship(9.6, -0.22, "a3_shipB", "Leaves sitting deep", "Heavier: cargo loaded");
  R({ x: 0.6, y: wl, w: 12.1, h: 0.6, fill: { color: X.sea, transparency: 25 }, objectName: "a1_sea" });
  T("Draught difference × ship size and type = estimated tonnes", { x: 4.6, y: 3.55, w: 3.2, h: 0.6, fontSize: 14, bold: true, color: X.orange, align: "center", objectName: "a4_formula" });
  src("Sources: IMF PortWatch; Cerdeiro, Komaromi, Liu and Saeed (2020), IMF Working Paper 20/57. Drawing is schematic.", true);
  S.addNotes("Every large ship broadcasts a radio signal (AIS) with its position and how deep it sits. Compare the depth when it arrives and leaves, add the ship's size and type, and you get an estimate of cargo loaded or unloaded. Truck analogy: you can tell a loaded truck by how low it sits on its wheels.");

  // ===== 14 AIS fact + rules (dark) =====
  slide("DARK", "From space", "Can that really replace official trade statistics?", "Not replace, but check: a fair test compares like with like");
  sec("05  Seen from space", true);
  fact(0.6, 1.95, 5.9, 2.05, "The method began as a 2020 IMF experiment: researchers turned the radio signals ships send for navigational safety into trade statistics, using machine learning to draw port boundaries and rebuild voyages.", "Cerdeiro et al. (2020), 'World Seaborne Trade in Real Time', IMF WP/20/57", { dark: true, name: "a1_fact", size: 16 });
  const rules = [["International cargo only", "Satellites can't separate coastal trips, so the test uses official overseas cargo, never totals."],
    ["Growth, not tonnes", "PortWatch says its most reliable signal is change over time, so we compare growth rates."],
    ["Same calendar", "Daily satellite data are summed into India's April–March financial years."],
    ["Same place", "Mumbai and JNPA share one satellite area, so their official figures are added together."]];
  rules.forEach(([h, b], i) => {
    const y = 1.95 + i * 1.18;
    T(String(i + 1).padStart(2, "0"), { x: 7.0, y, w: 0.6, h: 0.5, fontSize: 22, color: X.orange, fontFace: HEAD, objectName: `a${i + 2}_rn${i}` });
    T([{ text: h, options: { bold: true, color: "FFFFFF", fontSize: 16, breakLine: true } }, { text: b, options: { color: "C9D6E0", fontSize: 14 } }],
      { x: 7.65, y, w: 5.05, h: 1.05, objectName: `a${i + 2}_rt${i}` });
  });
  T("What it can't check: waiting times, money, coastal cargo, or exact tonnes at a single port.", { x: 0.6, y: 4.3, w: 5.9, h: 0.9, fontSize: 15, color: "C9D6E0", objectName: "a6_cant" });
  src("Sources: IMF PortWatch documentation; report ch. 8; IMF Working Paper 20/57 (14 May 2020).", true);
  S.addNotes("For experts: these four rules are the difference between a gimmick and a validation. The port-boundary point in the IMF paper matters: boundaries are drawn by algorithm, and we suspect some Indian ones miss offshore terminals.");

  // ===== 15 DUMBBELL (dark) =====
  const pw = D.pw.filter((r) => !r[0].startsWith("ALL")).sort((a, b) => b[1] - a[1]);
  slide("DARK", "From space", "So, do the satellites agree with the official numbers?", "For India as a whole, almost exactly. Port by port, often not");
  sec("05  Seen from space", true);
  const dx = 3.4, dw = 5.6, vmin15 = -12, vmax15 = 20, xv = (v) => dx + ((v - vmin15) / (vmax15 - vmin15)) * dw, dy = 2.55;
  T("Yearly growth of international cargo, FY2020-21 to FY2024-25", { x: 0.6, y: 1.9, w: 7, h: 0.3, fontSize: 12, color: "9FB3C2" });
  O(dx + 0.1, 2.32, 0.16, X.seaLt); T("Official", { x: dx + 0.25, y: 2.2, w: 1, h: 0.25, fontSize: 12, color: "C9D6E0" });
  O(dx + 1.3, 2.32, 0.16, X.orange); T("Satellite", { x: dx + 1.45, y: 2.2, w: 1.2, h: 0.25, fontSize: 12, color: "C9D6E0" });
  L(xv(0), dy, 0, 11 * 0.36 + 0.1, { line: { color: "3C5670", width: 1 } });
  T("0%", { x: xv(0) - 0.3, y: dy + 11 * 0.36 + 0.12, w: 0.6, h: 0.25, fontSize: 11, color: "9FB3C2", align: "center" });
  T("+20%", { x: xv(20) - 0.4, y: dy + 11 * 0.36 + 0.12, w: 0.8, h: 0.25, fontSize: 11, color: "9FB3C2", align: "center" });
  T("−12%", { x: xv(-12) - 0.4, y: dy + 11 * 0.36 + 0.12, w: 0.8, h: 0.25, fontSize: 11, color: "9FB3C2", align: "center" });
  pw.forEach(([k, a, b], i) => {
    const y = dy + 0.18 + i * 0.36;
    T(NAME[k], { x: 0.6, y: y - 0.15, w: dx - 0.75, h: 0.3, fontSize: 13, color: "FFFFFF", align: "right", valign: "middle" });
    L(Math.min(xv(a), xv(b)), y, Math.abs(xv(a) - xv(b)), 0, { line: { color: "5E7891", width: 2 }, name: `a1_db${k}` });
    O(xv(a), y, 0.18, X.seaLt, `a1_da${k}`);
    O(xv(b), y, 0.18, X.orange, `a1_dbb${k}`);
  });
  T([{ text: "5.78%", options: { color: X.seaLt } }, { text: " vs ", options: { color: "9FB3C2", fontSize: 18 } }, { text: "5.84%", options: { color: X.orange } }],
    { x: 9.5, y: 1.95, w: 3.4, h: 0.8, fontSize: 30, fontFace: HEAD, objectName: "a2_sys" });
  T("official vs satellite growth, all major ports together", { x: 9.5, y: 2.7, w: 3.25, h: 0.6, fontSize: 14, color: "FFFFFF", objectName: "a2_sysl" });
  T([{ text: "70%", options: { fontSize: 40, color: "FFFFFF", fontFace: HEAD, breakLine: true } }, { text: "of port-years agree on whether cargo rose or fell", options: { fontSize: 14, color: "C9D6E0" } }],
    { x: 9.5, y: 3.6, w: 3.25, h: 1.5, objectName: "a3_dir" });
  note(1, 9.5, 5.3, 3.25, "Biggest gaps: Deendayal, Visakhapatnam, Mormugao. Port boundaries that miss offshore terminals are a suspect, not yet tested.", { dark: true, name: "a4_n1", h: 1.5 });
  src("Sources: IMF PortWatch; MoPSW BPS overseas cargo; output table D2_cargo_growth_agreement. Paradip's growth is coastal, so it can't be tested.", true);
  S.addNotes("Short line = agreement. The national match is remarkable and independently confirms the growth story. Port-level disagreement is a data-quality finding in its own right.");

  // ===== 16 BACKTEST GRID =====
  pres.addSection({ title: "Looking ahead" });
  slide("LIGHT", "Looking ahead", "Why should anyone trust a forecast?", "We made each model 'predict' years it had never seen");
  sec("06  Looking ahead");
  const gx = 1.9, gy = 2.35, cw = 0.4, rh = 0.42;
  T("FY ending", { x: 0.6, y: gy - 0.32, w: 1.25, h: 0.28, fontSize: 10, color: X.slate });
  for (let c = 0; c < 15; c++) T(String(11 + c), { x: gx + c * cw, y: gy - 0.32, w: cw, h: 0.28, fontSize: 10, color: X.slate, align: "center" });
  for (let r = 0; r < 7; r++) {
    const origin = 7 + r; // index of last training year (FY17-18 = index 7)
    T("Start " + "FY" + (17 + r) + "-" + (18 + r), { x: 0.6, y: gy + r * rh + 0.05, w: 1.25, h: 0.3, fontSize: 11, color: X.slate, objectName: `a${r < 1 ? 1 : 2}_gl${r}` });
    for (let c = 0; c < 15; c++) {
      const train = c <= origin, fc = c > origin && c <= origin + 5;
      if (!train && !fc) continue;
      R({ x: gx + c * cw + 0.02, y: gy + r * rh + 0.04, w: cw - 0.04, h: rh - 0.08, fill: { color: train ? X.fog : X.orange }, objectName: `a${r < 1 ? 1 : 2}_g${r}_${c}` });
    }
  }
  T([{ text: "■ ", options: { color: X.fog } }, { text: "years the model learns from     ", options: { color: X.slate } }, { text: "■ ", options: { color: X.orange } }, { text: "years it must predict, then gets scored on", options: { color: X.slate } }],
    { x: 0.6, y: gy + 7 * rh + 0.15, w: 8.2, h: 0.3, fontSize: 12, objectName: "a1_key" });
  // error bars
  const wp = D.wape.filter((r) => r[3] === "h=1-5");
  const MN = { naive: "No change", drift: "Drift", cagr: "Growth rate", linear: "Straight line", holt_damped: "Damped trend" };
  T("Average miss, 1 to 5 years ahead (system total)", { x: 9.0, y: 1.9, w: 3.8, h: 0.3, fontSize: 12, color: X.slate, objectName: "a3_et" });
  ["naive", "drift", "holt_damped", "cagr", "linear"].forEach((m, i) => {
    const v = wp.find((r) => r[1] === m)[2], y = 2.35 + i * 0.5;
    T(MN[m], { x: 9.0, y, w: 1.35, h: 0.35, fontSize: 13, color: X.ink, align: "right", valign: "middle", objectName: `a3_em${i}` });
    R({ x: 10.45, y: y + 0.06, w: v * 0.2, h: 0.24, fill: { color: m === "naive" ? X.fog : X.sea }, objectName: `a3_eb${i}_wipeL` });
    T(v.toFixed(1) + "%", { x: 10.5 + v * 0.2, y, w: 0.7, h: 0.35, fontSize: 13, bold: true, color: X.ink, valign: "middle", objectName: `a3_ev${i}` });
  });
  note(1, 9.0, 5.05, 3.75, "Rule set before results: pick the simplest model within 1 point of the best. Six ports got 'no change', meaning no reliable trend, not no growth.", { name: "a4_n1", h: 1.8 });
  src("Source: output tables E2_model_accuracy_summary, E2_model_selection (rolling-origin backtest, WAPE); report ch. 9.");
  S.addNotes("Weather-app analogy: before trusting it, ask it to 'predict' last week. Each row is one rehearsal; grey years teach the model, orange years test it. All trend models beat 'no change' (5.3–6.0% vs 9.2%). A fixed holdout trained to FY2018-19 agrees (no change 9.1% vs 4.1–5.7%).");

  // ===== 17 FORECAST FAN =====
  const n = yrs.length, fcY = D.fc.map((r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9)), allY = [...yrs, ...fcY];
  const pad = (a, b, c) => [...Array(b).fill(null), ...a, ...Array(c).fill(null)];
  const low = [...Array(n - 1).fill(0), D.major[n - 1], ...D.fc.map((r) => r[2])];
  const band = [...Array(n - 1).fill(0), 0, ...D.fc.map((r) => +(r[3] - r[2]).toFixed(1))];
  slide("LIGHT", "Looking ahead", "What will FY2030 look like?", "About 946 million tonnes by FY2029-30, likely 884 to 1,091");
  sec("06  Looking ahead");
  S.addChart([
    { type: pres.charts.AREA, data: [{ name: "base", labels: allY, values: low }, { name: "80% range", labels: allY, values: band }], options: { barGrouping: "stacked", chartColors: ["FFFFFF", "F9CDB3"] } },
    { type: pres.charts.LINE, data: [{ name: "Actual", labels: allY, values: pad(D.major, 0, 5) }, { name: "Forecast", labels: allY, values: pad([D.major[n - 1], ...D.fc.map((r) => r[1])], n - 1, 0) }], options: { chartColors: [X.ink, X.orange], lineSize: 3.5, lineDataSymbol: "none" } },
  ], { x: 0.45, y: 2.2, w: 8.4, h: 4.75, showLegend: false, valAxisMinVal: 500, valAxisMaxVal: 1100, valAxisMajorUnit: 100, catAxisLabelRotate: -45, displayBlanksAs: "gap", ...axis(), valGridLine: { style: "none" }, objectName: "a1_Fan chart_wipeL" });
  T("Cargo at the 12 major ports, million tonnes. Shaded = 80% range", { x: 0.6, y: 1.85, w: 7, h: 0.3, fontSize: 11, color: X.slate, objectName: "a1_unit" });
  T([{ text: "946", options: { fontSize: 56, color: X.orange, fontFace: HEAD } }, { text: " MT", options: { fontSize: 24, color: X.orange, fontFace: HEAD, breakLine: true } }, { text: "central forecast for FY2029-30, about 2% growth a year", options: { fontSize: 15, color: X.ink } }],
    { x: 9.35, y: 1.95, w: 3.4, h: 1.9, objectName: "a2_stat" });
  note(1, 9.35, 4.0, 3.4, "First real test: FY2025-26 came in at 914.7 MT, 4.9% above the forecast but inside the range.", { name: "a3_n1", h: 1.2 });
  note(2, 9.35, 5.3, 3.4, "If nothing is built, five ports pass 60% use: Mumbai, JNPA, Kolkata, Kamarajar, Paradip.", { name: "a4_n2", h: 1.2 });
  src("Sources: output tables E3_aggregate_cargo_forecast, E5_capacity_adequacy; MoPSW provisional FY2025-26 bulletin. 'If the past continues' extrapolation.");
  S.addNotes("The band matters more than the line. It's a conditional extrapolation with no GDP or policy drivers. Headwind for context: UNCTAD expects zero growth in world seaborne trade in 2026 after 1.9% in 2025. The 2047 model's 981 MT is a different, national model; don't mix them.");

  // ===== 18 PLAN MISS =====
  slide("LIGHT", "Looking ahead", "Haven't we tried forecasting this before?", "A 2008 plan expected 1,595 MT by now. Reality: 855");
  sec("06  Looking ahead");
  const kp = 8.0 / 1595;
  T("2008 plan, for 2025-26", { x: 0.6, y: 2.05, w: 4, h: 0.3, fontSize: 14, color: X.slate, objectName: "a1_pl" });
  R({ x: 0.6, y: 2.45, w: 1595 * kp, h: 0.8, fill: { color: X.fog }, objectName: "a1_pb_wipeL" });
  T("1,595 MT", { x: 0.75, y: 2.55, w: 3, h: 0.6, fontSize: 26, color: X.ink, fontFace: HEAD, valign: "middle", objectName: "a1_pv" });
  T("Actual, FY2024-25", { x: 0.6, y: 3.55, w: 4, h: 0.3, fontSize: 14, color: X.slate, objectName: "a2_al" });
  R({ x: 0.6, y: 3.95, w: 855 * kp, h: 0.8, fill: { color: X.sea }, objectName: "a2_ab_wipeL" });
  T("855 MT", { x: 0.75, y: 4.05, w: 3, h: 0.6, fontSize: 26, color: "FFFFFF", fontFace: HEAD, valign: "middle", objectName: "a2_av" });
  T("Containers: 680 MT planned, 194 MT actual", { x: 0.6, y: 5.05, w: 8, h: 0.4, fontSize: 18, color: X.orange, fontFace: HEAD, objectName: "a3_cont" });
  note(1, 0.6, 5.65, 8.0, "Roughly 64% of the gap is slower national growth and 36% is lost share to other ports (the split depends on assumptions).", { name: "a4_n1", h: 1.0 });
  fact(9.35, 1.95, 3.4, 2.6, "That plan was prepared with the Port of Rotterdam Authority, Europe's largest port, as adviser. Expert advice didn't stop a 46% miss.", "Perspective Plans for Major Ports (c.2008); report ch. 11", { name: "a5_fact", size: 14 });
  T("The lesson: publish ranges, set build triggers, and review every year.", { x: 9.35, y: 4.8, w: 3.4, h: 1.2, fontSize: 18, color: X.ink, fontFace: HEAD, objectName: "a6_lesson" });
  src("Source: Perspective Plans for Major Ports (c.2008); output table F2_perspective_plan_check.");
  S.addNotes("Not a dig at the planners: long-range forecasts miss everywhere. It's why our forecast is a range with triggers. (1,595 − 855) / 1,595 = 46%.");

  // ===== 19 PLAYBOOK =====
  pres.addSection({ title: "So what" });
  slide("LIGHT", "So what", "So what should change, and where?", "Different bottlenecks need different first moves");
  sec("07  So what");
  const hdr = { bold: true, color: X.slate, fontSize: 12, fontFace: BODY, border: [{ type: "none" }, { type: "none" }, { pt: 1.25, color: X.ink }, { type: "none" }] };
  const cell = (t, o = {}) => ({ text: t, options: { fontSize: 14, color: X.ink, fontFace: BODY, valign: "top", border: [{ type: "none" }, { type: "none" }, { pt: 0.75, color: X.rule }, { type: "none" }], margin: [0.08, 0.1, 0.08, 0.05], ...o } });
  const pb = [
    ["Capacity", "Mumbai–JNPA first; then Kolkata, Kamarajar, Paradip", "Trigger-based capacity plan; treat Vadhavan as a separate scenario (REC04)"],
    ["Operations", "Deendayal", "Ship-by-ship diagnostic before new berths (REC02); berth windows and cargo-ready rules (REC03)"],
    ["Cargo demand", "V.O. Chidambaranar, Mormugao", "Use before build: win cargo before adding berths (REC05)"],
    ["Legacy cost", "Mumbai, Kolkata", "Ring-fence pension liabilities (REC06); restructure Kolkata (REC07)"],
    ["Measurement", "All 12", "Publish definitions, a correction log and the private vs port-run split (REC01)"],
  ];
  S.addTable([[{ text: "What binds", options: hdr }, { text: "Where", options: hdr }, { text: "First move", options: hdr }],
    ...pb.map((r) => [cell(r[0], { bold: true, fontFace: HEAD, fontSize: 16, color: X.orange }), cell(r[1]), cell(r[2])])],
  { x: 0.6, y: 1.95, w: 12.1, colW: [2.2, 3.9, 6.0], rowH: [0.4, 0.62, 0.62, 0.62, 0.62, 0.62], objectName: "a1_playbook" });
  fact(0.6, 5.55, 12.1, 1.35, "46% of the world's ship orderbook (by tonnage) can run on alternative fuels, against 5.2% of today's fleet. Ports that offer shore power or green fuels early will matter to those ships (REC11).", "UNCTAD, Review of Maritime Transport 2026, ch. II", { name: "a2_fact", size: 14 });
  src("Source: report ch. 15 (Table 12, 11 recommendations) and ch. 16 (Table 15).");
  S.addNotes("No single national fix, and no composite 'port score' on purpose. Tier 1 moves (REC01, 02, 03, 05, 06) are low-cost and doable in 0–2 years. The fleet fact is a forward-looking reason to start green-port pilots now.");

  // ===== 20 EVIDENCE BOUNDARY =====
  slide("LIGHT", "So what", "What would change these conclusions?", "Where the evidence stops, and the data that would settle it");
  sec("07  So what");
  const eb = [
    ["Why did Deendayal slow down?", "Not capacity; most waiting is booked to the non-port account", "Ship-by-ship call records (REC02)"],
    ["Why are other ports winning share?", "Not tested in this study", "Shipper route choices, tariffs and hinterland costs"],
    ["Do private terminals perform better?", "At JNPA, 30,000–42,000 vs 20,500 tonnes per ship-berth-day (2010-15, CAG); one port, no causal test", "Terminal-level data across ports"],
    ["Which port is most efficient overall?", "No single score: private terminals' staff and costs aren't published", "Terminal cost and staff disclosure, then efficiency (DEA) scoring"],
    ["Why do satellites disagree at some ports?", "Boundary effects suspected, not checked", "Audit PortWatch boundaries at Vadinar and Gangavaram"],
  ];
  S.addTable([[{ text: "Open question", options: hdr }, { text: "What we know", options: hdr }, { text: "What would settle it", options: hdr }],
    ...eb.map((r) => [cell(r[0], { bold: true }), cell(r[1], { color: X.slate }), cell(r[2], { color: X.sea, bold: true })])],
  { x: 0.6, y: 1.95, w: 12.1, colW: [3.6, 4.9, 3.6], rowH: [0.4, 0.8, 0.8, 0.8, 0.8, 0.8], objectName: "a1_evidence" });
  src("Sources: report ch. 7 and 17; CAG performance audit (2015) on JNPA terminals.");
  S.addNotes("Professional framing of limits: each one paired with the specific data that would close it. All relationships in this study are associations across 12 ports, and the forecasts mean 'if the past continues'.");

  // ===== 21 CLOSE (dark) =====
  pres.addSection({ title: "Close" });
  slide("DARK", "Close", "If you remember one thing", "Growth is not the same as competitiveness");
  const take = [["For everyone", "India's major ports carry 50% more cargo and run leaner, but other ports grew faster and ships stopped getting quicker after 2019."],
    ["For port managers", "Profit came from cost control, not volume. The next gains are port by port: Deendayal's waits, Mumbai's pensions, Mumbai–JNPA's space."],
    ["For analysts", "Check the ruler before the trend, remove inflation, test forecasts on the past, and use satellites for growth rather than tonnes."]];
  take.forEach(([h, b], i) => {
    const x = 0.6 + i * 4.1;
    L(x, 2.9, 3.7, 0, { line: { color: X.orange, width: 2 }, name: `a${i + 1}_tr${i}` });
    T([{ text: h, options: { bold: true, color: X.orange, fontSize: 15, breakLine: true } }, { text: b, options: { color: "FFFFFF", fontSize: 17 } }],
      { x, y: 3.1, w: 3.7, h: 2.6, paraSpaceAfter: 6, objectName: `a${i + 1}_tk${i}` });
  });
  T("The full research report has every source, table and calculation: 90 pages, 22 tables, 24 exhibits.", { x: 0.6, y: 6.2, w: 12, h: 0.4, fontSize: 14, color: "9FB3C2" });
  S.addNotes("End on the three audiences, then take questions. If asked about authorship: the research questions, scope and method rules are mine; code was written with an AI assistant at my request and reviewed step by step.");

  // ===== 22 SOURCES =====
  slide("LIGHT", "Close", "Where does every number come from?", "Sources");
  const refs = [
    "MoPSW, Basic Port Statistics of India, FY2010-11 to FY2024-25 (cargo, turnaround, capacity, finance tables)",
    "Port authority annual accounts, incl. Mumbai Port Authority FY2024-25",
    "IMF PortWatch, daily port calls and trade estimates, 2019 onward",
    "World Bank, World Development Indicators: GDP deflator",
    "Cerdeiro, Komaromi, Liu and Saeed (2020), World Seaborne Trade in Real Time, IMF Working Paper 20/57",
    "World Bank (2024), The Container Port Performance Index 2023; PIB release on CPPI 2023",
    "PIB (11 Feb 2025), Logistics Performance Index: World Bank LPI 2023 turnaround comparison",
    "OECD (2026), note on container-ship turnaround and port dwell metrics",
    "Syama Prasad Mookerjee Port, Kolkata: Brief History",
    "MoPSW, Maritime Amrit Kaal Vision 2047",
    "Perspective Plans for Major Ports (c.2008), Port of Rotterdam Authority as adviser",
    "UNCTAD (2026), Review of Maritime Transport 2026",
    "CAG (2015), performance audit of JNPA container terminals",
    "MoPSW provisional cargo bulletin, March 2026 (FY2025-26 check)",
  ];
  T(refs.slice(0, 7).map((r, i) => ({ text: r, options: { bullet: { type: "number" }, breakLine: i < 6 } })), { x: 0.6, y: 1.95, w: 5.9, h: 4.9, fontSize: 13, color: X.ink, paraSpaceAfter: 8 });
  T(refs.slice(7).map((r, i) => ({ text: r, options: { bullet: { type: "number", numberStartAt: 8 }, breakLine: i < 6 } })), { x: 6.8, y: 1.95, w: 5.9, h: 4.9, fontSize: 13, color: X.ink, paraSpaceAfter: 8 });
  S.addNotes("Full reference list with URLs is in the research report.");

  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
