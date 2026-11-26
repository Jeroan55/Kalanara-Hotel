"""Crop, resize and convert downloaded photos for the website in one go.

File: scripts/prepare_photos.py

1. Download photos (Unsplash / Pexels) into a folder called `photos-in/` in the
   project folder, and name each one after the list below, e.g. `hero.jpg`,
   `room-deluxe.jpg`, `deluxe-room-1.jpg`, `pool.jpg`. JPG, PNG or WebP all work.
2. Run from the project folder:
       pip install pillow
       python scripts/prepare_photos.py
3. Each photo is cropped to the right shape (from the centre, or from the
   position given with --focus), resized, saved as WebP (quality 75) into the
   theme AND the prototype, and the script lists anything still missing.

Then update WordPress's copies:
       docker compose run --rm wpcli sh /scripts/refresh-photos.sh

Options:
    --in FOLDER            where your downloads are (default: photos-in)
    --focus NAME=X,Y       crop around a point instead of the centre, as
                           fractions of the photo (0,0 = top-left, 1,1 = bottom-right).
                           Example: --focus hero=0.3,0.5 keeps the left part.
                           Can be given several times.
"""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Run:  pip install pillow")

ROOT = Path(__file__).resolve().parent.parent
OUTPUTS = [ROOT / "wordpress/themes/kalanara/assets/images", ROOT / "frontend-prototype/images"]

# name in photos-in -> (path inside images/, width, height, what to look for)
PHOTOS = {
    "hero":                 ("hero.webp", 1920, 1080, "dark, moody hotel bedroom or lobby at night"),
    "intro":                ("intro.webp", 900, 1125, "hotel lobby lounge, wood, warm light (portrait)"),
    "story":                ("about/story.webp", 900, 1125, "boutique hotel reception or interior detail (portrait)"),
    "cta":                  ("cta.webp", 1600, 900, "hotel suite in the evening"),
    "room-deluxe":          ("room-deluxe.webp", 1200, 900, "Deluxe Room: king bed, city view (room card + room page)"),
    "room-executive":       ("room-executive.webp", 1200, 900, "Executive Suite: suite with a lounge/sofa (room card + room page)"),
    "room-family":          ("room-family.webp", 1200, 900, "Family Suite: room with twin/extra beds (room card + room page)"),
    "room-presidential":    ("room-presidential.webp", 1200, 900, "Presidential Suite: penthouse suite or terrace (room card + room page)"),
    "offer-weekend":        ("offer-weekend.webp", 800, 600, "breakfast in bed"),
    "offer-early":          ("offer-early.webp", 800, 600, "city sunrise from a rooftop"),
    "pool":                 ("facilities/pool.webp", 1000, 750, "rooftop pool, city skyline"),
    "restaurant":           ("facilities/restaurant.webp", 1000, 750, "hotel restaurant, evening"),
    "fitness":              ("facilities/fitness.webp", 1000, 750, "hotel gym"),
    "spa":                  ("facilities/spa.webp", 1000, 750, "spa treatment room"),
    "meetings":             ("facilities/meetings.webp", 1000, 750, "small meeting room"),
    "parking":              ("facilities/parking.webp", 1000, 750, "hotel entrance or driveway"),
    "wifi":                 ("facilities/wifi.webp", 1000, 750, "laptop on a lounge table"),
}
# Room-page galleries: shown on the static prototype's room pages only (WordPress room
# pages use the room-... photo above). Optional. Descriptions match the alt text.
GALLERY = {
    "deluxe-room": ["king bed, linen headboard, city-view window", "teak work desk beside the window",
                    "bathroom with stone walls and rain shower"],
    "executive-suite": ["lounge area with armchairs and a writing desk", "bedroom with king bed",
                        "bathroom with a soaking tub by the window"],
    "family-suite": ["king bed and two single beds in a connecting room", "sitting area with sofa and dining table",
                     "children's room with two single beds"],
    "presidential-suite": ["living room with skyline windows", "terrace overlooking the city at dusk",
                           "master bedroom with king bed"],
}
for slug, shots in GALLERY.items():
    for i, what in enumerate(shots, start=1):
        width, height = (1600, 1067) if i == 1 else (800, 600)
        PHOTOS[f"{slug}-{i}"] = (f"rooms/{slug}-{i}.webp", width, height, f"(prototype only) {what}")

EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")


def find_source(folder: Path, name: str) -> Path | None:
    for ext in EXTENSIONS:
        for candidate in (folder / f"{name}{ext}", folder / f"{name}{ext.upper()}"):
            if candidate.is_file():
                return candidate
    return None


def parse_focus(values: list[str]) -> dict[str, tuple[float, float]]:
    focus = {}
    for value in values:
        try:
            name, point = value.split("=", 1)
            x, y = (float(v) for v in point.split(","))
        except ValueError:
            sys.exit(f"--focus {value!r}: use NAME=X,Y, e.g. hero=0.3,0.5")
        if name not in PHOTOS or not (0 <= x <= 1 and 0 <= y <= 1):
            sys.exit(f"--focus {value!r}: unknown name or numbers outside 0-1")
        focus[name] = (x, y)
    return focus


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare website photos.")
    parser.add_argument("--in", dest="folder", default="photos-in")
    parser.add_argument("--focus", action="append", default=[])
    args = parser.parse_args()

    folder = (ROOT / args.folder) if not Path(args.folder).is_absolute() else Path(args.folder)
    if not folder.is_dir():
        sys.exit(f"Folder not found: {folder}\nCreate it and put your downloaded photos in it.")
    focus = parse_focus(args.focus)

    done, missing, small = 0, [], []
    for name, (target, width, height, what) in PHOTOS.items():
        source = find_source(folder, name)
        if source is None:
            missing.append(f"  {name:<22} {what}")
            continue
        with Image.open(source) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")  # respect phone rotation
            if img.width < width or img.height < height:
                small.append(f"  {name}: {img.width}x{img.height}, needs at least {width}x{height}")
            fitted = ImageOps.fit(img, (width, height), Image.LANCZOS,
                                  centering=focus.get(name, (0.5, 0.5)))
            for out_dir in OUTPUTS:
                out = out_dir / target
                out.parent.mkdir(parents=True, exist_ok=True)
                fitted.save(out, "WEBP", quality=75, method=6)
        done += 1
        print(f"OK  {name:<22} -> {target} ({width}x{height})")

    print(f"\n{done} of {len(PHOTOS)} photos prepared.")
    if small:
        print("\nThese were smaller than needed and were enlarged (may look soft):")
        print("\n".join(small))
    if missing:
        print("\nStill missing (the placeholders stay until you add them):")
        print("\n".join(missing))
    if done:
        print("\nNext: docker compose run --rm wpcli sh /scripts/refresh-photos.sh")


if __name__ == "__main__":
    main()
