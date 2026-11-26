<?php
/**
 * Title: Call to action on photo
 * Slug: kalanara/call-to-action
 * Categories: kalanara
 * Description: Dark photo band with a heading and booking button.
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/call-to-action.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"tagName":"section","className":"cta","layout":{"type":"default"}} -->
<section class="wp-block-group cta"><!-- wp:image {"sizeSlug":"full","linkDestination":"none"} -->
<figure class="wp-block-image size-full"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/images/cta.webp' ) ); ?>" alt=""/></figure>
<!-- /wp:image -->

<!-- wp:group {"className":"container","layout":{"type":"default"}} -->
<div class="wp-block-group container"><!-- wp:paragraph {"className":"eyebrow"} -->
<p class="eyebrow">Book direct</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Your room is waiting</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Book direct for our best rate and a welcome drink on arrival.</p>
<!-- /wp:paragraph -->

<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button -->
<div class="wp-block-button"><a class="wp-block-button__link wp-element-button" href="#booking">Check availability</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group --></section>
<!-- /wp:group -->
