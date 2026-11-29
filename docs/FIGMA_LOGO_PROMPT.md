# PropManager logo — Figma / AI prompt

Use the prompt below in Figma (FigJam AI, a logo plugin, or any image/model
tool that accepts text prompts), then refine the vectors in Figma. The existing
in-app mark is described first so any new artwork stays recognisable.

## Current mark (source of truth)

`src/main.js` renders this inline SVG as `brandGlyph()`:

```html
<svg viewBox="0 0 36 36">
  <path d="M6.5 16.2 18 7l11.5 9.2v13.3H6.5V16.2Z"/>          <!-- house -->
  <path d="M12.2 29.5V17.8h11.6v11.7M4.5 29.5h27"/>            <!-- door + ground -->
  <path d="M25.4 12.7h2.8v3.1"/>                                <!-- small chimney notch -->
  <circle cx="21.5" cy="23.5" r=".85"/>                         <!-- tiny detail dot -->
</svg>
```

It sits in a 34×34 rounded square (radius 11) filled with deep green, drawn in
white stroke. The wordmark is lowercase: **prop** in regular weight and
**manager** in bold, in Manrope, with a subtle negative letter-spacing.

## Ready-to-paste prompt

> Design a modern, minimal brand identity for **PropManager**, a calm property
> care and rental-maintenance platform. Create a logo system, not just one
> image.
>
> **Core symbol:** a single-line geometric house outline with a gently pitched
> roof, an open doorway, a short ground line, a small angular chimney notch on
> the upper right, and one tiny circular detail inside. Draw it with a thin,
> even, rounded stroke (about 1.5 px at 36 px) on a transparent background. It
> should read as "a home being looked after", not as a generic real-estate icon.
>
> **Wordmark:** lowercase "propmanager" set in Manrope (or a close geometric
> sans). "prop" in medium weight, "manager" in bold, tight letter-spacing, with
> the two parts visually joined but distinguishable by weight.
>
> **Colour palette:** primary deep green `#365F53`, darker green `#294B42`,
> warm off-white `#FAFEF9`, soft sage `#E6EEE8`, and a single accent amber
> `#B5884F` used only for the tiny detail dot or a small highlight. No
> gradients, no 3D, no shadows, no photographic texture.
>
> **Personality:** thoughtful, reassuring, precise, human. Quiet confidence
> rather than corporate gloss. Plenty of negative space. Flat vector, crisp
> edges, scalable to a 16 px favicon.
>
> **Deliverables — please lay these out as separate artboards in Figma:**
> 1. Primary horizontal lockup (symbol + wordmark).
> 2. Stacked lockup (symbol above wordmark) for mobile and app icons.
> 3. Symbol-only monogram in a rounded square tile (green background, white
>    mark), plus a white-mark-on-dark variant.
> 4. Favicon at 16, 32 and 64 px — simplify the mark, drop the dot if needed.
> 5. Monochrome black and white versions.
> 6. A small "clear space" diagram using the symbol's door width as the unit,
>    and a minimum-size note (24 px for the symbol, 90 px for the lockup).
>
> **Avoid:** keys, buildings/skyscrapers, handshakes, shields, coins, speech
> bubbles, people silhouettes, serif type, bevels, drop shadows, and busy
> decoration. Do not spell the name with a capital P or a space.

## Figma setup notes

- Use **Frame → 36×36** for the symbol grid and **120×36** for the lockup; keep
  the house centred on the mathematical centre, not the optical centre of the
  roofline.
- Set stroke alignment to centre and cap/join to round.
- Export the symbol as SVG with `currentColor` so it can inherit the app's
  theme (`--green` in `src/styles.css`).
- Name layers clearly: `mark/house`, `mark/door`, `mark/ground`, `mark/chimney`,
  `mark/detail-dot`, `wordmark/prop`, `wordmark/manager`.
- The app already switches between several colour themes; export both a
  green-on-light and a light-on-dark version so the mark works in all of them.

## Where the logo is used

| Context | Asset |
| --- | --- |
| Sidebar and top navigation | 34×34 rounded tile + full wordmark |
| Landing hero and footer | Large symbol + wordmark lockup |
| Browser tab | 16/32 px favicon (symbol only) |
| Email / documents | Monochrome lockup |
| PWA manifest | Rounded-square app icon, symbol only |
