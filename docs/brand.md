# Brand: Kalanara City Hotel (fictional)

> **Kalanara** is an invented name: *kala* (time) + *nara* (people). It means "time well spent among people". It is a fictional boutique hotel in a fictional district of Jakarta, created for a portfolio project.

## Positioning
A 48-room design-led city hotel for business travellers and weekend guests. It is calm and warm, an antidote to the city outside. The tone is premium but approachable, with confident, short sentences and no superlatives.

**Tagline:** *Slow down in the middle of the city.*

## Wordmark
`KALANARA` set in the display serif, uppercase, letter-spacing `0.2em`, with `CITY HOTEL` below in the sans at a small size, spacing `0.35em`. It is text-only, so no logo artwork is needed.

## Colour palette
Contrast ratios were checked against WCAG 2.1 (AA needs 4.5:1 for body text and 3:1 for large text of 24px+, or 18.7px+ bold).

| Token | Hex | Use | Contrast |
|---|---|---|---|
| `--ink` | `#1F1C19` | Body text, headings | 16.0 on paper ✅ |
| `--paper` | `#FAF8F5` | Page background | — |
| `--stone` | `#EFEAE2` | Alternate section background | ink 14.2 ✅ |
| `--night` | `#2B2724` | Footer, dark sections, overlays | paper text 14.0 ✅ |
| `--muted` | `#5E574F` | Secondary text, captions | 6.7 on paper ✅ |
| `--brass` | `#A8834F` | Decorative accents, rules, icons, **large** headings only | 3.3 on paper ⚠️ large text only |
| `--brass-deep` | `#7A5A2E` | Links, small accent text, primary button background | 6.0 on paper ✅; white text on it 6.3 ✅ |

**Rule:** small text is never set in `--brass`. Use `--brass-deep` instead. (The reference theme's small gold text on photos fails this check.) Text over photography always sits on a dark gradient overlay.

## Typography
- **Display:** *Cormorant Garamond* (serif), used for headings and the wordmark.
- **Body/UI:** *Jost* (geometric sans), used for text, navigation, buttons and forms. Navigation is uppercase with wide tracking, in the reference style.
- Both are open-licensed (SIL OFL). **They are self-hosted as `.woff2` files** rather than loaded from Google's CDN, which is faster and sends visitor IP addresses to no third party.
- Body text is 17–18px with line-height 1.6.

## Photography
- Warm, natural light; stone, wood, linen; uncluttered interiors; city views at dusk.
- Sources are free-licence libraries (Unsplash, Pexels). Each image's author and URL go in `docs/image-credits.md`.
- Images are exported as WebP/AVIF in several widths and served with `srcset` and `loading="lazy"`.

## Motion
Fade-and-rise on scroll (200–400 ms), a subtle image zoom on hover, and nothing else. All motion is disabled under `prefers-reduced-motion: reduce`.

## Room types (demo data)
| Room type | Guests | Beds | Size | From (IDR / night) |
|---|---|---|---|---|
| Deluxe Room | 2 | 1 king or 2 twin | 32 m² | 1,450,000 |
| Executive Suite | 2 | 1 king | 48 m² | 2,600,000 |
| Family Suite | 4 | 1 king + 2 single | 62 m² | 3,200,000 |
| Presidential Suite | 4 | 2 king | 120 m² | 9,500,000 |
