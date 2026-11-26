<?php
/** A journal article. File: wordpress/themes/kalanara/single.php */
get_header();
$posts_page  = (int) get_option( 'page_for_posts' );
$journal_url = $posts_page ? get_permalink( $posts_page ) : home_url( '/' );
while ( have_posts() ) :
	the_post();
	$category = get_the_category();
	get_template_part( 'template-parts/page-head', null, array(
		'eyebrow' => $category ? $category[0]->name : '',
		'lead'    => has_excerpt() ? get_the_excerpt() : '',
		'trail'   => array( array( __( 'Journal', 'kalanara' ), $journal_url ), array( get_the_title(), '' ) ),
	) );
	?>
	<article <?php post_class( 'section section--tight' ); ?>>
		<div class="container entry-content">
			<p class="post-meta"><?php esc_html_e( 'Published', 'kalanara' ); ?> <time datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date() ); ?></time></p>
			<?php if ( has_post_thumbnail() ) : ?>
				<figure class="post-feature"><?php the_post_thumbnail( 'large' ); ?></figure>
			<?php endif; ?>
			<?php the_content(); ?>
			<?php
			the_post_navigation( array(
				'prev_text' => '<span class="eyebrow">' . esc_html__( 'Previous', 'kalanara' ) . '</span> %title',
				'next_text' => '<span class="eyebrow">' . esc_html__( 'Next', 'kalanara' ) . '</span> %title',
			) );
			?>
		</div>
	</article>
	<?php
endwhile;
get_footer();
