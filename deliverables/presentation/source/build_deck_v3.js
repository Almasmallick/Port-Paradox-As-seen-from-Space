// Port Paradox deck v3, built with presentation-architect's kit.js (Pro tier, SCQA engine, hybrid mode).
// Run: NODE_PATH=E:/tools/deck-node/node_modules node build_deck_v3.js <data.json> <out.pptx> <repoRoot> <kit.js>
// Shapes named a<step>_<name>[_wipeL|_after] get click builds in a later PowerPoint pass (animate.ps1).
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");
const [, , DATA, OUT, ROOT, KIT] = process.argv;
const kit = require(KIT);
const D = JSON.parse(fs.readFileSync(DATA, "utf8"));

// Pro custom tokens: white page, harbour-night ink, one signal-orange accent, sea as the second category.
const d = kit.createDeck({ title: "The Port Paradox, Seen from Space", author: "Almas Mallick", theme: {
  bg: "FFFFFF", ink: "13202E", muted: "5C6975", faint: "E3E8EC", accent: "D9480F", accent2: "1F7A8C", onAccent: "FFFFFF",
  head: "Arial", body: "Arial", headBold: false, kickerCase: "sentence" } });
const { pres, T, grid, M } = d;
const NIGHT = "0B1B2B", SEA = T.accent2, SEALT = "8FC3CC", GREY = "C5CDD3", RED = "B42318", PALE = "9FB3C2";
const FS = { body: 18, label: 15, small: 13 };
const NAME = { DPA: "Deendayal", MbPA: "Mumbai", JNPA: "JNPA", MoPA: "Mormugao", NMPA: "New Mangalore", CoPA: "Cochin", VOCPA: "V.O. Chidambaranar", ChPA: "Chennai", KPL: "Kamarajar", VPA: "Visakhapatnam", PPA: "Paradip", SMP: "Kolkata", MBPA_JNPA: "Mumbai + JNPA" };
const BPS = "Source: MoPSW, Basic Port Statistics of India, FY2010-11 to FY2024-25; author's analysis";
const yrs = D.years.map((y) => "FY" + y);

// ---------- small helpers (named shapes so they can be animated) ----------
let S;
const fg = () => (S._dark ? "FFFFFF" : T.ink);
const T_ = (text, o) => S.addText(text, { margin: 0, fontFace: T.body, valign: "top", color: fg(), isTextBox: true, ...o });
const box = (o) => S.addShape(pres.shapes.RECTANGLE, { line: { type: "none" }, ...o });
const dot = (x, y, dd, color, name) => S.addShape(pres.shapes.OVAL, { x: x - dd / 2, y: y - dd / 2, w: dd, h: dd, fill: { color }, line: { type: "none" }, objectName: name });
const seg = (x1, y1, x2, y2, line, name) => S.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001, flipV: x1 !== x2 && y1 !== y2 && (x2 > x1) !== (y2 > y1), line, objectName: name });
function slide(o = {}) { S = d.slide(o); if (!o.noNum) d.pageNumber(S); return S; }
function head(kicker, title) { if (kicker) d.kicker(S, kicker); d.title(S, title, { withKicker: !!kicker }); }
// annotation in the presenter's voice; numbered marker ties it to a spot on the exhibit
function note(n, x, y, w, h, text, name) {
  S.addShape(pres.shapes.OVAL, { x, y: y + 0.02, w: 0.34, h: 0.34, fill: { color: S._dark ? NIGHT : "FFFFFF" }, line: { color: T.accent, width: 1.5 }, objectName: name + "_m" });
  T_(String(n), { x, y: y + 0.02, w: 0.34, h: 0.34, fontSize: 12, bold: true, color: T.accent, align: "center", valign: "middle", objectName: name + "_n" });
  T_(text, { x: x + 0.5, y, w: w - 0.5, h, fontSize: FS.label, color: S._dark ? "D5E0E8" : T.ink, objectName: name });
}
// sourced "worth knowing" fact: a recurring dark panel, never more than one per slide
function fact(x, y, w, h, text, cite, name = "fact", size = FS.label) {
  box({ x, y, w, h, fill: { color: S._dark ? "16304A" : NIGHT }, objectName: name + "_bg" });
  T_([{ text: "Worth knowing", options: { bold: true, color: "F08C4E", fontSize: 13, breakLine: true } },
    { text, options: { color: "FFFFFF", fontSize: size, breakLine: true } },
    { text: cite, options: { color: PALE, fontSize: 11 } }], { x: x + 0.25, y: y + 0.2, w: w - 0.5, h: h - 0.3, paraSpaceAfter: 6, objectName: name + "_tx" });
}
function big(x, y, w, value, label, color = T.accent, size = 60, name = "big") {
  T_(value, { x, y, w, h: 1.05, fontFace: T.head, fontSize: size, bold: true, color, objectName: name + "_v" });
  T_(label, { x, y: y + 1.05, w, h: 0.95, fontSize: FS.label, color: S._dark ? "D5E0E8" : T.ink, objectName: name + "_l" });
}
const chartBase = (extra = {}) => d.chartOpts({ catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, catAxisLineShow: false, valAxisLineShow: false, ...extra });

// ---------- signature motif: the two-coast route map, focus ports lit ----------
const MAP = { west: [["DPA", 0.0], ["MbPA", 0.19], ["JNPA", 0.36], ["MoPA", 0.54], ["NMPA", 0.69], ["CoPA", 0.84]], east: [["SMP", 0.0], ["PPA", 0.2], ["VPA", 0.41], ["KPL", 0.6], ["ChPA", 0.77]] };
function coastMap(bx, by, bw, bh, focus, o = {}) {
  const c = D.cargo25, maxD = o.maxD || 0.62, dia = (k) => maxD * Math.sqrt(c[k] / 150.4);
  const wx = bx + bw * 0.22, ex = bx + bw * 0.78, ty = by + 0.25, sy = by + bh - 0.2;
  const rail = { color: o.dark ? "2A4560" : "DCE2E7", width: 5 };
  seg(wx, ty, wx, sy, rail); seg(wx, sy, ex, sy, rail); seg(ex, ty, ex, sy, rail);
  const lit = (k) => focus === "all" || focus.includes(k);
  const draw = (k, x, y, side) => {
    dot(x, y, dia(k), lit(k) ? T.accent : (o.dark ? "3D5873" : GREY), (o.name || "map") + k);
    if (o.labels === "all" || (o.labels !== "none" && lit(k))) {
      const lab = o.values ? `${NAME[k]}  ${c[k].toFixed(0)}` : NAME[k];
      T_(lab, { x: side === "w" ? x - 2.85 : x + 0.45, y: y - 0.17, w: 2.4, h: 0.34, fontSize: o.fs || 14, align: side === "w" ? "right" : "left", valign: "middle", bold: lit(k) && focus !== "all", color: o.dark ? "FFFFFF" : T.ink, objectName: (o.name || "map") + "l" + k });
    }
  };
  MAP.west.forEach(([k, f]) => draw(k, wx, ty + f * (sy - ty), "w"));
  MAP.east.forEach(([k, f]) => draw(k, ex, ty + f * (sy - ty), "e"));
  const vx = (wx + ex) / 2;
  dot(vx, sy, dia("VOCPA"), lit("VOCPA") ? T.accent : (o.dark ? "3D5873" : GREY), (o.name || "map") + "VOCPA");
  if (o.labels === "all" || (o.labels !== "none" && lit("VOCPA"))) T_(o.values ? `V.O. Chidambaranar  ${c.VOCPA.toFixed(0)}` : "V.O. Chidambaranar", { x: vx - 1.5, y: sy + 0.3, w: 3, h: 0.3, fontSize: o.fs || 14, align: "center", color: o.dark ? "FFFFFF" : T.ink, objectName: (o.name || "map") + "lVOCPA" });
}
// section opener: big index numeral + the question + the map with this section's ports lit
function section(n, q, focus, sub, dark = false) {
  slide({ dark });
  T_(String(n).padStart(2, "0"), { x: M, y: 1.0, w: 3, h: 2.0, fontFace: T.head, fontSize: 130, color: T.accent });
  T_(q, { x: M, y: 3.25, w: 6.2, h: 2.0, fontFace: T.head, fontSize: 36 });
  if (sub) T_(sub, { x: M, y: 5.4, w: 6.0, h: 0.9, fontSize: FS.body, color: dark ? PALE : T.muted });
  coastMap(7.0, 1.0, 4.6, 5.4, focus, { dark, labels: "focus", name: "a1_map" });
  return S;
}

