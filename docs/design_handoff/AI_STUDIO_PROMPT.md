# Prompt for Google AI Studio (paste everything inside the block)

**Upload first:**
- `README.md`
- `docs/design_handoff/ANTI_SLOP_DESIGN_GUIDE.md` (or the .docx)
- `docs/design_handoff/ASSET_PROMPTS.md`
- the 6 PNGs in `docs/design_references/renders/`
- your generated assets (`hero_orbit_night.webp`, textures, chapter openers, the hero video)
- the `website/` folder

```text
RESET. Your previous output read as generic AI-generated design ("AI slop"). Here is why, and how to fix it.

WHY IT FAILED
- You added a feature to every surface: drawers, rails, scrubbers, plates, icons, glows. When everything is designed, nothing is. Premium editorial sites make FEW, BIG moves and leave everything else quiet.
- Equal spacing, equal card sizes and equal emphasis everywhere means no hierarchy.
- It followed the default "hero → features → stats → CTA" rhythm instead of the research story.

YOUR NEW BRIEF
Read ANTI_SLOP_DESIGN_GUIDE.md completely before anything else. It is binding and overrides README where they differ. Also study the six PNG renders for direction and the generated assets I uploaded. Use those assets; do not invent other imagery.

THE THREE PRINCIPLES TO APPLY ON EVERY SCREEN
1. ONE IDEA PER SCREEN. At 1440×900 each viewport has exactly one focal point and about 80 words or fewer. If two things compete, delete or demote one.
2. WHITE SPACE IS STRUCTURE.
   - 8-px scale: 4 8 12 16 24 32 48 64 96 128 176 240.
   - Section gaps vary: 176–240 after the hero; 96–128 between related sections; 176 before a chapter; 64 where night changes to paper.
   - Space above a heading is at least 2× the space below it.
   - Container capped at 1360–1440 px; text measure 60–72ch; never full-width text.
   - Hero vertical breathing room 200–350 px.
3. TYPE DOES THE WORK, NOT EFFECTS.
   - Gloock display at a heading-to-body ratio of 3.5–4 (e.g. 72–112 px against 18 px), tracking −0.02em, line height 1.0.
   - IBM Plex Sans 18 px body, line height 1.55.
   - IBM Plex Mono only for data metadata (coordinates, fiscal years, axis ticks, source codes). Never as an eyebrow above a heading.

BANNED (if any appears, the step fails)
- Cards inside cards, or rows of identical tiles.
- Icon-in-a-square above a title.
- Tracked-uppercase eyebrow labels above headings.
- Glows, blurred orbs, gradients behind text; glass panels.
- Hover scale or lift; the same fade-up on every section; content hidden until JavaScript.
- One coloured or italic word inside a heading.
- Middle-dot meta strings; "Read more →" style links.
- Invented numbers, logo walls, testimonials.
- Stock ship photos.
- AI-generated maps of India (the real licensed map is in india_map.json and must be the only map).
- Default fonts.
- transition: all.
- Accent colour covering more than 5% of any screen.

CONCRETE LAYOUT FOR THE HOMEPAGE (build this first, exactly)
- Viewport 1 (hero, Orbit/night):
  - Background is hero_orbit_night.webp, or the video with its poster and a pause button.
  - The real coastline SVG from india_map.json sits on columns 7–12, bleeding off the right edge, with the 12 port markers sized by real cargo.
  - Columns 1–6 carry only:
    - one line of mono metadata (FY2010-11 → FY2024-25, 12 major port authorities);
    - the title in Gloock at clamp(64px, 8vw, 128px);
    - one sentence of 20 words or fewer;
    - one primary button and one text link.
  - Nothing else. No stats, no badges.
- Viewport 2 (Ledger/paper, survey-white):
  - One sentence set large (40–56 px Gloock): "Cargo grew by half. The major ports' share of India fell."
  - Under it, ONE chart: cargo (cyan) and share (amber) as two aligned small multiples with direct end labels.
  - 176 px of space above and below.
- Viewport 3: the four questions as a vertical sequence, not a grid. Each row is a question in Gloock, a verdict word, and a small real chart. Rows separated by 96 px and one hairline.
- Viewport 4: the 12 ports as a two-column coast list (West / East) with a thin bar per port. Link to the map.
- Viewport 5: the seven exhibits as a typographic index (letter + title, large), not cards.
- Footer: quiet, two columns, the full disclaimer and attributions.

PROCESS (follow exactly)
1. Before any code, write a DESIGN RATIONALE of 15 lines or fewer for the homepage:
   - the focal point of each viewport;
   - the exact type sizes and section gaps you will use;
   - which assets go where;
   - which §2 slop patterns you checked for.
   Then wait for my OK.
2. Build ONLY the homepage plus tokens and global CSS. Give complete files, no placeholders.
3. End the step with the self-audit checklist from ANTI_SLOP_DESIGN_GUIDE.md §9, answered line by line with evidence (selector names and values). If any answer is "no", fix it before handing back.
4. I review. Only after I approve the homepage do we continue, one page per step, in this order: Ports map → Port profile → Exhibits → Future Readiness → Compare → Methodology.

HARD RULES (unchanged from README §II.0)
- Never type or invent numbers. Use literal claim ids (claim('A1-2'), fmt('B-9'), <N id="D-1" />) or the generated JSON.
- Do not edit src/data/generated/*, src/lib/*.ts maths, website/scripts/*, india_map.json.
- Keep every route and URL.
- Never join the turnaround series across FY2019-20.
- Kolkata is one marker; Mumbai and JNPA are separate.
- Forecasts are visually distinct from history; missing values show "not available".
- No scores or rankings.
- Keep all attributions and caveats.
- No new npm dependencies without asking.
- Keyboard and reduced-motion support everywhere.
- After each step these must pass: npm run check:home && npm run lint && npm run build

Restraint is the premium signal. Fewer elements, larger type, more space, real data, one idea per screen. Start with the design rationale.
```
