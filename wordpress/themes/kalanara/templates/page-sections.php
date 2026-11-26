<?php
/**
 * Template Name: Full-width sections
 * Template Post Type: page
 *
 * For designed pages (About, Facilities, Contact, Book): the content is a
 * series of full-width section blocks, so it isn't squeezed into a text column.
 * File: wordpress/themes/kalanara/templates/page-sections.php
 */
get_header();
while ( have_posts() ) :
	the_post();
	get_template_part( 'template-parts/page-head', null, array( 'lead' => has_excerpt() ? get_the_excerpt() : '' ) );
	the_content();
endwhile;
get_footer();
