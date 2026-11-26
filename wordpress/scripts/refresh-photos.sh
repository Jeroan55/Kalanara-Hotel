#!/bin/sh
# Put your real photos into WordPress after replacing the placeholder files.
# File: wordpress/scripts/refresh-photos.sh
#
# setup.sh imported the theme's placeholder images into the Media Library once.
# Swapping the files in wordpress/themes/kalanara/assets/images/ doesn't change
# those copies, so this script copies each new file over its Media Library copy,
# regenerates the resized versions, and removes "(placeholder photo)" from the
# titles and alt text. Pages keep pointing at the same URLs, so nothing else changes.
#
# Run from the project folder (safe to run again):
#   docker compose run --rm wpcli sh /scripts/refresh-photos.sh
set -eu

THEME_DIR=/var/www/html/wp-content/themes/kalanara
updated=""

# Same keys and files as setup.sh ("key:file in assets/images").
for pair in hero:hero.webp intro:intro.webp cta:cta.webp story:about/story.webp \
            facility-pool:facilities/pool.webp facility-restaurant:facilities/restaurant.webp \
            facility-fitness:facilities/fitness.webp facility-spa:facilities/spa.webp \
            facility-meetings:facilities/meetings.webp facility-parking:facilities/parking.webp \
            facility-wifi:facilities/wifi.webp offer-weekend:offer-weekend.webp offer-early:offer-early.webp \
            room-deluxe-room:room-deluxe.webp room-executive-suite:room-executive.webp \
            room-family-suite:room-family.webp room-presidential-suite:room-presidential.webp; do
  key=${pair%%:*}
  src="$THEME_DIR/assets/images/${pair#*:}"
  id=$(wp option get "kalanara_media_$key" 2>/dev/null || true)
  if [ -z "$id" ]; then
    echo "skip  $key (not imported yet: run setup.sh first)"
    continue
  fi
  dest=$(wp eval "echo get_attached_file($id, true);")
  if [ -z "$dest" ] || [ ! -f "$src" ]; then
    echo "skip  $key (file missing)"
    continue
  fi
  if cmp -s "$src" "$dest"; then
    echo "same  $key"
  else
    cp "$src" "$dest"
    echo "copy  $key -> ${dest#/var/www/html/}"
  fi
  # Drop the "(placeholder photo)" note from the title and alt text
  title=$(wp post get "$id" --field=post_title)
  case "$title" in *" (placeholder photo)")
    wp post update "$id" --post_title="${title% (placeholder photo)}" >/dev/null ;;
  esac
  alt=$(wp post meta get "$id" _wp_attachment_image_alt 2>/dev/null || true)
  case "$alt" in *" (placeholder photo)")
    wp post meta update "$id" _wp_attachment_image_alt "${alt% (placeholder photo)}" >/dev/null ;;
  esac
  updated="$updated $id"
done

if [ -n "$updated" ]; then
  # Rebuild the smaller sizes WordPress made from the old files
  # shellcheck disable=SC2086  # word splitting of the ID list is intended
  wp media regenerate $updated --yes
fi
wp cache flush >/dev/null 2>&1 || true
echo "Done. Hard-refresh the site (Ctrl+F5) to see the new photos."
