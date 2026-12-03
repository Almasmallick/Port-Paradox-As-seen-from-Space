# Asset prompts: Gemini images and a Leonardo AI video

These assets are **illustrations, never evidence**. Every one is credited on the site as "AI-generated illustration (Gemini / Leonardo AI)".

## Three rules for every prompt
1. **No maps of India and no recognisable coastline.** AI image models draw India's borders wrongly, including Jammu and Kashmir and Ladakh. The site already has the real, licensed boundary. Generated images show open ocean, texture or abstract infrastructure only.
2. **No text, numbers, logos, flags, ship names or people.** All data comes from the site's real data.
3. **Palette locked:** abyss #06101C, deep navy #0B1B2E, survey white #ECF0F2, AIS cyan #3FD0C9 (sparing), sodium amber #F2A93B (very sparing).

Before publishing, check Gemini's and Leonardo's current terms for commercial and public use. Keep the prompt and the generation date for each file.

## File specs (for Google AI Studio)

| File | Where it goes | Size and format |
|---|---|---|
| `hero_orbit_night.webp` | Homepage hero background behind the real coastline SVG | 2560×1440, WebP, 400 KB or less |
| `hero_orbit_loop.mp4` / `.webm` + `hero_orbit_poster.webp` | Optional hero video (replaces the still when motion is allowed) | 1920×1080, 6–8 s seamless loop, 4 MB or less, muted |
| `texture_bathymetry.webp` | Section and chapter-opener background texture (opacity 10–20%) | 2400×1600, WebP, 250 KB or less, tileable |
| `texture_survey_paper.webp` | Light "paper" sections (methodology, ledger) | 2400×1600, WebP, 200 KB or less, tileable |
| `opener_quay_linework.webp` | Chapter opener for Ports and Exhibits | 2400×1000, WebP or transparent PNG |
| `opener_ledger_still.webp` | Chapter opener for the Finance and Mumbai exhibits | 2400×1000, WebP |
| `opener_horizon_dawn.webp` | Chapter opener for Outlook and Future Readiness | 2400×1000, WebP |
| `og_share_card.png` | Social share image (title added later in code, not by AI) | 1200×630, PNG |

Put the finished files in `website/public/media/`. Image and video files there pass the release guard; document files (pdf, pptx, docx, xlsx, csv, json) would need approval.

---

## Gemini image prompts

### 1. `hero_orbit_night`: the signature hero background
```
Ultra-high-resolution view of a dark ocean at night seen from low Earth orbit, open water only, no land, no coastline, no islands. Deep abyssal navy (#06101C) fading to slightly lighter navy (#0B1B2E) toward the top. Faint, thin, luminous cyan (#3FD0C9) lines tracing ship routes across the water, like long-exposure AIS ship tracks: a few sparse lines, gently curved, converging toward the right edge of the frame. A very subtle film grain. Calm, restrained, cartographic, scientific atmosphere. Composition: the left 45% of the frame nearly empty and dark (space for a large headline), the detail concentrated on the right. No text, no numbers, no logos, no ships visible, no glow blobs, no stars, no lens flare, no purple, no neon. Photographic realism mixed with technical-chart precision. 16:9.
```

### 2. `texture_bathymetry`: depth-contour texture
```
Seamless tileable texture of bathymetric depth-contour lines, like a nautical chart's isobaths: thin monoline curves (1 px feel) in muted cyan (#3FD0C9 at low opacity) on a flat deep navy background (#0B1B2E). Organic, irregular contour spacing, with some areas dense and some open. No numbers, no labels, no land, no compass rose, no grid, no gradient glow. Flat, minimal, engraved precision. Even lighting, edges tile seamlessly. 3:2.
```

### 3. `texture_survey_paper`: light paper texture
```
Seamless tileable texture of cool survey-paper, very subtle: off-white with a faint blue-grey cast (#ECF0F2), extremely fine paper fibre, a barely visible millimetre survey grid in pale blue-grey at 5% opacity. Clean, archival, scientific. No stains, no yellowing, no folds, no text, no vignette. Flat even lighting. 3:2.
```

