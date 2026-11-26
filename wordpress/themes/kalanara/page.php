<?php
/**
 * Default page: heading band + readable text column (e.g. Privacy policy).
 * File: wordpress/themes/kalanara/page.php
 */
get_header();
while ( have_posts() ) :
	the_post();
	get_template_part( 'template-parts/page-head', null, array( 'lead' => has_excerpt() ? get_the_excerpt() : '' ) );
	?>
	<div class="section section--tight">
		<div class="container entry-content">
			<?php the_content(); ?>
		</div>
	</div>
	<?php
endwhile;
get_footer();
