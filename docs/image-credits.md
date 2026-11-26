# Image credits and replacement guide

The project ships with generated **placeholder** images, each labelled "PHOTO PLACEHOLDER". Replace them with free-licence photos from **Unsplash** (unsplash.com) or **Pexels** (pexels.com). Both licences allow free use without attribution, but recording the source here is good practice, and lets anyone check the licence later.

## Choosing photos
- Pick a similar **warm, dark, evening** mood for all of them, so they match the site's colours.
- Jakarta or other Asian city skylines suit the hotel's concept.
- Avoid recognisable faces, another hotel's logo or name, and famous landmarks shot so closely that they suggest a real address.
- Download the **largest** size offered; the script crops and shrinks it.

## Preparing them (one command)
1. Create a folder `photos-in` in the project folder (it's git-ignored, so your original downloads aren't committed).
2. Save each download there, named as in the **Name** column below, with any of `.jpg`, `.png` or `.webp`, e.g. `hero.jpg`.
3. From the project folder:
   ```powershell
   pip install pillow
   python scripts/prepare_photos.py
   docker compose run --rm wpcli sh /scripts/refresh-photos.sh
   ```
   The first command crops each photo to the right shape from the centre, resizes it, saves it as WebP into **both** the theme and the prototype, and lists anything still missing. The second updates the copies in WordPress's Media Library. Then hard-refresh the browser (**Ctrl+F5**).

**If the crop cuts off the important part,** tell the script where to keep, as fractions of the photo's width and height:
```powershell
python scripts/prepare_photos.py --focus hero=0.3,0.5 --focus pool=0.5,0.8
```
`0.3,0.5` keeps the area 30 % from the left, halfway down. You can do just some photos now and the rest later: missing ones keep their placeholder.

## The photos
| Name | Saved as (`images/…`) | Size | What to look for |
|---|---|---|---|
| `hero` | hero.webp | 1920×1080 | dark, moody hotel bedroom or lobby at night |
| `intro` | intro.webp | 900×1125 | hotel lobby lounge, wood, warm light (portrait) |
| `story` | about/story.webp | 900×1125 | boutique hotel reception or interior detail (portrait) |
| `cta` | cta.webp | 1600×900 | hotel suite in the evening |
| `room-deluxe` | room-deluxe.webp | 1200×900 | Deluxe Room: king bed, city view (room card + room page) |
| `room-executive` | room-executive.webp | 1200×900 | Executive Suite: suite with a lounge/sofa (room card + room page) |
| `room-family` | room-family.webp | 1200×900 | Family Suite: room with twin/extra beds (room card + room page) |
| `room-presidential` | room-presidential.webp | 1200×900 | Presidential Suite: penthouse suite or terrace (room card + room page) |
| `offer-weekend` | offer-weekend.webp | 800×600 | breakfast in bed |
| `offer-early` | offer-early.webp | 800×600 | city sunrise from a rooftop |
| `pool` | facilities/pool.webp | 1000×750 | rooftop pool, city skyline |
| `restaurant` | facilities/restaurant.webp | 1000×750 | hotel restaurant, evening |
| `fitness` | facilities/fitness.webp | 1000×750 | hotel gym |
| `spa` | facilities/spa.webp | 1000×750 | spa treatment room |
| `meetings` | facilities/meetings.webp | 1000×750 | small meeting room |
| `parking` | facilities/parking.webp | 1000×750 | hotel entrance or driveway |
| `wifi` | facilities/wifi.webp | 1000×750 | laptop on a lounge table |
| `deluxe-room-1` | rooms/deluxe-room-1.webp | 1600×1067 | (prototype only) king bed, linen headboard, city-view window |
| `deluxe-room-2` | rooms/deluxe-room-2.webp | 800×600 | (prototype only) teak work desk beside the window |
| `deluxe-room-3` | rooms/deluxe-room-3.webp | 800×600 | (prototype only) bathroom with stone walls and rain shower |
| `executive-suite-1` | rooms/executive-suite-1.webp | 1600×1067 | (prototype only) lounge area with armchairs and a writing desk |
| `executive-suite-2` | rooms/executive-suite-2.webp | 800×600 | (prototype only) bedroom with king bed |
| `executive-suite-3` | rooms/executive-suite-3.webp | 800×600 | (prototype only) bathroom with a soaking tub by the window |
| `family-suite-1` | rooms/family-suite-1.webp | 1600×1067 | (prototype only) king bed and two single beds in a connecting room |
| `family-suite-2` | rooms/family-suite-2.webp | 800×600 | (prototype only) sitting area with sofa and dining table |
| `family-suite-3` | rooms/family-suite-3.webp | 800×600 | (prototype only) children's room with two single beds |
| `presidential-suite-1` | rooms/presidential-suite-1.webp | 1600×1067 | (prototype only) living room with skyline windows |
| `presidential-suite-2` | rooms/presidential-suite-2.webp | 800×600 | (prototype only) terrace overlooking the city at dusk |
| `presidential-suite-3` | rooms/presidential-suite-3.webp | 800×600 | (prototype only) master bedroom with king bed |

**On the WordPress site** the first 17 are used. The 12 `…-1/2/3` room gallery photos appear only on the static prototype's room pages, so they're optional.

## Credits
Fill in one row per photo you use.

| File | Photographer | Source URL | Licence |
|---|---|---|---|
| hero.webp | | | |
| intro.webp | | | |
| about/story.webp | | | |
| cta.webp | | | |
| room-deluxe.webp | | | |
| room-executive.webp | | | |
| room-family.webp | | | |
| room-presidential.webp | | | |
| offer-weekend.webp | | | |
| offer-early.webp | | | |
| facilities/pool.webp | | | |
| facilities/restaurant.webp | | | |
| facilities/fitness.webp | | | |
| facilities/spa.webp | | | |
| facilities/meetings.webp | | | |
| facilities/parking.webp | | | |
| facilities/wifi.webp | | | |
| rooms/deluxe-room-1.webp | | | |
| rooms/deluxe-room-2.webp | | | |
| rooms/deluxe-room-3.webp | | | |
| rooms/executive-suite-1.webp | | | |
| rooms/executive-suite-2.webp | | | |
| rooms/executive-suite-3.webp | | | |
| rooms/family-suite-1.webp | | | |
| rooms/family-suite-2.webp | | | |
| rooms/family-suite-3.webp | | | |
| rooms/presidential-suite-1.webp | | | |
| rooms/presidential-suite-2.webp | | | |
| rooms/presidential-suite-3.webp | | | |
