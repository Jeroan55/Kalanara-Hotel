<?php
/**
 * Title: Hero with photo and booking search
 * Slug: kalanara/hero
 * Categories: kalanara
 * Description: Full-width photo, headline, button and the date search bar.
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/hero.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"tagName":"section","className":"hero","layout":{"type":"default"}} -->
<section class="wp-block-group hero"><!-- wp:image {"sizeSlug":"full","linkDestination":"none","className":"hero__media"} -->
<figure class="wp-block-image size-full hero__media"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/images/hero.webp' ) ); ?>" alt=""/></figure>
<!-- /wp:image -->

<!-- wp:group {"className":"container hero__content","layout":{"type":"default"}} -->
<div class="wp-block-group container hero__content"><!-- wp:paragraph {"className":"eyebrow hero__eyebrow"} -->
<p class="eyebrow hero__eyebrow">Boutique city hotel · Jakarta</p>
<!-- /wp:paragraph -->

<!-- wp:heading {"level":1,"className":"hero__title"} -->
<h1 class="wp-block-heading hero__title">Slow down in the middle of the city</h1>
<!-- /wp:heading -->

<!-- wp:paragraph {"className":"hero__text"} -->
<p class="hero__text">Forty-eight quiet rooms, a rooftop pool above the skyline, and a team that remembers how you take your coffee.</p>
<!-- /wp:paragraph -->

<!-- wp:buttons {"className":"hero__actions"} -->
<div class="wp-block-buttons hero__actions"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="/rooms/">Explore rooms</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group --></section>
<!-- /wp:group -->

<!-- wp:shortcode -->
[kalanara_booking_bar]
<!-- /wp:shortcode -->
