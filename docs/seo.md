# SEO implementation

How each item in the project specification (section 10) is covered, and where to check it.

| Requirement | Implementation | Where to check |
|---|---|---|
| Semantic HTML | `<header>`, `<nav>`, `<main>`, `<article>`, `<section aria-labelledby>`, `<address>`, `<figure>`, `<time>` in the theme templates | View source of any page |
| Descriptive page titles | Yoast templates, e.g. `Deluxe Room \| Boutique hotel room in Jakarta \| Kalanara City Hotel`; the homepage has a hand-written title | Browser tab; Yoast panel |
| Meta descriptions | Yoast; falls back to the page/room/post **excerpt**; the homepage and rooms archive have hand-written ones | View source → `<meta name="description">` |
| Heading hierarchy | Exactly one `<h1>` per page (page title); sections use `<h2>`, cards `<h3>` | HeadingsMap browser extension |
| Image alt text | Required in the editor guide; set for all demo images; decorative images use `alt=""` | Media Library |
| Human-readable URLs | `/%postname%/` permalinks: `/rooms/deluxe-room/`, `/exploring-local-attractions/` | Address bar |
| XML sitemap | Yoast: `/sitemap_index.xml` (pages, posts, rooms, categories) | Open the URL |
| robots.txt | WordPress + Yoast, plus a rule that stops crawling of availability searches (`/*?*check_in=`) | `/robots.txt` |
| Canonical URLs | Yoast `<link rel="canonical">`; `/rooms/?check_in=…` points to `/rooms/` | View source |
| Open Graph | Yoast `og:title`, `og:description`, `og:image` (hotel photo by default) | https://www.opengraph.xyz |
| Internal linking | Navigation, footer, room cards, "You might also like", links inside articles | — |
| Image optimisation | WebP; WordPress generates `srcset` sizes; `loading="lazy"` below the fold; the first large image gets `fetchpriority="high"` | Lighthouse |
| Structured data | `Hotel` on the homepage; `HotelRoom` + `Offer` (price per night from the booking API) on room pages; Yoast adds `WebSite` / `WebPage` / `BreadcrumbList` | https://validator.schema.org |
| Keywords used naturally | "boutique hotel Jakarta", "rooftop pool", room names; no keyword stuffing | — |

## Decisions worth knowing
- **No review stars in structured data.** The reviews on this demo site are fictional. Marking up invented reviews breaks Google's guidelines and can get a site penalised.
- **Booking pages: `noindex`, not blocked in robots.txt.** If a page is blocked in robots.txt, Google can't crawl it, so it never sees the `noindex` tag. It could then still list the bare URL. Blocking is used only for parameter URLs that have a canonical.
- **Search engines are discouraged during development** (*Settings → Reading*). Switch this off if the site is ever published (ADR-014).
- **Prices in structured data come live from the API**, so they can't disagree with the price on the page.

## Testing
1. **Rich results:** paste a page URL (the live site) or its HTML into https://search.google.com/test/rich-results
2. **Lighthouse:** Chrome DevTools → Lighthouse → *SEO* and *Performance*.
3. **Sitemap:** after launch, submit `/sitemap_index.xml` in Google Search Console.
