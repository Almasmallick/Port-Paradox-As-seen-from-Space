# Anti-Slop Design Guide: The Port Paradox, Seen from Space

**For:** Google AI Studio (or any designer) redesigning the website.
**Read with:** `README.md` (Part II) and the reference images in `docs/design_references/`.
**Where they disagree:** this guide wins. The concept renders show the direction; this guide sets the rules.

---

## 1. What "AI slop" is

Slop is not a colour, a font or an effect. **Slop is a choice made by reflex instead of for this project.** Treat a design element as slop when **two or more** of these are true:

1. It could be pasted into an unrelated product unchanged.
2. It repeats a familiar generated-design pattern.
3. It carries no information, state, action or hierarchy.
4. It competes with the content, weakens trust or makes the page harder to use.
5. It conflicts with the rest of the system (a new colour, a new radius, a different spacing).

**The test for every element:**
1. Name it precisely ("tracked eyebrow above the heading", "nested card", "glow on hover").
2. Say what job it does.
3. Delete it in your head. If meaning, state, action and hierarchy survive and the page is clearer, delete it for real.
4. Never compensate for a deletion by adding a new effect.

## 2. The slop catalogue: never ship these

| # | Pattern | Why it reads as generated | Do instead |
|---|---|---|---|
| 1 | Hero, then three icon cards, then stats band, then CTA, then footer | The default landing page of every model | Let the research story set the order (see README II.5) |
| 2 | Everything inside a rounded card, or cards inside cards | Flattens hierarchy | Group with space and one hairline. One containment level, maximum |
| 3 | Grid of identical tiles (icon over title over two lines) | Says "a list was converted to boxes" | Vary size by importance, or use a table or list |
| 4 | Tiny tracked-uppercase label above every heading (an "eyebrow") | The single most common AI tell | Let the heading carry the hierarchy. Mono metadata only where it is real data (a coordinate, a file code) and never as a heading prefix |
| 5 | Purple-to-blue or cyan glow gradients, floating blurred orbs, aurora blobs | Decoration with no light source | Solid surfaces, one accent with a declared job |
| 6 | Glow on every hover, scale-up on every card | "Make it feel premium" reflex | One hover signal per element: colour or underline |
| 7 | The same fade-up on every section; content hidden until JavaScript runs | Motion theatre; a blank page if a script fails | Content visible by default; one meaningful animation per chart (the line drawing in) |
| 8 | Glassmorphism panels with nothing behind them | Material without a reason | Opaque surfaces. Blur only over a real map, and only under the nav |
| 9 | One word in a heading set in a different colour or italic | Generic emphasis trick | Set the whole heading one way. Emphasis comes from size and placement |
| 10 | Middle-dot strings everywhere ("A · B · C"), arrows glued to link text ("Read more →") | Template punctuation | Line breaks, columns, verbs as link text |
| 11 | Invented numbers, fake testimonials, logo walls, "trusted by" | Fabricated proof | Only numbers from the project's data. This site has no customers, so no social proof |
| 12 | Fake dashboards, browser-window frames, phone mockups as decoration | Imitation product | Show the real chart, the real map, the real table |
| 13 | Stock container-ship photo hero | Shipping-company template | The real coastline geometry, data and type |
| 14 | Icons in rounded squares above every feature | Card-tile reflex | Inline icons at text size, or none |
| 15 | Default fonts (Inter, Roboto, Poppins, system-ui) for display | Unchosen | Gloock display, IBM Plex Sans text, IBM Plex Mono data |
| 16 | Identical section padding everywhere | No rhythm | Vary the gaps (see §3) |
| 17 | Centred everything | No tension, no reading line | Mostly left-aligned editorial layout; centre only a closing statement |
| 18 | Buzzword copy ("seamless", "unlock", "next-generation", "empower") | Says nothing | The project's own nouns: tonnes, berths, turnaround, operating ratio |
| 19 | Charts with legends far from the lines, tiny grey labels, a default palette | A chart library's default look | Direct labels at line ends, annotations on the points the text cites |
| 20 | Dark mode as black plus neon | Cyberpunk cliché | Deep navy (#06101C) with ink text and one cyan data colour |

## 3. White-space theory

White space is the main structural material here, not leftover room.

### 3.1 Proximity defines grouping (Gestalt)
- Related things sit close and unrelated things sit far apart. A reader should be able to see the groups with the borders deleted.
- **The space above a heading must be at least twice the space below it.** The heading belongs to what follows, not what precedes.
- Use a container only when spacing cannot show the group.

### 3.2 One spacing scale, used with rhythm
- **Base 8 px:** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96 · 128 · 176 · 240.
- **Micro space** (inside components): 4–24 px.
- **Macro space** (between sections): 96–240 px at desktop.
- **Never the same gap for every section.** Pattern:
  - after the hero: 176–240 px;
  - between related sections: 96–128 px;
  - before a major chapter: 176 px;
  - where the surface changes (night to paper): 64 px, because the colour change already separates them.

### 3.3 Measured on premium sites (A1 Gallery, live design tokens)

| Site | Heading / body px | Scale ratio | Hero padding top / bottom | Container |
|---|---|---|---|---|
| Paraform | 64 / 18 | 3.56 | 268 / 354 px | 1312 px |
| Peerscale | 84 / 22 | 3.82 | 227 / 80 px | 1280 px |
| Mural | 70 / 18 | 3.89 | 48 / 242 px | 1380 px |
| Griflan | 74 / 31 | 2.39 | 278 / 228 px | 856 px (centred statement) |

**What this teaches:**
- Premium heroes use a **heading-to-body ratio of about 3.5–4**.
- They use **200–350 px of vertical breathing room** around the hero statement.
- Containers are capped at **1280–1400 px**.
- Display headings carry **tight tracking (−0.02 to −0.04 em)** and line height 0.95–1.05.

Generated sites typically sit around ratio 2, 64 px padding and full-width boxes.

### 3.4 Density follows role
- **Hero, chapter openers, closing statement:** low density. One idea, about 40–80 words on the screen.
- **Charts and tables:** high density is fine, but inside a plate with generous outer margins.
- **Methodology:** reading density. Measure 60–72 characters, body 17–19 px, line height 1.55–1.65.

### 3.5 Width discipline
- The container is capped at 1360–1440 px and centred. At 1920 px the gutters grow; the columns do not multiply.
- The only full-bleed elements are maps, the hero coastline and chapter-opener bands.
- **Text never runs full width.**

### 3.6 Alignment
- One 12-column grid. Every left edge snaps to a column line.
- Asymmetry is intentional: for example, text on columns 1–5 and the visual on columns 7–12. Avoid 50/50 splits.

## 4. Typography rules
- **Display:** Gloock, 64–160 px with a fluid `clamp`, tracking −0.02 em, line height 0.95–1.05, one weight.
- **Text:** IBM Plex Sans 17–19 px, line height 1.55; captions 14–15 px; nothing functional under 12 px.
- **Data:** IBM Plex Mono for coordinates, fiscal years, axis ticks, source codes and file ids only. Uppercase only for codes (`PPA`, `FY2024-25`), never for labels or eyebrows.
- **Big numbers:** use tabular, lining figures. A big numeral always has a one-line qualifier beside it saying what it is.
- **Maximum three families.** No italic-word emphasis inside headings.

## 5. Colour rules
- Each colour has one meaning, everywhere:
  - cyan: data;
  - amber: exception, forecast or selection;
  - red: a definition break or non-comparability, and nothing else;
  - green: operational status only.
- **The accent covers 5% or less of any screen.** Large areas use navy, ink or survey-white.
- WCAG AA for all text. Focus rings at 3:1 or better, appearing instantly.
- Light "paper" sections use darker accent variants (cyan #0E7C7B, amber #B26B00, red #B4232A).

## 6. Motion rules
- Animate only `transform` and `opacity`. Never `transition: all`, never width, height or top.
- Allowed:
  - chart line draw-in (once);
  - map zoom (600 ms or less, ease-out);
  - number roll-up (once);
  - scroll-linked chart steps.
- Not allowed: perpetual loops (except the muted hero video, which must have a pause control), parallax on text, bounce easing, scale-on-hover.
- `prefers-reduced-motion: reduce` shows the final state instantly. Nothing is hidden waiting for JavaScript.

## 7. Charts that do not look generated
1. **The headline is the takeaway**, for example "Cost per tonne fell; revenue per tonne did not move."
2. **Direct labels** at line ends. Legends only when there are three or more series.
3. **Annotation layer:** callouts with thin leader lines on exactly the points the text cites.
4. **A hairline grid** of 3–5 lines; the axis is the first grid line, not a heavier stroke.
5. **No 3D, no shadows, no gradients inside marks.** The only band allowed is a forecast's 80% range.
6. **Bars start at zero.**
7. The red **definition-break rule** on any turnaround chart, with the two series never joined.
8. Every chart keeps its **source line** and a **"How we know"** link.

## 8. Reverse-engineering method (how to study a reference)
For any reference site (README II.2 and II.8):
1. **Screenshot at 1440 px** and draw the grid over it. How many columns? Where do the text edges sit?
2. **Measure:** heading and body sizes, the ratio, line heights, the section gaps (they vary), the container width.
3. **Count:** colours on screen (usually 3–4), words per screen (usually under 80), elements competing for attention (one).
4. **Identify the one idea** per screen. What is the first thing the eye lands on, and why?
5. **Adapt the principle, not the look.** For example, "the FT puts the takeaway in the headline and annotates the chart" becomes our chart rule 1, not FT's pink background.

## 9. Self-audit before every delivery
- [ ] Squint test: is there one obvious focal point per screen?
- [ ] Deletion test run on every decorative element.
- [ ] No pattern from §2 present.
- [ ] The section gaps vary, and the space above headings is at least twice the space below.
- [ ] The accent covers 5% or less of the screen; every colour keeps one meaning.
- [ ] Every number comes from the project data (literal claim ids or generated JSON).
- [ ] Reduced motion and keyboard paths work; there is no horizontal scroll at 375, 768, 1280 or 1920 px.
- [ ] Could this page belong to any other product? If yes, it is not finished.