(async () => {
  // ===== 1 COVER (dark) =====
  slide({ dark: true, bg: NIGHT, noNum: true });
  const crop = await sharp(path.join(ROOT, "deliverables/report/assets/cover_ports.png")).extract({ left: 360, top: 560, width: 1250, height: 1393 }).png().toBuffer();
  S.addImage({ data: "image/png;base64," + crop.toString("base64"), x: 6.6, y: 0, w: 6.733, h: 7.5, altText: "India's 12 major ports as points of light on a dark map", objectName: "a1_lights" });
  T_("India's major ports moved 50% more cargo in 15 years.", { x: M, y: 1.45, w: 5.8, h: 0.8, fontFace: T.head, fontSize: 24, color: "F08C4E" });
  T_("They did not become 50% more competitive.", { x: M, y: 2.35, w: 5.8, h: 1.6, fontFace: T.head, fontSize: 40, color: "FFFFFF" });
  T_("The Port Paradox, Seen from Space: what 15 years of official statistics, port accounts and satellite ship-tracking say", { x: M, y: 4.3, w: 5.6, h: 1.2, fontSize: FS.body, color: "C9D6E0" });
  T_("Almas Mallick   |   FY2010-11 to FY2024-25", { x: M, y: 6.55, w: 5.9, h: 0.35, fontSize: 13, color: "6F8AA3" });
  d.notes(S, { timing: "0:40", say: "Open with the first line, pause, then the second. The rest of the talk earns that second sentence. The lights on the right are the 12 ports, drawn from the project's own coordinates.",
    expert: "Scope: 12 major port authorities only; non-major ports enter only through market share. 'Competitive' is judged on share, speed and finances, not on a composite score." });

  // ===== 2 SITUATION: the map =====
  slide(); head("The situation", "Twelve ports moved 855 million tonnes last year, half as much again as in FY2010-11");
  coastMap(1.6, 1.95, 6.4, 4.4, ["DPA", "PPA"], { labels: "all", values: true, name: "a1_cast", maxD: 0.7, fs: 14 });
  T_("Million tonnes handled, FY2024-25. Circle area is to scale.", { x: 3.3, y: 4.6, w: 3.0, h: 0.6, fontSize: 13, color: T.muted, align: "center" });
  big(grid(9, 4).x, 2.0, grid(9, 4).w, "57%", "of all the growth since FY2010-11 came from two bulk ports, Paradip (+94 MT) and Deendayal (+68 MT)", T.accent, 60, "a2_b");
  fact(grid(9, 4).x, 4.45, grid(9, 4).w, 2.35, "Kolkata is the only river port among the major ports, 232 km upstream from the sea pilot station.", "Syama Prasad Mookerjee Port, Kolkata: Brief History", "a3_fact", 14);
  d.source(S, BPS + "; output table A1_growth_contribution.");
  d.notes(S, { timing: "1:00", say: "Read the map like a metro line: down the west coast, round the tip, up the east. The two orange circles carry a third of today's cargo and more than half of all the growth.",
    expert: "So a 'system average' mostly describes two bulk ports. Paradip's growth is largely coastal coal, which matters later: satellites can't see coastal trips. Add Kamarajar (+37 MT) and three ports explain 70% of growth; Mormugao fell 32 MT." });

  // ===== 3 COMPLICATION: share =====
  slide(); head("The complication", "Yet India's other ports grew twice as fast, so the major ports lost a sixth of their share");
  S.addChart(pres.charts.BAR, [{ name: "12 major ports", labels: yrs, values: D.major }, { name: "Other ports", labels: yrs, values: D.nonmajor }],
    { x: grid(1, 8).x - 0.1, y: 2.05, w: grid(1, 8).w + 0.1, h: 4.75, barGrouping: "stacked", barGapWidthPct: 40, ...chartBase({ chartColors: [SEA, GREY], showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: T.body, valAxisMaxVal: 1800, valAxisMajorUnit: 300, catAxisLabelRotate: -45 }), objectName: "a1_share_wipeL" });
  T_("Cargo handled at all Indian ports, million tonnes", { x: M, y: 1.95, w: 6, h: 0.3, fontSize: 13, color: T.muted });
  big(grid(9, 4).x, 2.0, grid(9, 4).w, "64% → 54%", "major ports' share of all cargo handled in India, FY2010-11 to FY2024-25", RED, 44, "a2_b");
  note(1, grid(9, 4).x, 3.75, grid(9, 4).w, 1.3, "Other ports grew 6.3% a year against 2.9%, and took 60% of the national increase.", "a3_n1");
  note(2, grid(9, 4).x, 5.15, grid(9, 4).w, 1.55, "In containers, the high-value trade, the major-port share fell faster: 82.8% to 55.0% (FY2012-13 to FY2024-25).", "a4_n2");
  d.source(S, BPS + ". Share = major-port cargo ÷ all-India cargo.");
  d.notes(S, { timing: "1:00", say: "Grey is everyone else, mostly state and private ports. Growth is not the same as winning.",
    expert: "Why non-major ports win share was not tested here; don't attribute it to tariffs or private efficiency without route-choice data. 64.4% to 53.5% is a 17% relative fall in share." });

  // ===== 4 QUESTION (statement, dark) =====
  slide({ dark: true, bg: NIGHT });
  d.statement(S, "So did the growth make the major ports faster and financially stronger? And can satellites check the official story?", { sub: "Four tests, one rule: check how a number is measured before trusting its trend." });
  d.notes(S, { timing: "0:30", say: "This is the question the rest of the talk answers. Pause on it.", expert: "This is the report's central research question, unchanged since the scope document." });

  // ===== 5 METHOD =====
  slide(); head("How it was tested", "Three independent sources were merged into one table of 180 port-years");
  const srcs = [["Government statistics", "MoPSW Basic Port Statistics"], ["Port accounts", "Income and costs at FY2024-25 prices"], ["Satellite ship-tracking", "IMF PortWatch, FY2020-21 onward"]];
  srcs.forEach((r, i) => {
    const y = 2.05 + i * 1.55;
    box({ x: M, y, w: 3.3, h: 1.2, fill: { color: "F1F4F6" }, objectName: `a1_s${i}` });
    T_([{ text: r[0], options: { bold: true, fontSize: 17, breakLine: true } }, { text: r[1], options: { fontSize: 13, color: T.muted } }], { x: M + 0.2, y: y + 0.2, w: 2.9, h: 0.9, objectName: `a1_st${i}` });
    seg(M + 3.4, y + 0.6, M + 4.05, y + 0.6, { color: T.muted, width: 1.25, endArrowType: "triangle" }, `a2_ar${i}`);
  });
  box({ x: M + 4.15, y: 2.05, w: 2.1, h: 4.3, fill: { color: NIGHT }, objectName: "a2_panel" });
  T_([{ text: "180", options: { fontSize: 48, fontFace: T.head, color: "FFFFFF", breakLine: true } }, { text: "port-years", options: { fontSize: 16, color: "C9D6E0", breakLine: true } }, { text: "12 ports × 15 years", options: { fontSize: 14, color: PALE } }],
    { x: M + 4.35, y: 2.35, w: 1.8, h: 3.8, objectName: "a2_pt" });
  seg(M + 6.35, 4.2, M + 6.95, 4.2, { color: T.muted, width: 1.25, endArrowType: "triangle" }, "a3_ar");
  ["Did cargo grow?", "Did ships get faster?", "Did finances improve?", "Do satellites agree?"].forEach((q, i) => T_([{ text: String(i + 1).padStart(2, "0") + "   ", options: { color: T.accent, bold: true } }, { text: q }], { x: M + 7.1, y: 2.15 + i * 1.0, w: 4.9, h: 0.6, fontSize: FS.body, objectName: `a3_q${i}` }));
  T_("It started with one observation at Visakhapatnam Port: revenue grew about 13%, but costs grew faster.", { x: M + 7.1, y: 6.15, w: 5.0, h: 0.7, fontSize: 14, color: T.muted, objectName: "a4_spark" });
  d.source(S, "Source: report ch. 1 to 3. Money is deflated with the World Bank GDP deflator (FY2024-25 prices).");
  d.notes(S, { timing: "1:00", say: "Three sources that don't depend on each other. If a growing port can get weaker, cargo growth alone says little.",
    expert: "Worth knowing: the same Visakhapatnam Port ranked 19th of the world's container ports in the World Bank's CPPI 2023, up from 115th in 2022 (World Bank, June 2024; PIB). One good efficiency score is not the whole picture. Every join was row-count checked; Kolkata = KDS + HDC; Mumbai and JNPA share one satellite area." });

  // ===== 6 SECTION 01 =====
  section(1, "Are ships getting through the ports faster?", ["DPA"], "Speed is turnaround time: hours from a ship's arrival to its departure.");
  d.notes(S, { timing: "0:15", say: "Section one: speed. Deendayal is lit because it is the outlier.", expert: "Turnaround includes waiting for a berth (pre-berthing detention)." });

  // ===== 7 TRT =====
  const trt = (p) => yrs.map((y) => (D.trt[y.replace("FY", "FY20")][0] === p ? D.trt[y.replace("FY", "FY20")][1] : null));
  slide(); head("Speed", "Ship turnaround halved in eight years, then stopped improving");
  const cx = grid(1, 8).x - 0.1, cy = 2.1, cw = grid(1, 8).w + 0.1, ch = 4.7, lay = { x: 0.08, y: 0.06, w: 0.9, h: 0.76 };
  S.addChart(pres.charts.LINE, [{ name: "Old method", labels: yrs, values: trt("old") }, { name: "New method", labels: yrs, values: trt("revised") }],
    { x: cx, y: cy, w: cw, h: ch, layout: lay, displayBlanksAs: "gap", lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7, ...chartBase({ chartColors: [GREY, T.accent], valAxisMinVal: 0, valAxisMaxVal: 140, valAxisMajorUnit: 20, catAxisLabelRotate: -45 }), objectName: "a1_trt_wipeL" });
  T_("Average hours a ship spends at the port, 12 major ports", { x: M, y: 1.95, w: 6, h: 0.3, fontSize: 13, color: T.muted });
  const px = cx + lay.x * cw, pw = lay.w * cw, py = cy + lay.y * ch, ph = lay.h * ch, bx = px + (9 / 15) * pw;
  seg(bx, py, bx, py + ph, { color: T.ink, width: 1.25, dashType: "dash" }, "a2_break");
  T_("Method changed here", { x: bx + 0.08, y: py + 0.02, w: 2.3, h: 0.3, fontSize: 13, bold: true, objectName: "a2_breakl" });
  T_("127 h", { x: px + 0.4, y: py + ph * (1 - 127 / 140) - 0.25, w: 0.9, h: 0.3, fontSize: 14, bold: true, color: T.muted, objectName: "a1_l1" });
  T_("59 h", { x: px + pw - 0.6, y: py + ph * (1 - 59 / 140) - 0.45, w: 0.8, h: 0.3, fontSize: 14, bold: true, color: T.accent, objectName: "a1_l2" });
  big(grid(9, 4).x, 2.0, grid(9, 4).w, "127 → 66 h", "old method, FY2010-11 to FY2018-19: halved", SEA, 40, "a3_b1");
  big(grid(9, 4).x, 3.65, grid(9, 4).w, "51 → 59 h", "new method, FY2019-20 to FY2024-25: slightly worse", T.accent, 40, "a3_b2");
  note(1, grid(9, 4).x, 5.45, grid(9, 4).w, 1.3, "The drop from 66 to 51 hours is a change of ruler, not progress. The two lines are never joined.", "a4_n1");
  d.source(S, BPS + "; output table A2_TRT_trends.");
  d.notes(S, { timing: "1:15", say: "Think of a bus stop: turnaround is how long the bus sits there. It halved, a real achievement. Then the measuring method changed, and on the new ruler it has crept up.",
    expert: "Any '127 to 59 hours' claim mixes two definitions. The national stall hides Deendayal: 61 to 126 hours on the new method. With six annual points, recent trends are weak evidence." });

  // ===== 8 RULERS =====
  slide(); head("Faster than Singapore?", "The World Bank says 0.9 days, the ministry says 2: they measure different things");
  T_([{ text: "0.9", options: { fontSize: 64, fontFace: T.head, color: SEA } }, { text: " days", options: { fontSize: 22, fontFace: T.head, color: SEA } }], { x: M, y: 2.0, w: 4, h: 1.1, objectName: "a1_wb" });
  T_("World Bank LPI 2023: ahead of Singapore (1.0) and the USA (1.5).", { x: M, y: 3.1, w: 5.6, h: 0.8, fontSize: FS.label, objectName: "a1_wbl" });
  T_([{ text: "2.0", options: { fontSize: 64, fontFace: T.head, color: T.accent } }, { text: " days", options: { fontSize: 22, fontFace: T.head, color: T.accent } }], { x: grid(7, 6).x, y: 2.0, w: 4, h: 1.1, objectName: "a2_mo" });
  T_("Ministry statistics, 12 major ports, FY2022-23 (49 hours).", { x: grid(7, 6).x, y: 3.1, w: 5.6, h: 0.8, fontSize: FS.label, objectName: "a2_mol" });
  const tx = M, tw = 12.13, wf = 0.42, ty = 4.55;
  T_("A ship's stay (illustrative)", { x: tx, y: 4.15, w: 6, h: 0.3, fontSize: 13, bold: true, color: T.muted, objectName: "a3_tl" });
  box({ x: tx, y: ty, w: tw * wf, h: 0.5, fill: { color: GREY }, objectName: "a3_w_wipeL" });
  box({ x: tx + tw * wf, y: ty, w: tw * (1 - wf), h: 0.5, fill: { color: SEALT }, objectName: "a3_b_wipeL" });
  T_("Waiting at anchor for a berth", { x: tx + 0.15, y: ty + 0.1, w: 4.5, h: 0.3, fontSize: 14, objectName: "a3_wl" });
  T_("At the berth, loading and unloading", { x: tx + tw * wf + 0.15, y: ty + 0.1, w: 5, h: 0.3, fontSize: 14, objectName: "a3_bl" });
  seg(tx + tw * wf, ty + 0.75, tx + tw, ty + 0.75, { color: SEA, width: 2.5, beginArrowType: "oval", endArrowType: "oval" }, "a4_r1");
  T_("World Bank: container ships only, time at anchor left out", { x: tx + tw * wf, y: ty + 0.85, w: tw * (1 - wf), h: 0.3, fontSize: 14, bold: true, color: SEA, objectName: "a4_r1l" });
  seg(tx, ty + 1.35, tx + tw, ty + 1.35, { color: T.accent, width: 2.5, beginArrowType: "oval", endArrowType: "oval" }, "a5_r2");
  T_("Ministry: every ship, arrival to departure, waiting included", { x: tx, y: ty + 1.45, w: tw, h: 0.3, fontSize: 14, bold: true, color: T.accent, objectName: "a5_r2l" });
  d.source(S, "Sources: PIB, 11 Feb 2025 (World Bank LPI 2023); OECD (2026) on the container-ship turnaround metric; MoPSW BPS FY2022-23.");
  d.notes(S, { timing: "1:15", say: "Same country, two respectable numbers, more than twice apart. Neither is wrong. They measure different ships and different parts of the stay.",
    expert: "LPI 2023 moved from surveys to tracking data; its turnaround is a container-ship metric that excludes anchorage. BPS averages all ships, including slower bulk carriers, and counts pre-berthing waiting. Comparing them is the definition-break problem at international scale." });

  // ===== 9 SECTION 02 =====
  section(2, "Did growth make the ports financially stronger?", ["MbPA", "DPA"], "Money is shown in FY2024-25 rupees, so inflation doesn't flatter the trend.");
  d.notes(S, { timing: "0:15", say: "Section two: money. Mumbai and Deendayal are lit; each has a twist.", expert: "Deflator: World Bank WDI GDP deflator, an economy-wide index, not a port-cost index." });

  // ===== 10 MONEY =====
  const opex = D.rev_real.map((r, i) => Math.round((r * D.opratio_calc[i]) / 100));
  slide(); head("The paradox", "Ports earn the same per tonne as in FY2010-11 but spend a third less to earn it");
  const lay2 = { x: 0.08, y: 0.06, w: 0.8, h: 0.76 }, cx2 = grid(1, 8).x - 0.1, cw2 = grid(1, 8).w + 0.1, cy2 = 2.1, ch2 = 4.7;
  S.addChart(pres.charts.LINE, [{ name: "Income per tonne", labels: yrs, values: D.rev_real }, { name: "Operating cost per tonne", labels: yrs, values: opex }],
    { x: cx2, y: cy2, w: cw2, h: ch2, layout: lay2, lineSize: 3.5, lineDataSymbol: "none", ...chartBase({ chartColors: [SEA, T.accent], valAxisMinVal: 0, valAxisMaxVal: 300, valAxisMajorUnit: 50, catAxisLabelRotate: -45 }), objectName: "a1_money_wipeL" });
  T_("Rupees per tonne at FY2024-25 prices, 12 major ports", { x: M, y: 1.95, w: 6, h: 0.3, fontSize: 13, color: T.muted });
  const px2 = cx2 + lay2.x * cw2, pw2 = lay2.w * cw2, py2 = cy2 + lay2.y * ch2, ph2 = lay2.h * ch2, yv = (v) => py2 + ph2 * (1 - v / 300);
  T_("Income ₹248", { x: px2 + pw2 + 0.05, y: yv(248) - 0.16, w: 1.4, h: 0.32, fontSize: 14, bold: true, color: SEA, objectName: "a1_li" });
  T_("Cost ₹105", { x: px2 + pw2 + 0.05, y: yv(105) - 0.16, w: 1.4, h: 0.32, fontSize: 14, bold: true, color: T.accent, objectName: "a1_lc" });
  big(grid(9, 4).x + 0.3, 2.0, grid(9, 4).w - 0.3, "66 → 43", "paise spent to earn each ₹1 (operating ratio, 2-year averages, FY2010-12 to FY2023-25)", T.ink, 52, "a2_b");
  note(1, grid(9, 4).x + 0.3, 4.25, grid(9, 4).w - 0.3, 1.3, "Before removing inflation, income per tonne looks like it nearly doubled: ₹133 → ₹248.", "a3_n1");
  note(2, grid(9, 4).x + 0.3, 5.55, grid(9, 4).w - 0.3, 1.25, "Faster-growing ports did not improve more (ρ = −0.19, 12 ports). Profit didn't need growth.", "a4_n2");
  d.source(S, "Sources: BPS finance tables; World Bank GDP deflator. Cost line = income per tonne × operating ratio (calculated).");
  d.notes(S, { timing: "1:30", say: "This is the paradox itself. The price after inflation is flat. The cost of earning it fell by a third. So the ports got richer by getting leaner, not by growing.",
    expert: "Spearman ρ between operating-ratio change and cargo growth = −0.19 (p ≈ 0.56): no relationship. Real opex per tonne fell 34%. Caveats: printed and calculated ratios differ by more than 1 point in 22 port-years; the report uses calculated ratios." });

  // ===== 11 MUMBAI =====
  slide(); head("Below the line", "Mumbai's port makes money; its pension bill turns that into a ₹1,032 crore loss");
  const steps = [["Operating surplus", 1359, "p"], ["Other income", 370, "p"], ["Pension fund", -2177, "n"], ["Gratuity fund", -317, "n"], ["Other charges", -268, "n"], ["Final result", -1032, "r"]];
  const top = 2.45, hgt = 3.55, vmax = 1729, vmin = -1032, kk = hgt / (vmax - vmin), y0 = top + vmax * kk;
  seg(M, y0, M + 8.0, y0, { color: T.muted, width: 1 });
  T_("₹ crore, FY2024-25", { x: M, y: 1.95, w: 3, h: 0.3, fontSize: 13, color: T.muted });
  let run = 0;
  steps.forEach(([lab, v, t], i) => {
    const x = M + 0.15 + i * 1.33, w = 1.0;
    let a, b; if (t === "r") { a = 0; b = v; } else { a = run; b = run + v; run = b; }
    const yT = y0 - Math.max(a, b) * kk, h = Math.abs(b - a) * kk;
    box({ x, y: yT, w, h, fill: { color: t === "p" ? SEA : t === "n" ? T.accent : RED }, objectName: `a1_wf${i}_after` });
    T_((v > 0 ? "+" : "−") + Math.abs(v).toLocaleString("en-IN"), { x: x - 0.2, y: v > 0 ? yT - 0.35 : yT + h + 0.05, w: w + 0.4, h: 0.3, fontSize: 15, bold: true, align: "center", objectName: `a1_wv${i}` });
    T_(lab, { x: x - 0.15, y: 6.35, w: w + 0.3, h: 0.5, fontSize: 13, align: "center", color: T.muted, objectName: `a1_wl${i}` });
  });
  big(grid(9, 4).x + 0.3, 2.0, grid(9, 4).w - 0.3, "1.83×", "pension and gratuity charges compared with the operating surplus (FY2024-25)", T.accent, 60, "a2_b");
  note(1, grid(9, 4).x + 0.3, 4.2, grid(9, 4).w - 0.3, 1.25, "One year only: the multiple was 1.36× the year before. The auditor also flags pension under-provisioning.", "a3_n1");
  note(2, grid(9, 4).x + 0.3, 5.55, grid(9, 4).w - 0.3, 1.2, "Running the port better can't fix a legacy bill. Ring-fence it (REC06).", "a3_n2");
  d.source(S, "Source: Mumbai Port Authority annual accounts FY2024-25 (P&L, Schedule XII); output table F2_mumbai_fy2025_bridge.");
  d.notes(S, { timing: "1:00", say: "Read it like a bank statement: money in from running the port, then pension and gratuity payments take it below zero. 1,359 + 370 − 2,177 − 317 − 268 = −1,032 crore.",
    expert: "Operating efficiency doesn't reach the balance sheet while retirement liabilities sit inside the authority. The FY2023-24 profit after tax was positive only because of a ₹460 crore deferred-tax credit." });

  // ===== 12 DEENDAYAL =====
  slide(); head("The outlier", "Deendayal's accounts improved while its ships waited twice as long");
  const dT = D.dpa_trt, dR = D.dpa_ratio, lab = (r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9);
  T_([{ text: "Ship turnaround: 61 → 126 hours", options: { bold: true, color: T.accent, breakLine: true } }, { text: "FY2019-20 to FY2024-25, new method", options: { color: T.muted, fontSize: 13 } }], { x: M, y: 1.95, w: 5.8, h: 0.65, fontSize: 17 });
  S.addChart(pres.charts.LINE, [{ name: "Turnaround", labels: dT.map(lab), values: dT.map((r) => r[1]) }],
    { x: M - 0.1, y: 2.6, w: 5.9, h: 2.75, lineSize: 3.5, lineDataSymbol: "circle", lineDataSymbolSize: 7, ...chartBase({ chartColors: [T.accent], showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0", valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 150 }), objectName: "a1_dT_wipeL" });
  T_([{ text: "Cost to earn ₹1: 79 → 38 paise", options: { bold: true, color: SEA, breakLine: true } }, { text: "2-year averages, FY2010-12 to FY2023-25 (lower is better)", options: { color: T.muted, fontSize: 13 } }], { x: grid(7, 6).x, y: 1.95, w: 5.8, h: 0.65, fontSize: 17, objectName: "a2_rl" });
  S.addChart(pres.charts.LINE, [{ name: "Operating ratio", labels: dR.map(lab), values: dR.map((r) => r[1]) }],
    { x: grid(7, 6).x - 0.1, y: 2.6, w: 6.0, h: 2.75, lineSize: 3.5, lineDataSymbol: "none", ...chartBase({ chartColors: [SEA], valAxisMinVal: 0, valAxisMaxVal: 100, valAxisMajorUnit: 25, catAxisLabelRotate: -45 }), objectName: "a2_dR_wipeL" });
  box({ x: M, y: 5.5, w: 12.13, h: 1.3, fill: { color: "F1F4F6" }, objectName: "a3_strip" });
  T_([{ text: "Not a space problem: ", options: { bold: true } }, { text: "about half its capacity was used. In FY2024-25 ships waited 68.8 hours for a berth, and 60.5 of those hours were booked to the 'non-port' account (delays the port attributes to ship or cargo interests)." }],
    { x: M + 0.25, y: 5.65, w: 11.6, h: 1.05, fontSize: 16, objectName: "a3_stript" });
  d.source(S, "Source: MoPSW BPS; output tables A2_TRT_trends, B3_operating_ratio, C1_capacity_utilisation.");
  d.notes(S, { timing: "1:00", say: "Two lines moving in opposite directions at the same port. Better books, worse speed. Note the two different time windows.",
    expert: "The cause is unproven. Capacity is ruled out (about 51% used); the non-port booking is a clue, not proof. Satellites also disagree here (official +7.0% a year vs PortWatch +0.1%), possibly because the satellite boundary misses the offshore Vadinar terminal; untested. First move: a ship-by-ship call diagnostic before any new berth (REC02)." });

  // ===== 13 SECTION 03 (dark) =====
  section(3, "Can satellites check the official numbers?", "all", "IMF PortWatch estimates cargo from ship signals, independently of any government.", true);
  S.background = { color: NIGHT };
  d.notes(S, { timing: "0:15", say: "Section three, the 'seen from space' part. All ports are lit because the test covers all of them.", expert: "PortWatch data from 1 January 2019; the comparison window is FY2020-21 to FY2024-25 (1,826 days per area, no gaps)." });

  // ===== 14 AIS DIAGRAM (dark) =====
  slide({ dark: true, bg: NIGHT }); head("How it works", "A satellite estimates cargo by watching how deep a ship sits in the water");
  const wl = 5.1;
  box({ x: 5.55, y: 2.05, w: 0.4, h: 0.4, fill: { color: "C9D6E0" }, objectName: "a1_sb" });
  box({ x: 4.85, y: 2.15, w: 0.62, h: 0.2, fill: { color: SEA }, objectName: "a1_sl" });
  box({ x: 6.03, y: 2.15, w: 0.62, h: 0.2, fill: { color: SEA }, objectName: "a1_sr" });
  T_("Satellites and coast stations pick up each ship's safety radio signal (AIS)", { x: 6.85, y: 2.05, w: 5.6, h: 0.5, fontSize: 15, color: "C9D6E0", objectName: "a1_st" });
  function ship(cx, lift, nm, t1, t2) {
    const hy = wl - 0.55 - lift;
    S.addShape(pres.shapes.TRAPEZOID, { x: cx - 1.6, y: hy, w: 3.2, h: 0.75, fill: { color: "D5E0E8" }, line: { type: "none" }, flipV: true, objectName: nm + "_h" });
    box({ x: cx + 0.55, y: hy - 0.55, w: 0.7, h: 0.55, fill: { color: "D5E0E8" }, objectName: nm + "_br" });
    box({ x: cx - 1.2, y: hy - 0.4, w: 1.5, h: 0.4, fill: { color: T.accent }, objectName: nm + "_c" });
    seg(cx + 0.9, hy - 0.55, 5.75, 2.5, { color: "F08C4E", width: 1.25, dashType: "sysDash" }, nm + "_sig");
    T_([{ text: t1, options: { bold: true, color: "FFFFFF", fontSize: 18, breakLine: true } }, { text: t2, options: { color: "C9D6E0", fontSize: 15 } }], { x: cx - 1.6, y: 5.85, w: 3.6, h: 0.9, objectName: nm + "_t" });
  }
  ship(2.6, 0.12, "a2_A", "Arrives sitting high", "Light: little cargo on board");
  ship(9.6, -0.22, "a3_B", "Leaves sitting deep", "Heavier: cargo loaded");
  box({ x: M, y: wl, w: 12.13, h: 0.6, fill: { color: SEA, transparency: 25 }, objectName: "a1_sea" });
  T_("Change in depth × ship size and type = estimated tonnes", { x: 4.55, y: 3.55, w: 3.3, h: 0.9, fontSize: 16, bold: true, color: "F08C4E", align: "center", objectName: "a4_f" });
  d.source(S, "Sources: IMF PortWatch; Cerdeiro, Komaromi, Liu and Saeed (2020), IMF Working Paper 20/57. Drawing is schematic.");
  d.notes(S, { timing: "1:00", say: "Like guessing how full a truck is from how low it sits on its wheels. Every big ship broadcasts where it is and how deep it sits. Compare arrival and departure, and you can estimate the cargo.",
    expert: "Worth knowing: the method grew out of a 2020 IMF working paper that turned these safety signals into trade statistics, using machine learning to draw port boundaries and rebuild voyages (Cerdeiro et al., IMF WP/20/57). Those algorithm-drawn boundaries are exactly where our port-level gaps may come from." });

  // ===== 15 DUMBBELL (dark) =====
  const pwr = D.pw.filter((r) => !r[0].startsWith("ALL")).sort((a, b) => b[1] - a[1]);
  slide({ dark: true, bg: NIGHT }); head("The result", "From space, India's total checks out almost exactly; several ports don't");
  const dx = 3.3, dw = 5.4, vmn = -12, vmx = 20, xv = (v) => dx + ((v - vmn) / (vmx - vmn)) * dw, dy = 2.55, rh = 0.37;
  T_("Yearly growth of international cargo, FY2020-21 to FY2024-25", { x: M, y: 1.95, w: 7, h: 0.3, fontSize: 12, color: PALE });
  dot(dx + 0.1, 2.33, 0.16, SEALT); T_("Official", { x: dx + 0.25, y: 2.2, w: 1, h: 0.26, fontSize: 13, color: "C9D6E0" });
  dot(dx + 1.35, 2.33, 0.16, T.accent); T_("Satellite", { x: dx + 1.5, y: 2.2, w: 1.2, h: 0.26, fontSize: 13, color: "C9D6E0" });
  seg(xv(0), dy, xv(0), dy + 11 * rh + 0.1, { color: "3C5670", width: 1 });
  [[-12, "−12%"], [0, "0%"], [20, "+20%"]].forEach(([v, t]) => T_(t, { x: xv(v) - 0.4, y: dy + 11 * rh + 0.12, w: 0.8, h: 0.26, fontSize: 13, color: PALE, align: "center" }));
  pwr.forEach(([k, a, b], i) => {
    const y = dy + 0.18 + i * rh;
    T_(NAME[k], { x: M, y: y - 0.16, w: dx - M - 0.15, h: 0.32, fontSize: 14, align: "right", valign: "middle" });
    seg(Math.min(xv(a), xv(b)), y, Math.max(xv(a), xv(b)), y, { color: "5E7891", width: 2 }, `a1_c${k}`);
    dot(xv(a), y, 0.19, SEALT, `a1_o${k}`); dot(xv(b), y, 0.19, T.accent, `a1_p${k}`);
  });
  T_([{ text: "5.78%", options: { color: SEALT } }, { text: " vs ", options: { color: PALE, fontSize: 18 } }, { text: "5.84%", options: { color: "F08C4E" } }], { x: grid(9, 4).x + 0.2, y: 2.0, w: 4, h: 0.8, fontFace: T.head, fontSize: 36, objectName: "a2_sys" });
  T_("official vs satellite yearly growth, all major ports together", { x: grid(9, 4).x + 0.2, y: 2.85, w: grid(9, 4).w - 0.2, h: 0.6, fontSize: FS.label, color: "D5E0E8", objectName: "a2_sysl" });
  big(grid(9, 4).x + 0.2, 3.6, grid(9, 4).w - 0.2, "70%", "of port-years agree on whether cargo rose or fell", "FFFFFF", 40, "a3_b");
  note(1, grid(9, 4).x + 0.2, 5.3, grid(9, 4).w - 0.2, 1.5, "Biggest gaps: Deendayal, Visakhapatnam, Mormugao. Paradip can't be tested: its growth is coastal.", "a4_n1");
  d.source(S, "Sources: IMF PortWatch; MoPSW BPS overseas cargo; output table D2_cargo_growth_agreement.");
  d.notes(S, { timing: "1:15", say: "A short line means the two agree. For India as a whole the match is remarkable, and that independently confirms the growth story. Port by port, trust it less.",
    expert: "Fair-test rules: international cargo only (official overseas, never totals); growth rates not levels; daily data summed to April–March; Mumbai + JNPA as one area. Levels: satellites see about three-quarters of official tonnes (0.32× Deendayal to 1.31× Visakhapatnam). Cargo mix does not explain the level gaps; boundary effects are suspected, untested." });

  // ===== 16 SECTION 04 =====
  section(4, "Where is the pressure heading next?", ["MbPA", "JNPA", "SMP", "KPL", "PPA"], "Lit: the five ports that pass 60% use by FY2029-30 if nothing new is built.");
  d.notes(S, { timing: "0:15", say: "Section four: the future. Five ports are lit; remember them.", expert: "60% is used as a planning trigger, not a hard limit." });

  // ===== 17 CAPACITY =====
  const uO = ["MbPA", "SMP", "JNPA", "VPA", "PPA", "DPA", "KPL", "CoPA", "NMPA", "ChPA", "VOCPA", "MoPA"];
  slide(); head("Capacity", "Half the system's capacity sits idle; the pressure is at Mumbai, Kolkata and JNPA");
  const lx = 3.0, lw = 5.0, ly = 2.45, rr = 0.36;
  T_("Share of capacity used, FY2024-25", { x: M, y: 1.95, w: 5, h: 0.3, fontSize: 13, color: T.muted });
  uO.forEach((k, i) => {
    const y = ly + i * rr + 0.1, v = D.util[k], hot = v >= 60;
    T_(NAME[k], { x: M, y: y - 0.16, w: lx - M - 0.15, h: 0.32, fontSize: 14, align: "right", valign: "middle", bold: hot });
    seg(lx, y, lx + (v / 100) * lw, y, { color: hot ? T.accent : GREY, width: 2.5 }, `a1_lp${k}_wipeL`);
    dot(lx + (v / 100) * lw, y, 0.2, hot ? T.accent : T.muted, `a1_ld${k}`);
    T_(v + "%", { x: lx + lw + 0.2, y: y - 0.16, w: 0.6, h: 0.32, fontSize: 14, valign: "middle", bold: hot, objectName: `a1_lv${k}` });
  });
  const x60 = lx + 0.6 * lw;
  seg(x60, ly - 0.1, x60, ly + 12 * rr + 0.15, { color: T.ink, width: 1, dashType: "dash" }, "a2_60");
  T_("60% warning line", { x: x60 - 0.9, y: 2.15, w: 1.8, h: 0.28, fontSize: 13, bold: true, align: "center", objectName: "a2_60l" });
  big(grid(9, 4).x + 0.3, 2.0, grid(9, 4).w - 0.3, "51%", "of capacity used across all 12 major ports, FY2024-25", SEA, 60, "a3_b");
  fact(grid(9, 4).x + 0.3, 4.3, grid(9, 4).w - 0.3, 2.45, "India's Maritime Amrit Kaal Vision 2047 aims for more than 10,000 MTPA of port capacity. So where it is built matters as much as how much.", "MoPSW, Maritime Amrit Kaal Vision 2047", "a4_fact", 14);
  d.source(S, "Source: MoPSW BPS FY2024-25; output table C1_capacity_utilisation. Capacity basis is undefined in the source, so levels are indicative.");
  d.notes(S, { timing: "1:00", say: "A car park that's half empty doesn't need more spaces; it needs cars to move. Except at three ports, where it's filling up.",
    expert: "The ministry does not define how capacity is measured, and two editions print the previous year's figure. Rule for the rest: use before you build (REC05). At JNPA, the private PPP terminals out-produced the port-run one (30,000–42,000 vs 20,500 tonnes per ship-berth-day, 2010-15, CAG) — an association at one port, not proof that privatisation causes productivity." });

  // ===== 18 BACKTEST =====
  slide(); head("Can we trust a forecast?", "Every model was tested on years it had never seen, and simple trends won");
  const gx = 2.0, gy = 2.45, gw = 0.4, gh = 0.43;
  T_("FY ending", { x: M, y: gy - 0.34, w: 1.3, h: 0.28, fontSize: 11, color: T.muted });
  for (let c = 0; c < 15; c++) T_(String(11 + c), { x: gx + c * gw, y: gy - 0.34, w: gw, h: 0.28, fontSize: 11, color: T.muted, align: "center" });
  for (let r = 0; r < 7; r++) {
    const o = 7 + r, st = r === 0 ? 1 : 2;
    T_("FY" + (17 + r) + "-" + (18 + r), { x: M, y: gy + r * gh + 0.06, w: 1.35, h: 0.3, fontSize: 12, color: T.muted, objectName: `a${st}_gl${r}` });
    for (let c = 0; c < 15; c++) {
      const train = c <= o, fc = c > o && c <= o + 5;
      if (train || fc) box({ x: gx + c * gw + 0.02, y: gy + r * gh + 0.04, w: gw - 0.04, h: gh - 0.08, fill: { color: train ? "DCE2E7" : T.accent }, objectName: `a${st}_g${r}_${c}` });
    }
  }
  T_([{ text: "■ ", options: { color: "C5CDD3" } }, { text: "learns from      ", options: { color: T.muted } }, { text: "■ ", options: { color: T.accent } }, { text: "must predict", options: { color: T.muted } }], { x: M, y: gy + 7 * gh + 0.15, w: 8, h: 0.3, fontSize: 13, objectName: "a1_key" });
  const wp = D.wape.filter((r) => r[3] === "h=1-5");
  const MN = { naive: "No change", drift: "Drift", holt_damped: "Damped trend", cagr: "Growth rate", linear: "Straight line" };
  T_("Average miss, 1 to 5 years ahead", { x: grid(9, 4).x + 0.1, y: 1.95, w: 4, h: 0.3, fontSize: 12, color: T.muted, objectName: "a3_et" });
  ["naive", "drift", "holt_damped", "cagr", "linear"].forEach((m, i) => {
    const v = wp.find((r) => r[1] === m)[2], y = 2.4 + i * 0.52, x0 = grid(9, 4).x + 1.55;
    T_(MN[m], { x: grid(9, 4).x, y, w: 1.45, h: 0.36, fontSize: 14, align: "right", valign: "middle", objectName: `a3_m${i}` });
    box({ x: x0, y: y + 0.06, w: v * 0.21, h: 0.25, fill: { color: m === "naive" ? GREY : SEA }, objectName: `a3_e${i}_wipeL` });
    T_(v.toFixed(1) + "%", { x: x0 + v * 0.21 + 0.06, y, w: 0.75, h: 0.36, fontSize: 14, bold: true, valign: "middle", objectName: `a3_v${i}` });
  });
  note(1, grid(9, 4).x + 0.1, 5.2, grid(9, 4).w - 0.1, 1.55, "Six ports got 'no change': no reliable trend, not no growth.", "a4_n1");
  d.source(S, "Source: output tables E2_model_accuracy_summary, E2_model_selection (rolling-origin backtest; WAPE, system total).");
  d.notes(S, { timing: "1:15", say: "Like checking a weather app by asking it to 'predict' last week. Each row is one rehearsal; grey years teach the model, orange years test it.",
    expert: "Rule fixed before results: the simplest model within 1 percentage point of the best WAPE. All trend models beat naive (5.3–6.0% vs 9.2%). A fixed holdout trained to FY2018-19 agrees (naive 9.1% vs 4.1–5.7%). Using each port's lowest-WAPE model instead changes the FY2030 total by 0.08%." });

  // ===== 19 FORECAST =====
  const n = yrs.length, fcY = D.fc.map((r) => "FY" + r[0].slice(4, 6) + "-" + r[0].slice(7, 9)), allY = [...yrs, ...fcY];
  const pad = (a, b, c) => [...Array(b).fill(null), ...a, ...Array(c).fill(null)];
  const low = [...Array(n - 1).fill(0), D.major[n - 1], ...D.fc.map((r) => r[2])], band = [...Array(n).fill(0), ...D.fc.map((r) => +(r[3] - r[2]).toFixed(1))];
  slide(); head("FY2030", "Expect about 946 million tonnes by FY2029-30, most likely between 884 and 1,091");
  S.addChart([
    { type: pres.charts.AREA, data: [{ name: "base", labels: allY, values: low }, { name: "80% range", labels: allY, values: band }], options: { barGrouping: "stacked", chartColors: ["FFFFFF", "F6C7AE"] } },
    { type: pres.charts.LINE, data: [{ name: "Actual", labels: allY, values: pad(D.major, 0, 5) }, { name: "Forecast", labels: allY, values: pad([D.major[n - 1], ...D.fc.map((r) => r[1])], n - 1, 0) }], options: { chartColors: [T.ink, T.accent], lineSize: 3.5, lineDataSymbol: "none" } },
  ], { x: grid(1, 8).x - 0.1, y: 2.25, w: grid(1, 8).w + 0.3, h: 4.55, displayBlanksAs: "gap", ...chartBase({ valAxisMinVal: 500, valAxisMaxVal: 1100, valAxisMajorUnit: 100, catAxisLabelRotate: -45, valGridLine: { style: "none" } }), objectName: "a1_fan_wipeL" });
  T_("Cargo at the 12 major ports, million tonnes. Shaded = 80% range", { x: M, y: 1.95, w: 7, h: 0.3, fontSize: 13, color: T.muted });
  big(grid(9, 4).x + 0.3, 2.0, grid(9, 4).w - 0.3, "946 MT", "central forecast for FY2029-30, about 2% a year, if the past 15 years continue", T.accent, 56, "a2_b");
  note(1, grid(9, 4).x + 0.3, 4.2, grid(9, 4).w - 0.3, 1.3, "First real test: FY2025-26 came in at 914.7 MT, 4.9% above the forecast but inside the range.", "a3_n1");
  note(2, grid(9, 4).x + 0.3, 5.55, grid(9, 4).w - 0.3, 1.25, "If nothing is built, five ports pass 60% use: Mumbai, JNPA, Kolkata, Kamarajar, Paradip.", "a4_n2");
  d.source(S, "Sources: output tables E3_aggregate_cargo_forecast, E5_capacity_adequacy; MoPSW provisional FY2025-26 bulletin. Bottom-up sum of 12 port forecasts.");
  d.notes(S, { timing: "1:15", say: "Read the band, not just the line. It is a conditional extrapolation: 'if the past continues'.",
    expert: "Univariate, no GDP, commodity or policy drivers; intervals from backtest log-error quantiles scaled by √h. Headwind: UNCTAD expects zero growth in world seaborne trade in 2026 after 1.9% in 2025. Vadhavan (planned 164 MTPA) is excluded. The 2047 model's 981 MT for FY2030 is a different national model; don't mix them." });

  // ===== 20 STATEMENT: plan miss =====
  slide({ dark: true, bg: NIGHT });
  d.statement(S, "A 2008 plan expected 1,595 million tonnes by now. The real number is 855.", { sub: "That plan had the Port of Rotterdam Authority, Europe's largest port, as adviser. Expert advice didn't prevent a 46% miss, which is why this forecast is a range." });
  d.source(S, "Source: Perspective Plans for Major Ports (c.2008), Ministry of Shipping / IPA; output table F2_perspective_plan_check.");
  d.notes(S, { timing: "0:40", say: "Pause. Not a dig at the planners: long-range forecasts miss everywhere. Publish ranges, set build triggers, review every year.",
    expert: "Roughly 64% of the gap is slower national growth and 36% is lost share to other ports (assumption-dependent split). Containers: 680 MT planned vs 194 MT actual." });

  // ===== 21 BOTTLENECKS =====
  slide(); head("What to change", "Each port has a different bottleneck, so the first moves differ");
  const hdr = { bold: true, color: T.muted, fontSize: 13, fontFace: T.body, border: [{ type: "none" }, { type: "none" }, { pt: 1.25, color: T.ink }, { type: "none" }] };
  const cell = (t, o = {}) => ({ text: t, options: { fontSize: 16, color: T.ink, fontFace: T.body, valign: "top", border: [{ type: "none" }, { type: "none" }, { pt: 0.75, color: "DCE2E7" }, { type: "none" }], margin: [0.08, 0.1, 0.08, 0.05], ...o } });
  const cellS = (t, o = {}) => cell(t, { ...o, fontSize: 13, margin: [0.02, 0.08, 0.02, 0.05] });
  const pb = [["Capacity", "Mumbai–JNPA, then Kolkata, Kamarajar, Paradip", "Trigger-based capacity plan; Vadhavan kept separate (REC04)"],
    ["Operations", "Deendayal", "Ship-by-ship check before new berths (REC02); berth windows (REC03)"],
    ["Cargo demand", "V.O. Chidambaranar, Mormugao", "Win cargo before adding berths (REC05)"],
    ["Legacy cost", "Mumbai, Kolkata", "Ring-fence pensions (REC06); restructure Kolkata (REC07)"],
    ["Measurement", "All 12", "Publish definitions and a correction log (REC01)"]];
  S.addTable([[{ text: "What binds", options: hdr }, { text: "Where", options: hdr }, { text: "First move", options: hdr }], ...pb.map((r) => [cell(r[0], { bold: true, fontFace: T.head, fontSize: 17, color: T.accent }), cell(r[1], { fontSize: 15 }), cell(r[2], { fontSize: 15 })])],
    { x: M, y: 2.0, w: 12.13, colW: [2.3, 4.6, 5.23], rowH: [0.42, 0.85, 0.85, 0.85, 0.85, 0.85], objectName: "a1_pb" });
  d.source(S, "Source: report ch. 15 (Table 12, 11 recommendations) and ch. 16 (Table 15).");
  d.notes(S, { timing: "1:00", say: "No single national fix. Five Tier 1 moves are cheap and doable in two years.",
    expert: "No composite 'port score' was built, on purpose: private terminals' cargo is counted, but their staff and costs are not published, so any score would be biased toward PPP-heavy ports." });

  // ===== SECTION 05: SPECULATIVE HORIZON (opener + 2 slides) =====
  // Structure for both slides: what's happening -> what it could mean for Indian ports -> how much to trust it -> what to do now.
  section(5, "Beyond 2030: what could change the ports' world?", ["DPA", "VOCPA", "PPA"], "Speculative horizon scan, not a forecast. Lit: the three ports named green-hydrogen hubs in 2025.", true);
  S.background = { color: NIGHT };
  T_("SPECULATIVE", { x: M, y: 0.55, w: 3, h: 0.3, fontSize: 13, bold: true, color: "F08C4E", charSpacing: 3 });
  d.notes(S, { timing: "0:20", say: "One last section, clearly labelled speculative. Two forces sit beyond our data: the energy transition in shipping, and resources from space. For each: what is happening, what it could mean for our ports, how far to trust it, and what to do now.",
    expert: "Based on report ch. 18 (2047 extension) and ch. 19 (horizon scan). Scenario paths and plausibility ratings are assumptions and judgements, not estimates." });

  // --- S1: green energy and the future of shipping ---
  slide(); head("Speculative  |  Energy and shipping", "The energy shift could take about 240 MT of coal and oil out of the ports");
  T_("Major-port tonnes, FY2046-47 scenarios", { x: M, y: 2.0, w: 7, h: 0.3, fontSize: 13, color: T.muted });
  const kE = 5.4 / 617, bars = [["Coal + oil, trend path", 617, GREY, "a1"], ["Coal + oil, transition path", 375, SEA, "a2"], ["Green ammonia added back", 28, T.accent, "a3"]];
  bars.forEach(([lab2, v, col, st], i) => {
    const y = 2.55 + i * 1.15;
    T_(lab2, { x: M, y, w: 6.5, h: 0.3, fontSize: 15, objectName: `${st}_gl${i}` });
    box({ x: M, y: y + 0.35, w: Math.max(0.08, v * kE), h: 0.5, fill: { color: col }, objectName: `${st}_gb${i}_wipeL` });
    T_(v + " MT", { x: M + v * kE + 0.12, y: y + 0.38, w: 1.2, h: 0.45, fontSize: 18, bold: true, valign: "middle", objectName: `${st}_gv${i}` });
  });
  T_([{ text: "−242 MT", options: { bold: true, color: T.accent, fontSize: 22, breakLine: true } }, { text: "Ammonia replaces an eighth.", options: { fontSize: 15 } }],
    { x: M + 375 * kE + 1.3, y: 3.75, w: 2.4, h: 1.3, objectName: "a3_gap" });
  const sig = [["New role, not new volume", "Deendayal, V.O. Chidambaranar, Paradip: green-hydrogen hubs since 2025."],
    ["Ships change faster than ports", "46% of ships on order can use alternative fuels; 5.2% of today's fleet can."],
    ["Storms cost days, not months", "Cyclones cut port calls a median 40%; most recovered within a week."]];
  sig.forEach(([h, b], i) => {
    const y = 2.0 + i * 1.6;
    T_(String(i + 1).padStart(2, "0"), { x: grid(8, 5).x + 0.2, y, w: 0.7, h: 0.5, fontSize: 24, bold: true, color: T.accent, objectName: `a5_sn${i}` });
    T_([{ text: h, options: { bold: true, fontSize: 16, breakLine: true } }, { text: b, options: { fontSize: 14, color: T.muted } }], { x: grid(8, 5).x + 0.95, y, w: grid(8, 5).w - 0.95, h: 1.45, objectName: `a5_st${i}` });
  });
  d.source(S, "Sources: author's 2047 model (X3_2047_scenarios); PIB (2025) on hydrogen hubs; UNCTAD Review of Maritime Transport 2026; IMF PortWatch cyclone records. Scenario, not forecast.");
  d.notes(S, { timing: "1:15", say: "What's happening: the fuels ships carry and burn are changing. What it could mean: our two biggest growth ports grew on coal and oil, so they are the most exposed. Green ammonia gives them a new role but nowhere near the same tonnes. What to do now: plan bulk berths that can be re-purposed, build fuel and shore-power supply for the new fleet (REC11), and commission a port-level climate study before adding capacity on exposed coasts.",
    expert: "Coal and oil were 45% of major-port cargo in FY2024-25, mostly at Paradip, Deendayal, Visakhapatnam and Kamarajar. Kandla already runs a 140-tonne-a-year electrolyser. Transition path: coal 241 → 103 MT and oil 376 → 272 MT by FY2046-47 (illustrative assumptions). Ammonia: half of an assumed 10 MMT hydrogen industry exported, at 5.63 t NH3 per t H2 (17.03/3.02) ≈ 28 MT. UNCTAD expects coal to be the only major energy cargo to decline in 2026-27 (about 1% a year). The 2047 model's 15-year backtest error was about 50%: treat every 2047 number as a scenario. No quantified sea-level assessment exists for any Indian major port." });

  // --- S2: space mining ---
  slide(); head("Speculative  |  Resources from space", "Space mining won't move Indian port cargo before 2047: watch it, don't build for it");
  const t0 = 2024, t1 = 2058, tx0 = M + 0.3, tx1 = 12.4, tX = (yr) => tx0 + ((yr - t0) / (t1 - t0)) * (tx1 - tx0), tyL = 3.45;
  seg(tx0, tyL, tx1, tyL, { color: T.ink, width: 1.5, endArrowType: "triangle" }, "a1_tl");
  const ev = [[2025, "2025", "First private asteroid probe; contact lost", "a1"],
    [2034, "2034", "Market forecast: USD 4.07 bn", "a2"],
    [2040, "2040", "Space-logistics roadmap ends near the Moon", "a3"],
    [2047, "2047", "India's port vision horizon", "a4"],
    [2055, "~2055", "Sceptics' date for real asteroid mining", "a5"]];
  ev.forEach(([yr, lbl, txt, st], i) => {
    const x = tX(yr), up = i % 2 === 0;
    dot(x, tyL, 0.24, yr === 2047 ? T.accent : (yr > 2047 ? GREY : SEA), `${st}_ed${i}`);
    T_(lbl, { x: x - 0.6, y: up ? tyL - 0.55 : tyL + 0.22, w: 1.2, h: 0.3, fontSize: 15, bold: true, align: "center", color: yr === 2047 ? T.accent : T.ink, objectName: `${st}_ey${i}` });
    T_(txt, { x: Math.min(Math.max(x - 1.25, M), 13.33 - M - 2.5), y: up ? tyL - 1.05 : tyL + 0.55, w: 2.5, h: 0.5, fontSize: 13, color: T.muted, align: "center", objectName: `${st}_et${i}` });
  });
  T_("Routes to Indian ports, and how likely by 2047", { x: M, y: 4.75, w: 8, h: 0.3, fontSize: 13, bold: true, color: T.muted, objectName: "a6_ph" });
  const paths = [["Metals shipped to Earth", "Low", "Rhodium: USD 183,000 a kg. Tiny tonnage"], ["Cheaper critical minerals", "Low", "Shows in prices, not tonnes"], ["Space hardware in containers", "Medium", "High value, low volume"], ["Greener metal supply", "Low", "One study only"]];
  paths.forEach(([h, p, b], i) => {
    const x = M + i * 3.08;
    seg(x, 5.15, x + 2.85, 5.15, { color: p.startsWith("Medium") ? T.accent : GREY, width: 3 }, `a6_pr${i}`);
    T_([{ text: h, options: { bold: true, fontSize: 15, breakLine: true } }, { text: p, options: { fontSize: 13, bold: true, color: p.startsWith("Medium") ? T.accent : T.muted, breakLine: true } }, { text: b, options: { fontSize: 13, color: T.muted } }],
      { x, y: 5.25, w: 2.85, h: 1.5, objectName: `a6_pt${i}` });
  });
  d.source(S, "Sources: Sims (2025), BBC Future; Fortune Business Insights (2026, market estimates); Santos & Carvalho (2026); Conrad, Taylor & Wells (2024); report ch. 19.");
  d.notes(S, { timing: "1:15", say: "What's happening: space mining is a demonstration market of about a billion and a half dollars, aimed at using water and metals in space, not shipping them home. What it could mean for our ports: almost nothing in tonnes before 2047; the realistic link is high-value space hardware through container gateways. How far to trust it: low; the timeline is set by law and governance, not rockets. What to do now: keep it on a watch list, out of capacity planning.",
    expert: "Fun facts: the Odin probe (AstroForge, Feb 2025) cost about USD 6.5 million; one 2018 study puts asteroid platinum at about 150 kg CO2 per kg against 40,000 kg mined on Earth. Governance sets the pace: the 1967 Outer Space Treaty is the only binding instrument; the US (2015) and Luxembourg legislated private rights to extracted resources, while Russia and China read the treaty as prohibiting ownership. Launch costs fell from about USD 10,000 per pound to a few thousand, which is what makes the idea discussable. Market figures are a market-research firm's estimates (Moon 61% and water/ice 51% of the 2026 market; North America 72%). Plausibility ratings are the author's qualitative judgements; no figure is estimated. India's interest is strategic and indirect; no source quantifies an effect on Indian port traffic." });

  // ===== 22 CONCLUSIONS + ASK =====
  slide(); head("Conclusions", "Growth is not the same as competitiveness: three findings and two asks");
  d.points(S, [{ head: "Bigger, not winning.", text: "Cargo up 50%, but share down from 64% to 54%." },
    { head: "Leaner, not faster.", text: "Profit came from cost control; ship speed stopped improving after 2019." },
    { head: "Confirmed from space, at national level.", text: "Satellites match official growth (5.78% vs 5.84%); several ports don't." }], { x: M, y: 2.05, w: 6.9, h: 4.4 }, { size: 19 });
  box({ x: grid(8, 5).x, y: 2.05, w: grid(8, 5).w, h: 3.6, fill: { color: NIGHT }, objectName: "a1_ask" });
  T_([{ text: "The ask, for the ministry", options: { bold: true, color: "F08C4E", fontSize: 15, breakLine: true } },
    
    { text: "1. Publish definitions and a correction log (REC01).", options: { color: "FFFFFF", fontSize: 18, breakLine: true } },
    
    { text: "2. Check Deendayal ship by ship before any new berth (REC02).", options: { color: "FFFFFF", fontSize: 18, breakLine: true } },
    
    { text: "Both are cheap and can start this year.", options: { color: PALE, fontSize: 14 } }], { x: grid(8, 5).x + 0.3, y: 2.35, w: grid(8, 5).w - 0.6, h: 4.2, paraSpaceAfter: 16, objectName: "a1_askt" });
  d.source(S, "Full detail, sources and calculations: The Port Paradox research report (90 pages, 22 tables, 24 exhibits).");
  d.notes(S, { timing: "1:00", say: "Leave this slide up during questions. Three findings, two cheap actions.",
    expert: "Authorship, if asked: the research questions, scope and method rules are mine; code was written with an AI assistant at my request and reviewed step by step." });

  // ===== 23 REFERENCES =====
  slide(); head(null, "References");
  const refs = ["MoPSW, Basic Port Statistics of India, FY2010-11 to FY2024-25", "Port authority annual accounts, incl. Mumbai Port Authority FY2024-25", "IMF PortWatch, daily port calls and trade estimates, 2019 onward", "World Bank, World Development Indicators: GDP deflator", "Cerdeiro, Komaromi, Liu & Saeed (2020), World Seaborne Trade in Real Time, IMF WP/20/57", "World Bank (2024), Container Port Performance Index 2023; PIB release", "PIB (11 Feb 2025), World Bank LPI 2023 turnaround comparison",
    "OECD (2026), note on container-ship turnaround and port dwell metrics", "Syama Prasad Mookerjee Port, Kolkata: Brief History", "MoPSW, Maritime Amrit Kaal Vision 2047", "Perspective Plans for Major Ports (c.2008), Port of Rotterdam Authority as adviser", "UNCTAD (2026), Review of Maritime Transport 2026", "CAG (2015), performance audit of JNPA container terminals", "MoPSW provisional cargo bulletin, March 2026", "PIB (2025), green-hydrogen hubs at Deendayal, V.O. Chidambaranar, Paradip", "Sims (2025), How close are we to mining asteroids?, BBC Future", "Fortune Business Insights (2026), Space Mining Market report", "Conrad, Taylor & Wells (2024); Santos & Carvalho (2026): space-resource law and logistics"];
  const refRuns = (a, start) => a.map((r, i) => ({ text: `${start + i}.  ${r}`, options: { breakLine: i < a.length - 1 } }));
  T_(refRuns(refs.slice(0, 9), 1), { x: M, y: 1.9, w: 5.9, h: 4.9, fontSize: 13, paraSpaceAfter: 7 });
  T_(refRuns(refs.slice(9), 10), { x: grid(7, 6).x, y: 1.9, w: 5.9, h: 4.9, fontSize: 13, paraSpaceAfter: 7 });
  d.notes(S, { say: "Full reference list with URLs is in the research report.", expert: "All project numbers trace to output tables named in each slide's source line." });

  // ===== BACKUP B1: evidence boundary =====
  slide(); head("Backup B1", "Where the evidence stops, and the data that would settle it");
  const eb = [["Why did Deendayal slow down?", "Not capacity; most waiting is booked to the non-port account", "Ship-by-ship call records (REC02)"],
    ["Why are other ports winning share?", "Not tested in this study", "Shipper route choices, tariffs and hinterland costs"],
    ["Do private terminals perform better?", "At JNPA, 30,000–42,000 vs 20,500 t per ship-berth-day (2010-15); one port, no causal test", "Terminal-level data across ports"],
    ["Which port is most efficient overall?", "No single score: private terminals' staff and costs aren't published", "Terminal cost and staff disclosure, then DEA scoring"],
    ["Why do satellites disagree at some ports?", "Boundary effects suspected, not checked", "Audit PortWatch boundaries at Vadinar and Gangavaram"]];
  S.addTable([[{ text: "Open question", options: hdr }, { text: "What we know", options: hdr }, { text: "What would settle it", options: hdr }], ...eb.map((r) => [cell(r[0], { bold: true }), cell(r[1], { color: T.muted }), cell(r[2], { color: SEA, bold: true })])],
    { x: M, y: 2.0, w: 12.13, colW: [3.6, 4.93, 3.6], rowH: [0.42, 0.85, 0.85, 0.85, 0.85, 0.85] });
  d.source(S, "Sources: report ch. 7 and 17; CAG performance audit (2015).");
  d.notes(S, { say: "For the 'what don't you know?' question.", expert: "All relationships here are associations across 11–12 ports; the forecasts are conditional extrapolations." });

  // ===== BACKUP B2: port forecasts =====
  slide(); head("Backup B2", "Port by port, the forecast uses the simplest model that beat 'no change'");
  const MN2 = { drift: "Drift", naive: "No change", linear: "Straight line" };
  const fp = D.fc_ports.slice().sort((a, b) => b[2] - a[2]);
  S.addTable([[{ text: "Port", options: hdr }, { text: "Model", options: hdr }, { text: "FY2029-30, MT", options: { ...hdr, align: "right" } }, { text: "80% range", options: { ...hdr, align: "right" } }, { text: "Growth a year, FY11–25", options: { ...hdr, align: "right" } }],
    ...fp.map((r) => [cellS(NAME[r[0]], { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], bold: true }), cellS(MN2[r[1]], { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], color: r[1] === "naive" ? T.muted : T.ink }), cellS(r[2].toFixed(1), { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], align: "right", bold: true }), cellS(`${r[3].toFixed(0)}–${r[4].toFixed(0)}`, { fontSize: 14, align: "right", color: T.muted }), cellS(r[5].toFixed(1) + "%", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], align: "right", color: T.muted })]),
    [cellS("All 12 (sum)", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], bold: true, color: T.accent }), cellS("Bottom-up", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05] }), cellS("946.2", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], align: "right", bold: true, color: T.accent }), cellS("884–1,091", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], align: "right" }), cellS("2.9%", { fontSize: 13, margin: [0.03, 0.08, 0.03, 0.05], align: "right" })]],
    { x: M, y: 1.9, w: 9.0, colW: [2.4, 1.7, 1.6, 1.4, 1.9], rowH: 0.3 });
  note(1, grid(10, 3).x - 0.2, 2.05, grid(10, 3).w + 0.2, 2.2, "'No change' means no trend beat it by more than 1 point in the backtest, not zero growth. All six 'no change' ports grew in FY2025-26.", "b2n1");
  d.source(S, "Source: output tables E2_model_selection, E3_port_cargo_forecasts.");
  d.notes(S, { say: "For 'how did you forecast each port?'.", expert: "Mormugao: drift excluded (non-positive forecasts). Paradip + Deendayal are 63% of the forecast increase." });

  // ===== BACKUP B3: nominal vs real =====
  slide(); head("Backup B3", "Without removing inflation, income per tonne looks like it nearly doubled");
  S.addChart(pres.charts.LINE, [{ name: "As printed (nominal)", labels: yrs, values: D.rev_nom }, { name: "At FY2024-25 prices (real)", labels: yrs, values: D.rev_real }],
    { x: grid(1, 8).x - 0.1, y: 2.0, w: grid(1, 8).w + 0.1, h: 4.8, lineSize: 3.5, lineDataSymbol: "none", ...chartBase({ chartColors: [GREY, SEA], showLegend: true, legendPos: "t", legendFontSize: 13, legendFontFace: T.body, valAxisMinVal: 0, valAxisMaxVal: 300, valAxisMajorUnit: 50, catAxisLabelRotate: -45 }) });
  note(1, grid(9, 4).x + 0.3, 2.1, grid(9, 4).w - 0.3, 1.7, "Nominal ₹133 → ₹248 per tonne. Real: ₹248 → ₹248. The 'growth' was inflation.", "b3n1");
  note(2, grid(9, 4).x + 0.3, 4.0, grid(9, 4).w - 0.3, 2.3, "Operating ratio = operating expenditure ÷ operating income. Lower is better; it needs no deflator because both sides are in the same year's rupees.", "b3n2");
  d.source(S, "Sources: BPS finance tables; World Bank WDI GDP deflator; output table B1_revenue_per_tonne.");
  d.notes(S, { say: "For 'did you adjust for inflation?'.", expert: "The GDP deflator is economy-wide; a port-cost index would be better but does not exist publicly. Two-year averages smooth one-off accounting items." });

  await d.save(OUT);
  console.log("wrote", OUT);
})().catch((e) => { console.error(e); process.exit(1); });