### 4. `opener_quay_linework`: port infrastructure as technical drawing
```
Technical engineering line drawing of a generic container quay: a row of three ship-to-shore gantry cranes and a stretch of quay wall with bollards, drawn in thin precise monoline strokes in survey white (#ECF0F2) on a deep navy background (#06101C), like an engineer's elevation drawing or a blueprint. Side elevation, orthographic, no perspective distortion. Subtle construction lines and dimension ticks without any numbers or text. Generous empty space on the left third. No ships, no people, no logos, no colour fills, no shading, no glow. Minimal, elegant, archival. 12:5.
```

### 5. `opener_ledger_still`: the ledger (finance chapters)
```
Close, top-down still life of an open archival ledger book on a dark navy surface, pages in cool off-white, columns of ruled lines with faint handwritten-style marks that are deliberately unreadable (no legible numbers or words). One thin cyan ribbon bookmark. Soft directional light from the upper left, long gentle shadows, shallow depth of field. Muted, serious, investigative mood. Lots of dark negative space on the right half. No text, no currency symbols, no logos, no hands, no coffee cups, no clutter. Photographic. 12:5.
```

### 6. `opener_horizon_dawn`: the outlook (2030, 2047, future)
```
Minimal seascape at first light: a flat, calm open sea meeting the horizon, sky graded from deep navy (#0B1B2E) at the top to a thin band of sodium amber (#F2A93B) just above the horizon line, sea a darker navy with a faint path of reflected light. Vast negative space, horizon placed on the lower third. No land, no ships, no birds, no sun disc, no clouds, no text. Quiet, contemplative, editorial photography. 12:5.
```

### 7. `og_share_card`: background for the social share card
```
Dark editorial background for a social share card: deep navy (#06101C) with a very faint bathymetric contour texture in cyan at 10% opacity on the right half, and a thin horizontal hairline in survey white across the lower third. Left 60% clean and dark for text that will be added later in code. No text, no logos, no maps, no glow. 1.91:1.
```

**Gemini tips**
- Generate 3–4 variants per prompt and pick the calmest one.
- If an image adds land, text or ships, regenerate with "open ocean only, absolutely no land, no text" at the start of the prompt.
- Export the highest resolution, then compress to WebP (for example with Squoosh) to meet the size limits.

---

## Leonardo AI video prompt

### 8. `hero_orbit_loop`: start from the chosen `hero_orbit_night` image (image-to-video)
```
Image-to-video, 6–8 seconds, seamless loop, locked-off camera (no zoom, no pan, no rotation). Animate only: the thin cyan ship-track lines slowly extend and fade along their existing paths, like ships moving across the night ocean; an extremely subtle shimmer on the water surface. Motion is slow, calm and continuous, with no sudden changes. Keep the left 45% dark and still for the headline. No new objects, no land appearing, no text, no flashes, no light bursts, no particles, no colour shift. Cinematic, restrained, scientific. Output 1920×1080, 24 fps.
```

**After export:**
- Trim to a perfect loop.
- Export MP4 (H.264) and WebM (VP9), each 4 MB or less, with a WebP poster from the first frame.

**How Google AI Studio must use the video:**
```html
<video autoplay muted loop playsinline poster="/media/hero_orbit_poster.webp">
  <source src="/media/hero_orbit_loop.webm" type="video/webm">
  <source src="/media/hero_orbit_loop.mp4" type="video/mp4">
</video>
```
- Include a visible pause button.
- Under `prefers-reduced-motion: reduce`, show only the poster image.
- Never let the video load before the headline is readable: use `preload="none"` and the poster image as the LCP element.

---

## Credit line (add to the site footer and `/data#credits`)
> Atmospheric images and the hero video are AI-generated illustrations (Google Gemini, Leonardo AI), created for this project. They do not depict real places or data. All maps, numbers and charts come from the sources listed on the Data and methodology page.
