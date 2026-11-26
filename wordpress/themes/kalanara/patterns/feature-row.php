<?php
/**
 * Title: Photo and details row
 * Slug: kalanara/feature-row
 * Categories: kalanara
 * Description: Photo beside a heading, description and a details list (alternates sides automatically).
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/feature-row.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"className":"features","layout":{"type":"default"}} -->
<div class="wp-block-group features"><!-- wp:group {"className":"feature","layout":{"type":"default"}} -->
<div class="wp-block-group feature"><!-- wp:image {"sizeSlug":"large","linkDestination":"none","className":"feature__media"} -->
<figure class="wp-block-image size-large feature__media"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/images/facilities/pool.webp' ) ); ?>" alt="Rooftop infinity pool with loungers overlooking the city"/></figure>
<!-- /wp:image -->

<!-- wp:group {"className":"feature__text","layout":{"type":"default"}} -->
<div class="wp-block-group feature__text"><!-- wp:paragraph {"className":"eyebrow"} -->
<p class="eyebrow">Rooftop pool</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Swim above the skyline</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>A 20-metre infinity pool on our twelfth floor, with sun loungers, shaded cabanas and towels waiting poolside. The bar serves fresh juices and light bites until early evening, and the sunsets are free.</p>
<!-- /wp:paragraph -->

<!-- wp:list {"className":"feature__details"} -->
<ul class="wp-block-list feature__details"><!-- wp:list-item -->
<li><strong>Hours</strong>06:00 – 22:00 daily</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li><strong>Location</strong>Level 12</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li><strong>Good to know</strong>Children under 12 swim with an adult</li>
<!-- /wp:list-item --></ul>
<!-- /wp:list --></div>
<!-- /wp:group --></div>
<!-- /wp:group -->
</div>
<!-- /wp:group -->
