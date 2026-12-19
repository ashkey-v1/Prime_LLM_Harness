# Design directions library

This is a curated decision guide, not a set of finished website templates. Combine a direction with the actual brief; never copy a specimen or existing site. The detailed style, page blueprint, stack, and motion references are loaded only after the user chooses a direction.

## How to offer choices

For a new website or a substantial visual redesign:

1. Understand the purpose, audience, content, and any explicit brand constraints from the brief.
2. Select **three or four genuinely different directions** from this library that suit the brief. Do not show all directions every time.
3. Present them before implementation. For each, give:
   - Name and one-sentence visual concept
   - Layout / page composition
   - Palette and typography character (do not invent brand colours if supplied)
   - Signature motion behaviour
   - Why it fits the brief
   - One trade-off, such as visual intensity, complexity, or performance cost
4. Recommend one direction and explain why in one sentence.
5. Ask the user to choose one, combine two, or ask PRIME to decide. Do not start creating or modifying project files until the user chooses, unless they explicitly asked PRIME to choose and proceed.
6. If the user already specified a style, reference, or complete visual direction, respect it and do not ask them to choose again.
7. For small changes to an existing site, do not interrupt with a design questionnaire. Preserve its current design unless the user asks for a redesign.

Do not present style names alone. The choice must describe a coherent visual and motion system. Keep the choice list concise and tailored to the project.

## Direction cards

### 1. Cinematic technology
- **Look:** Deep, controlled surfaces; large confident typography; precise grids; atmospheric gradients or restrained spectrum / particle artwork.
- **Layout:** Immersive hero, clear product or proposition, alternating feature compositions, strong proof and focused CTA.
- **Type:** Geometric or neo-grotesque sans; oversized headline with compact supporting copy.
- **Motion:** Staged hero entrance, subtle depth, section transitions, restrained parallax, crisp hover feedback.
- **Good for:** Technology, AI, engineering, hardware, conferences, premium digital products.
- **Trade-off:** Needs a strong hero visual; avoid turning every section into a cinematic effect.
- **Style references:** `styles/dark-first.md`, `styles/aurora.md`, `styles/glassmorphism.md`, `styles/kinetic-type.md`.
- **Page blueprint:** Product launch, SaaS, or event as appropriate.
- **Motion patterns:** `patterns/hero-load-sequence.md`, optionally `patterns/parallax-depth.md`.

### 2. Editorial luxury
- **Look:** Warm or restrained neutral palette, tactile imagery, generous whitespace, fine rules, deliberate asymmetry.
- **Layout:** Magazine-like hero, editorial image/text pairings, curated story sections, restrained footer.
- **Type:** Expressive serif display paired with a quiet sans-serif body.
- **Motion:** Slow image masks, gentle type reveals, subtle crossfades; no constant floating UI.
- **Good for:** Architecture, fashion, hospitality, culture, premium brands, personal studios.
- **Trade-off:** Requires high-quality imagery and disciplined copy; not ideal for dense feature comparison.
- **Style references:** `styles/editorial.md`, `styles/minimalism.md`, `styles/art-deco.md`.
- **Page blueprint:** Portfolio, agency, or product launch.
- **Motion patterns:** `patterns/mask-reveal.md`, `patterns/text-line-reveal.md`.

### 3. Swiss precision
- **Look:** Bright or neutral canvas, strict grid, strong alignment, limited accent colour, almost no decoration.
- **Layout:** Clear typographic hero, modular information sections, precise columns, compact navigation.
- **Type:** Neutral sans-serif, strong scale contrast, disciplined line lengths.
- **Motion:** Minimal transitions, purposeful state changes, subtle scroll reveals only where they aid hierarchy.
- **Good for:** Research, engineering, B2B, documentation, professional portfolios, institutions.
- **Trade-off:** Can feel too restrained without strong content and art direction.
- **Style references:** `styles/swiss.md`, `styles/flat.md`, `styles/minimalism.md`.
- **Page blueprint:** Documentation, portfolio, agency, or SaaS.
- **Motion patterns:** `patterns/section-colour-shift.md` only if it supports the story.

### 4. Bento product showcase
- **Look:** Modular cards, layered surfaces, clear feature hierarchy, expressive product screenshots or diagrams.
- **Layout:** Strong product hero followed by an asymmetric bento grid, feature details, use cases and CTA.
- **Type:** Clean sans-serif; compact labels and bold feature headlines.
- **Motion:** Card entrance choreography, hover depth, number counters only for verified metrics, gentle layout transitions.
- **Good for:** SaaS, developer tools, apps, AI products, product feature pages.
- **Trade-off:** Repetitive card grids are easy to make generic; vary card scale and content purpose.
- **Style references:** `styles/bento.md`, `styles/glassmorphism.md`, `styles/minimalism.md`.
- **Page blueprint:** SaaS or product launch.
- **Motion patterns:** `patterns/bento-motion.md`, `patterns/layout-reorder.md`.

