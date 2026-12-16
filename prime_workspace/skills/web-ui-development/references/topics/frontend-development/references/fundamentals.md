# Frontend Fundamentals

## Browser rendering model
The browser parses HTML into a DOM and CSS into style/layout/paint work, then composites layers. Structural, style and scripting changes can trigger different costs. Prefer normal document flow and modern layout primitives; avoid unnecessary forced layout reads/writes in tight loops.

## Layout decisions
- Use Grid for two-dimensional page/section composition and Flexbox for one-dimensional alignment.
- Use intrinsic sizing, min/max constraints and fluid units before fixed dimensions.
- Set media dimensions or aspect ratios to prevent layout shifts.
- Use breakpoints when content or interaction stops working—not to target a device brand.
- Reserve absolute positioning for overlays and deliberate local composition, not the main page skeleton.

## CSS architecture
Keep styles scoped to components or clear page regions. Prefer design tokens/custom properties for repeated color, spacing, typography and radius roles. Avoid global selector leakage, specificity wars and broad !important patches. Check inheritance and cascade before adding overrides.

## State and interaction
Represent each meaningful UI state explicitly. Async actions need pending, success and failure feedback; prevent duplicate submissions and stale responses. Preserve entered values when an operation fails. Prefer native controls and platform behavior when they meet the requirement.

## Asset and loading strategy
Use appropriate image dimensions/formats, responsive sources and intentional loading priority. Lazy-load below-the-fold media, not the main content image by default. Load fonts deliberately and provide sensible fallbacks. Avoid shipping large libraries for small effects.

## Debugging sequence
Reproduce → inspect DOM/computed style/network/console → isolate the responsible layer → state a testable hypothesis → make a focused change → rerun the reproduction and nearby regression checks. Avoid arbitrary z-index, timeout or !important fixes without identifying the cause.
