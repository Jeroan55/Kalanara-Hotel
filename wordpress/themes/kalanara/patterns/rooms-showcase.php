<?php
/**
 * Title: Featured rooms
 * Slug: kalanara/rooms-showcase
 * Categories: kalanara
 * Description: Heading plus room cards with live prices from the booking system.
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/rooms-showcase.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"tagName":"section","className":"section section--stone","layout":{"type":"default"}} -->
<section class="wp-block-group section section--stone"><!-- wp:group {"className":"container","layout":{"type":"default"}} -->
<div class="wp-block-group container"><!-- wp:group {"className":"section-head section-head--center","layout":{"type":"default"}} -->
<div class="wp-block-group section-head section-head--center"><!-- wp:paragraph {"className":"eyebrow"} -->
<p class="eyebrow">Rooms &amp; suites</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Designed for deep, quiet sleep</h2>
<!-- /wp:heading -->

<!-- wp:paragraph {"className":"lead"} -->
<p class="lead">Blackout curtains, acoustic glazing and beds dressed in organic cotton, in every room.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->

<!-- wp:shortcode -->
[kalanara_featured_rooms count="3"]
<!-- /wp:shortcode --></div>
<!-- /wp:group --></section>
<!-- /wp:group -->
