<?php
/**
 * Title: Location with map
 * Slug: kalanara/location
 * Categories: kalanara
 * Description: Address heading, nearby places list and map.
 * Viewport Width: 1400
 *
 * File: wordpress/themes/kalanara/patterns/location.php
 * Block patterns are pre-designed sections editors insert from the block
 * inserter (+ → Patterns → Kalanara), then change the text and photos.
 */
?>
<!-- wp:group {"tagName":"section","className":"section","layout":{"type":"default"}} -->
<section class="wp-block-group section"><!-- wp:group {"className":"container location","layout":{"type":"default"}} -->
<div class="wp-block-group container location"><!-- wp:group {"className":"location__text","layout":{"type":"default"}} -->
<div class="wp-block-group location__text"><!-- wp:paragraph {"className":"eyebrow"} -->
<p class="eyebrow">Location</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">In the heart of it, just off the noise</h2>
<!-- /wp:heading -->

<!-- wp:paragraph {"className":"lead"} -->
<p class="lead">On a tree-lined side street, ten minutes from the business district.</p>
<!-- /wp:paragraph -->

<!-- wp:list {"className":"nearby"} -->
<ul class="wp-block-list nearby"><!-- wp:list-item -->
<li>Central business district <em>10 min drive</em></li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>National Monument <em>15 min drive</em></li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>Museum &amp; gallery quarter <em>12 min walk</em></li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>Soekarno–Hatta Airport <em>45 min drive</em></li>
<!-- /wp:list-item --></ul>
<!-- /wp:list --></div>
<!-- /wp:group -->

<!-- wp:shortcode -->
[kalanara_map]
<!-- /wp:shortcode --></div>
<!-- /wp:group --></section>
<!-- /wp:group -->
