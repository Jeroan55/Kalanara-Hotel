#!/bin/sh
# =========================================================================
# One-command WordPress setup for Kalanara (safe to run again).
# File: wordpress/scripts/setup.sh
#
# Run from the project root (C:\dev\kalanara-hotel):
#   docker compose up -d
#   docker compose run --rm wpcli sh /scripts/setup.sh
#
# Installs WordPress, plugins (Contact Form 7, Flamingo, Yoast SEO), activates
# the Kalanara theme and plugin, and creates pages, rooms, offers, articles,
# menus and the contact form. Existing content is left alone, never duplicated.
# =========================================================================
set -eu

SITE_URL="${WP_SITE_URL:-http://localhost:8888}"
THEME_DIR=/var/www/html/wp-content/themes/kalanara
CONTENT=/content
TMP=$(mktemp -d)

say() { printf '\n==> %s\n' "$1"; }

: "${WP_ADMIN_USER:?Set WP_ADMIN_USER in .env}"
: "${WP_ADMIN_EMAIL:?Set WP_ADMIN_EMAIL in .env}"
: "${WP_ADMIN_PASSWORD:?Set WP_ADMIN_PASSWORD in .env}"
if [ "$WP_ADMIN_PASSWORD" = "change-me" ] || [ ${#WP_ADMIN_PASSWORD} -lt 10 ]; then
  echo "Please set a real WP_ADMIN_PASSWORD (10+ characters) in .env first."; exit 1
fi

say "Waiting for WordPress files and database"
i=0
until [ -f /var/www/html/wp-config.php ] && wp db check >/dev/null 2>&1; do
  i=$((i + 1)); [ "$i" -gt 60 ] && { echo "WordPress isn't ready. Is 'docker compose up -d' running?"; exit 1; }
  sleep 2
done

say "Installing WordPress"
if ! wp core is-installed 2>/dev/null; then
  wp core install --url="$SITE_URL" --title="Kalanara City Hotel" \
    --admin_user="$WP_ADMIN_USER" --admin_password="$WP_ADMIN_PASSWORD" --admin_email="$WP_ADMIN_EMAIL" --skip-email
fi

say "Site settings"
wp option update blogdescription "Boutique city hotel in Jakarta (portfolio demo)"
wp option update timezone_string "Asia/Jakarta"
wp option update date_format "j F Y"
wp option update default_comment_status closed
wp option update default_ping_status closed
wp option update uploads_use_yearmonth_folders 0
wp rewrite structure '/%postname%/' --quiet
# Local development: ask search engines not to index (switch off if the site is ever published)
wp option update blog_public 0

say "Plugins and theme"
wp plugin delete akismet hello >/dev/null 2>&1 || true
wp plugin install contact-form-7 flamingo wordpress-seo --activate
wp plugin activate kalanara-core
wp theme activate kalanara

say "Removing WordPress's sample content"
wp post delete 1 --force >/dev/null 2>&1 || true   # "Hello world!"
wp post delete 2 --force >/dev/null 2>&1 || true   # "Sample Page"

# ---------- helpers ----------
# Import an image into the Media Library once; remember its ID in an option.
media() { # key file "alt text"
  id=$(wp option get "kalanara_media_$1" 2>/dev/null || true)
  if [ -z "$id" ] || ! wp post exists "$id" >/dev/null 2>&1; then
    id=$(wp media import "$THEME_DIR/assets/images/$2" --title="$3" --alt="$3" --porcelain)
    wp option update "kalanara_media_$1" "$id" >/dev/null
  fi
  url=$(wp eval "echo wp_get_attachment_url($id);")
  printf 's#{{IMG:%s}}#%s#g\n' "$1" "$url" >> "$TMP/media.sed"
  echo "$id"
}

# Fill placeholders ({{IMG:key}}, {{CF7}}) in a content file.
render() { sed -f "$TMP/media.sed" "$1" | sed "s#{{CF7}}#${CF7_SHORTCODE:-}#g" > "$TMP/out.html"; echo "$TMP/out.html"; }

# Create a post only if one with that slug doesn't exist. Prints the ID.
create() { # post_type slug "title" content_file [extra wp post create args...]
  type=$1; slug=$2; title=$3; file=$4; shift 4
  id=$(wp post list --post_type="$type" --name="$slug" --post_status=any --field=ID --posts_per_page=1)
  if [ -z "$id" ]; then
    id=$(wp post create "$(render "$file")" --post_type="$type" --post_name="$slug" \
      --post_title="$title" --post_status=publish --porcelain "$@")
  fi
  echo "$id"
}

say "Importing images into the Media Library"
: > "$TMP/media.sed"
for pair in hero:hero.webp intro:intro.webp cta:cta.webp story:about/story.webp \
            facility-pool:facilities/pool.webp facility-restaurant:facilities/restaurant.webp \
            facility-fitness:facilities/fitness.webp facility-spa:facilities/spa.webp \
            facility-meetings:facilities/meetings.webp facility-parking:facilities/parking.webp \
            facility-wifi:facilities/wifi.webp offer-weekend:offer-weekend.webp offer-early:offer-early.webp; do
  media "${pair%%:*}" "${pair#*:}" "Kalanara: ${pair%%:*} (placeholder photo)" >/dev/null
done

say "Contact form"
CF7_ID=$(wp eval-file /scripts/contact-form.php)
CF7_SHORTCODE="[contact-form-7 id=\"$CF7_ID\" title=\"Contact\"]"

say "Pages"
HOME_ID=$(create page home "Home" "$CONTENT/home.html")
ABOUT_ID=$(create page about "About Kalanara" "$CONTENT/about.html" --post_excerpt="A small hotel built around one idea: time well spent among people.")
FAC_ID=$(create page facilities "Facilities" "$CONTENT/facilities.html" --post_excerpt="Everything you need for a good stay, and nothing that gets in the way of it.")
CONTACT_ID=$(create page contact "Contact us" "$CONTENT/contact.html" --post_excerpt="Questions about a booking, an event or your stay? We're happy to help.")
BOOK_ID=$(create page book "Complete your booking" "$CONTENT/book.html")
CONF_ID=$(create page booking-confirmation "Your booking" "$CONTENT/confirmation.html")
JOURNAL_ID=$(create page journal "Journal" /dev/null --post_excerpt="Local guides, stay ideas and hotel news.")
PRIVACY_ID=$(create page privacy-policy "Privacy policy" "$CONTENT/privacy.html")
# WordPress installs its own draft privacy page; replace that draft with ours once
if [ "$(wp post get "$PRIVACY_ID" --field=post_status)" = "draft" ]; then
  wp post update "$PRIVACY_ID" "$(render "$CONTENT/privacy.html")" --post_title="Privacy policy" --post_status=publish >/dev/null
fi
for id in $ABOUT_ID $FAC_ID $CONTACT_ID $BOOK_ID $CONF_ID; do
  wp post meta update "$id" _wp_page_template templates/page-sections.php >/dev/null
done
wp option update wp_page_for_privacy_policy "$PRIVACY_ID"
wp option update show_on_front page
wp option update page_on_front "$HOME_ID"
wp option update page_for_posts "$JOURNAL_ID"
# Booking pages shouldn't appear in search results (Yoast reads this)
for id in $BOOK_ID $CONF_ID; do wp post meta update "$id" _yoast_wpseo_meta-robots-noindex 1 >/dev/null; done

say "Rooms (marketing pages; prices come from the booking API)"
order=1
for row in "deluxe-room|Deluxe Room|room-deluxe.webp|City view|City view, Rain shower, Work desk|Our calm, well-proportioned standard: a generous bed, a proper desk and a rain shower." \
           "executive-suite|Executive Suite|room-executive.webp|Skyline view|Separate lounge, Bathtub, Skyline view|A separate lounge with sofa and writing desk, a deep bathtub and skyline views." \
           "family-suite|Family Suite|room-family.webp|City view|Connecting rooms, 2 bathrooms, Kids' kit|Two connecting rooms and two bathrooms, so everyone gets space and a good night's sleep." \
           "presidential-suite|Presidential Suite|room-presidential.webp|Panoramic terrace|Private terrace, Butler service, Airport transfers|The top floor: two bedrooms, a dining room, a private terrace and a dedicated butler."; do
  IFS='|' read -r slug title image view highlights excerpt <<ROW
$row
ROW
  id=$(create kln_room "$slug" "$title" "$CONTENT/rooms/$slug.html" --menu_order="$order" --post_excerpt="$excerpt")
  wp post meta update "$id" kalanara_api_slug "$slug" >/dev/null
  wp post meta update "$id" kalanara_view "$view" >/dev/null
  wp post meta update "$id" kalanara_highlights "$highlights" >/dev/null
  if ! wp post meta get "$id" _thumbnail_id >/dev/null 2>&1; then
    wp post meta update "$id" _thumbnail_id "$(media "room-$slug" "$image" "$title at Kalanara (placeholder photo)")" >/dev/null
  fi
  order=$((order + 1))
done

say "Offers"
make_offer() { # slug "title" "label" "excerpt" image_key
  id=$(create kln_offer "$1" "$2" /dev/null --post_excerpt="$4")
  wp post meta update "$id" kalanara_label "$3" >/dev/null
  wp post meta update "$id" kalanara_terms "Demo offer. Subject to availability." >/dev/null
  wp post meta update "$id" kalanara_link "/seasonal-hotel-promotions/" >/dev/null
  wp post meta update "$id" _thumbnail_id "$(wp option get "kalanara_media_$5")" >/dev/null
}
make_offer stay-3-pay-2 "Stay three nights, pay for two" "Weekends" "Arrive Friday, leave Monday, and the third night is on us. Breakfast for two included." offer-weekend
make_offer book-early "15% off when you plan ahead" "Book early" "Book at least 30 days before arrival and save on every room type, with free cancellation up to 7 days before." offer-early

say "Journal articles"
wp term create category "Local guide" --slug=local-guide >/dev/null 2>&1 || true
wp term create category "Stay" --slug=stay >/dev/null 2>&1 || true
wp term create category "Offers" --slug=offers >/dev/null 2>&1 || true
for row in "exploring-local-attractions|Exploring local attractions|local-guide|facility-restaurant|Five places our team sends guests with a free afternoon in Jakarta." \
           "hotel-accommodation-guide|Hotel accommodation guide|stay|room-deluxe-room|Which of our four room types fits your trip? A quick comparison." \
           "things-to-do-during-your-stay|Things to do during your stay|stay|facility-pool|Our ideal lazy Sunday without leaving the hotel." \
           "seasonal-hotel-promotions|Seasonal hotel promotions|offers|offer-weekend|Current offers when you book direct."; do
  IFS='|' read -r slug title cat image excerpt <<ROW
$row
ROW
  id=$(create post "$slug" "$title" "$CONTENT/posts/$slug.html" --post_category="$cat" --post_excerpt="$excerpt")
  wp post meta update "$id" _thumbnail_id "$(wp option get "kalanara_media_$image")" >/dev/null
done
wp term delete category 1 >/dev/null 2>&1 || true   # "Uncategorized" (WordPress keeps it if needed)

say "Menus"
if ! wp menu list --fields=slug --format=csv | grep -q '^primary$'; then
  wp menu create "Primary" >/dev/null
  wp menu item add-post primary "$HOME_ID" --title="Home" >/dev/null
  wp menu item add-custom primary "Rooms & Suites" "/rooms/" >/dev/null
  wp menu item add-post primary "$FAC_ID" --title="Facilities" >/dev/null
  wp menu item add-post primary "$ABOUT_ID" --title="About" >/dev/null
  wp menu item add-post primary "$JOURNAL_ID" --title="Journal" >/dev/null
  wp menu item add-post primary "$CONTACT_ID" --title="Contact" >/dev/null
fi
if ! wp menu list --fields=slug --format=csv | grep -q '^footer$'; then
  wp menu create "Footer" >/dev/null
  wp menu item add-custom footer "Rooms & Suites" "/rooms/" >/dev/null
  wp menu item add-post footer "$FAC_ID" --title="Facilities" >/dev/null
  wp menu item add-post footer "$ABOUT_ID" --title="About" >/dev/null
  wp menu item add-post footer "$JOURNAL_ID" --title="Journal" >/dev/null
fi
wp menu location assign primary primary
wp menu location assign footer footer

say "SEO settings (Yoast)"
wp eval-file /scripts/seo.php

wp rewrite flush --hard >/dev/null 2>&1 || wp rewrite flush
rm -rf "$TMP"

say "Done!"
echo "Website:     $SITE_URL"
echo "Admin panel: $SITE_URL/wp-admin  (user: $WP_ADMIN_USER)"
