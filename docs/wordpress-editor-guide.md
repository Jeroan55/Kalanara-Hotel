# WordPress editor guide: Kalanara City Hotel

How hotel staff keep the website up to date. No code is needed for anything in this guide.

**Log in:** `https://<your-site>/wp-admin` (locally: http://localhost:8888/wp-admin)

> **Two systems, one website.** WordPress holds the *words and photos*. The **staff dashboard** holds the *business facts*: prices, room capacity, beds, amenities, availability and bookings. If you're looking for a price in WordPress, it isn't there: change it in the staff dashboard under **Rooms → Edit**.

---

## Pages

**Pages → All pages → click a page.** Pages are built from *blocks* (headings, paragraphs, images, sections).

| Task | How |
|---|---|
| Change text | Click the text and type. Click **Update** (top right) when done. |
| Replace a photo | Click the image → **Replace** in the toolbar → choose from the Media Library or upload. Always fill in **Alternative text** (describe the photo for blind visitors and Google). |
| Add a designed section | Click **+** (top left) → **Patterns** → **Kalanara sections**, e.g. "Guest reviews" or "Call to action on photo". Then edit its text. |
| Move a section | Select it, then use the ↑ ↓ arrows in the block toolbar, or the **List view** (≡ icon). |
| Lead text under the page title | Right sidebar → **Excerpt**. |
| Undo a mistake | Ctrl+Z, or right sidebar → **Revisions** to restore an earlier version. |

**Don't delete blocks named "Shortcode"** (they show text like `[kalanara_booking_bar]`). These are the live parts: booking search, room cards, offers and the contact form.

## Rooms

**Rooms → All rooms.** The **Booking system** column shows each room's live price. If it shows ⚠ *Not linked*, the page isn't connected to a room type.

When editing a room:
- **Title, text, featured image:** what guests read on the room page.
- **Excerpt:** the short description on room cards and in Google results.
- **Sidebar → Booking system:** choose which room type this page sells, its outlook (e.g. "City view") and up to 3 highlights.
- **Sidebar → Order:** the position in room lists (1 first).

New prices appear on the website within 5 minutes. To see them straight away, click **Refresh booking data** in the black admin bar.

## Offers

**Offers → Add offer.** Title = offer name, **Excerpt** = description, **Featured image** = photo. Under *Offer details*, add a label (e.g. "Weekends"), small print and a link. To remove an offer, move it to **Trash**. Offers appear automatically on the homepage.

## Journal (blog)

**Posts → Add new.** Write the article, choose a **Category** (Local guide, Stay, Offers), set a **Featured image** and an **Excerpt**, then **Publish**. To schedule an article for later, click **Publish → Immediately** and pick a date.

## Menus and contact details

- **Menus:** *Appearance → Menus*. Choose *Primary* (top navigation) or *Footer*, then add, remove or drag items.
- **Address, phone, emails, social links:** *Appearance → Customize → Hotel details*. They update the footer and the Contact page everywhere at once.
- **Contact form messages:** *Flamingo → Inbound Messages*. The form fields themselves are under *Contact → Contact Forms*.

---

## SEO: being found on Google (Yoast SEO)

Every page, room and article has a **Yoast SEO** panel below the editor.

| Field | What to write | Example |
|---|---|---|
| **Focus keyphrase** | The search phrase this page should rank for | `boutique hotel Jakarta` |
| **SEO title** | Up to ~60 characters, the keyphrase near the start | `Deluxe Room with City View \| Kalanara City Hotel` |
| **Meta description** | 120–155 characters: what's on the page and why to click | `Quiet 32 m² room with king bed, rain shower and city views, 10 minutes from the CBD. Book direct for our best rate.` |
| **Slug** (URL) | Short, lowercase, hyphens | `deluxe-room` |

If the meta description is empty, the page's **Excerpt** is used, so always write an excerpt.

**Good habits that matter more than any plugin setting:**
1. **One H1 per page:** the page title. Use *Heading 2* for sections and *Heading 3* inside them. Never skip levels just for bigger text.
2. **Alt text on every image** describes what's in it ("Rooftop pool at sunrise overlooking the city"), not "image1".
3. **Link related pages:** a Journal article about the spa should link to the Facilities page and a room page.
4. **Write for guests, not robots.** Use the keyphrase naturally, once in the title and a couple of times in the text. Repeating it more ("keyword stuffing") hurts rankings.
5. **Compress photos before uploading:** WebP, under ~300 KB, about 2000 px wide for full-width photos (https://squoosh.app).

**Site-wide SEO settings** (title format, social sharing image, organisation name) are under *Yoast SEO → Settings*. The setup script configured these, so they rarely need changing.

**Before the site goes live:** *Settings → Reading* → untick **"Discourage search engines from indexing this site"**. It's ticked during development on purpose.

---

## Who can do what

| Role | Can do |
|---|---|
| **Administrator** | Everything, including plugins, users and settings. Give this to as few people as possible. |
| **Editor** | All pages, rooms, offers, posts and menus. *The right role for marketing staff.* |
| **Author** | Write and publish their own Journal posts only. |

Create accounts under *Users → Add new*. Every person gets their own account, so never share logins.
