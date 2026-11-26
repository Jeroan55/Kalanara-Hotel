# Screenshots and demo video

The main README shows the images in this folder. Take them from **your running site**, after adding real photos and fonts (see "Before you start").

## Before you start
1. **Photos:** download free photos from Unsplash or Pexels into a `photos-in` folder, then run `python scripts/prepare_photos.py` and the `refresh-photos.sh` command. The full list, names and steps are in `docs/image-credits.md`.
2. **Fonts:** add the `.woff2` files (see `wordpress/themes/kalanara/assets/fonts/README.md`).
3. **Demo data only.** Use the seeded guests or invent new ones. Never show a real person's name, email or phone number.

## How to take a clean screenshot (Chrome)
1. Press **F12**, then **Ctrl+Shift+M** (device toolbar). Choose **Responsive** and type **1440 × 900** (desktop) or pick **iPhone 12 Pro** (mobile).
2. Press **Ctrl+Shift+P**, type **screenshot** and choose **Capture screenshot** (just what's visible) or **Capture full size screenshot** (the whole page).
3. Rename the downloaded file to the name below and save it in this folder (`docs/screenshots/`).

This gives the same size every time and leaves out your tabs, bookmarks and address bar.

## Shot list
| File | Page | What to show |
|---|---|---|
| `home.png` | http://localhost:8888 | Desktop, visible area only: hero with the booking bar |
| `rooms.png` | /rooms/ | Desktop: room cards with live prices from the API |
| `room-detail.png` | /rooms/deluxe-room/ | Desktop: photo, facts and the booking widget |
| `booking.png` | /book/ | Desktop: search results after **Check availability**, then the guest form |
| `confirmation.png` | /confirmation/ | Desktop: booking reference and **Pending** status |
| `mobile.png` | homepage | iPhone 12 Pro: menu open, or the room list |
| `dashboard.png` | http://localhost:8081 | Desktop: overview with numbers and charts |
| `reservations.png` | dashboard → Reservations | Desktop: list with one reservation open |
| `wp-editor.png` | WordPress admin → edit the Home page | Gutenberg with the Kalanara patterns panel open |
| `api-docs.png` | http://localhost:8000/api/docs | Swagger UI with the endpoint list |

Keep each file under about 1 MB: Chrome's PNGs usually are. If one isn't, open it in https://squoosh.app and save it as PNG with **OxiPNG** turned on.

## Demo video (60–90 seconds)
**Record:** Windows 11 **Snipping Tool → Record** (the video camera icon) captures one area of the screen. Hide the bookmarks bar first (**Ctrl+Shift+B**).

**Script:**
1. Homepage, then scroll once (5 s).
2. Booking bar: pick dates and 2 guests, then **Check availability** (10 s).
3. Pick a room, fill the form with a made-up guest, **Request reservation** (20 s).
4. The confirmation page shows the reference and **Pending** (5 s).
5. Staff dashboard: log in, search that reference, open it, **Confirm** (20 s).
6. Dashboard overview: the numbers include the new booking (5 s).
7. Optional: change a room price in the dashboard, click **Refresh booking data** in the WordPress admin bar, and show the new price on the room page (15 s).

**Shrink and share:** GitHub accepts videos up to **10 MB** on free accounts. In **Clipchamp** (built into Windows 11), trim the clip and export at **720p**; a 90-second screen recording is usually 5–10 MB. Then, on github.com, edit `README.md`, drag the `.mp4` into the editor where the `<!-- DEMO VIDEO -->` comment is, and commit. GitHub hosts the file and the video plays inside the README. Don't commit the `.mp4` to the repository itself.
