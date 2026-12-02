# 03 · LCARS design tokens

LCARS look is **[Decided]**. Everything here is **[Proposed]** for Arcadia to tune.

- **Source:** `design/tokens.json`. **Built:** `design/tokens.css` via `python tools/build_tokens.py` (CI fails if the CSS is stale or a contrast check fails).
- **Preview:** open `design/preview.html` in a browser; the pill button steps through every era.
- **Shared across the stack:** `tokens.json` is the one place LCARS colours are defined. The same build writes `design/obsidian/lcars-eras.css` for the Carrington Codex (Obsidian), mapping its colour names to frame tokens under `targets.obsidian`. ASTRA and the Oracle are to read the same tokens next.

## Fonts (all SIL Open Font License, free to self-host)

| Role | Font | Why |
|---|---|---|
| Display: labels, headers, buttons | **Antonio** | Tall condensed sans in the LCARS style. Fallbacks: Oswald, Arial Narrow. |
| Body: long reading | **Atkinson Hyperlegible** | Built for legibility; the condensed display face is tiring for paragraphs. |
| Mono: stardates, registries, stat blocks | **JetBrains Mono** | Clear digits. |

Self-host the font files in the app (homelab, no calls out to Google). The preview page loads them from Google Fonts only for convenience.

No franchise logos, insignia or artwork anywhere. Colour names in the tokens are our own (`frame-1`...), not trademarked names.

## Eras

| Era | Use | Shape |
|---|---|---|
| `tng` (default) | Everything unless a scene says otherwise | Elbows (64px outer radius), pill buttons, black gaps between colour blocks |
| `tos` | 2250s-2260s scenes | Plain rectangular panels, primary colours, no elbows. **[Guess] palette.** |
| `voyager` | Late 24th century | TNG shapes; warmer oranges, deeper violets and blues. Fan approximation. **[Proposed]** |
| `cerritos` | 2380s | TNG shapes; brighter, more saturated blocks. Fan approximation. **[Proposed]** |
| `titan` | 2400s | TNG shapes; steel blues with cyan and amber. Fan approximation. **[Proposed]** |
| `redalert` | Alert mode, not a period | Every frame red; apps may pulse it. **[Proposed]** |

Every era has `frame-1`...`frame-6` plus `accent`: frame-5 is a gold, frame-6 a muted red frame (not the alert red). Four colours from the Obsidian snippet were lightened to pass black-text contrast (Voyager frame-6, Titan frame-3, Red alert frame-2 and frame-3); each says so in `tokens.json`.

Switch with `data-era="tos"` on any element; tokens cascade. More eras are just another block in `tokens.json`. Whether to have one style or several is still **[Open]**.

## Status colours

One chip colour per status, same in every era, black text on all of them (contrast ≥ 9:1). Shown in the preview.

## Contrast and access

Checked on every build: body text ≥ 7:1 on background and panels (WCAG AAA, for long reading), muted text and text on frame colours ≥ 4.5:1, focus ring ≥ 3:1. Current lowest is Red alert frame-3 at 4.62:1, then TOS red at 4.86:1. Keyboard: every module button is a real button with a visible focus ring. iPad: layout is a two-column grid that collapses below ~700px (to build in Phase 2).