### 5. Immersive 3D experience
- **Look:** One hero object or environment as the visual anchor; restrained supporting interface; depth and spatial composition.
- **Layout:** Full-bleed or split hero, object-led story sections, explanatory details, clear fallback content and CTA.
- **Type:** Simple high-contrast sans-serif so the 3D subject remains dominant.
- **Motion:** Pointer-or-scroll controlled object movement, camera transitions, controlled parallax.
- **Good for:** Physical products, automotive, architecture, hardware, creative campaigns, interactive storytelling.
- **Trade-off:** Highest performance and implementation cost; require a non-WebGL fallback and reduced-motion mode.
- **Style references:** `styles/immersive-3d.md`, `styles/dark-first.md`, `styles/minimalism.md`.
- **Page blueprint:** Product launch or portfolio.
- **Motion patterns:** `patterns/product-3d-scroll.md`, `patterns/pinned-scene-scrub.md`.
- **Stack:** Three.js only when actual 3D adds value; otherwise use CSS / SVG.

### 6. Kinetic typography
- **Look:** Type is the main graphic; large scale, cropping, overlap, rhythm, strong colour blocks or monochrome contrast.
- **Layout:** Bold typographic hero, short narrative sections, expressive transitions, clear information hierarchy.
- **Type:** Display face with deliberate weight and tracking contrast; body remains highly readable.
- **Motion:** Word/line reveals, variable timing, text morphs only when legible, scrolling type choreography.
- **Good for:** Creative studios, music, events, campaigns, portfolios, design-led launches.
- **Trade-off:** Can become difficult to read or inaccessible if every line animates.
- **Style references:** `styles/kinetic-type.md`, `styles/maximalism.md`, `styles/y2k.md`.
- **Page blueprint:** Event, portfolio, or agency.
- **Motion patterns:** `patterns/text-line-reveal.md`, `patterns/word-by-word-read.md`, `patterns/marquee.md`.

### 7. Playful neo-brutalist
- **Look:** Bold flat colours, thick borders, hard shadows, oversized labels, graphic stickers and deliberate asymmetry.
- **Layout:** Strong headline, chunky feature panels, clear action blocks, visual rhythm rather than a conventional corporate grid.
- **Type:** Heavy sans-serif display with plain readable body type.
- **Motion:** Snappy press states, short entrances, marquee or sticker movement.
- **Good for:** Creator products, student events, indie tools, youth brands, playful campaigns.
- **Trade-off:** Can look noisy quickly; restrict the palette and preserve readable contrast.
- **Style references:** `styles/neubrutalism.md`, `styles/brutalism.md`, `styles/memphis.md`.
- **Page blueprint:** Event, product launch, or creator portfolio.
- **Motion patterns:** `patterns/magnetic-button.md`, `patterns/marquee.md`.

### 8. Organic / atmospheric
- **Look:** Natural colour transitions, soft forms, subtle grain, layered imagery and spacious compositions.
- **Layout:** Image-led hero, flowing content sections, human or environmental storytelling, understated action areas.
- **Type:** Warm modern sans or restrained serif/sans pairing.
- **Motion:** Slow ambient drift, soft image reveals, organic shape movement, gentle scroll-linked transitions.
- **Good for:** Sustainability, wellness, education, travel, community and nature-oriented brands.
- **Trade-off:** Avoid vague gradients and decoration without meaning; content and imagery must carry the story.
- **Style references:** `styles/aurora.md`, `styles/grain.md`, `styles/editorial.md`, `styles/duotone.md`.
- **Page blueprint:** Agency, portfolio, event, or product launch.
- **Motion patterns:** `patterns/mask-reveal.md`, `patterns/section-colour-shift.md`.

## After the user chooses

1. Record the selected direction and any blend in `SPEC.md`, including why it suits the brief.
2. Choose the page blueprint based on the site's purpose; visual direction and information architecture are separate decisions.
3. Read the selected style references (normally one or two), the chosen stack guide, and at most one or two motion patterns.
4. Choose the lightest suitable implementation stack. Do not choose Three.js just because the user said "immersive".
5. Create original page structure, content, visual assets and motion. Use references as design guidance, not as page templates.
6. If the user asks for multiple design options as actual working previews, create small, clearly labelled concept previews only after they approve that additional work; do not duplicate the whole site three times by default.
