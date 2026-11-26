<?php
/**
 * Homepage: the "Home" page's blocks, edited in Gutenberg (sections are
 * groups with the prototype's class names; dynamic parts are shortcodes).
 * File: wordpress/themes/kalanara/front-page.php
 */
get_header();
while ( have_posts() ) {
	the_post();
	the_content();
}
get_footer();
