<?php
/**
 * Title: Photo and text (introduction)
 * Slug: kalanara/intro
 * Categories: kalanara
 * Description: A tall photo beside a heading, lead paragraph and button.
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/intro.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"tagName":"section","className":"section","layout":{"type":"default"}} -->
<section class="wp-block-group section"><!-- wp:group {"className":"container intro","layout":{"type":"default"}} -->
<div class="wp-block-group container intro"><!-- wp:image {"sizeSlug":"large","linkDestination":"none","className":"intro__media"} -->
<figure class="wp-block-image size-large intro__media"><img src="<?php echo esc_url( get_theme_file_uri( 'assets/images/intro.webp' ) ); ?>" alt="Kalanara's lobby lounge with low linen sofas, teak shelving and warm evening light"/></figure>
<!-- /wp:image -->

<!-- wp:group {"className":"intro__text","layout":{"type":"default"}} -->
<div class="wp-block-group intro__text"><!-- wp:paragraph {"className":"eyebrow"} -->
<p class="eyebrow">Welcome to Kalanara</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">A calm address in a city that never pauses</h2>
<!-- /wp:heading -->

<!-- wp:paragraph {"className":"lead"} -->
<p class="lead">Kalanara means “time well spent among people.” We built a small hotel around that idea: unhurried mornings, thoughtful service and rooms designed for real rest.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Stone floors and teak, linen and soft light: our rooms borrow from Indonesian craft without the clutter. Step outside and you are minutes from the business district, galleries and the city's best street food.</p>
<!-- /wp:paragraph -->

<!-- wp:buttons -->
<div class="wp-block-buttons"><!-- wp:button {"className":"is-style-outline"} -->
<div class="wp-block-button is-style-outline"><a class="wp-block-button__link wp-element-button" href="/about/">Our story</a></div>
<!-- /wp:button --></div>
<!-- /wp:buttons --></div>
<!-- /wp:group --></div>
<!-- /wp:group --></section>
<!-- /wp:group -->
