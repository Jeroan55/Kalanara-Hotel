<?php
/**
 * Journal (blog) listing, and the fallback for anything without its own template.
 * File: wordpress/themes/kalanara/index.php
 */
get_header();
$posts_page = (int) get_option( 'page_for_posts' );
if ( is_home() ) {
	$title = $posts_page ? get_the_title( $posts_page ) : __( 'Journal', 'kalanara' );
	$lead  = $posts_page && has_excerpt( $posts_page ) ? get_the_excerpt( $posts_page ) : '';
} elseif ( is_search() ) {
	/* translators: %s: search terms */
	$title = sprintf( __( 'Search results for “%s”', 'kalanara' ), get_search_query() );
	$lead  = '';
} else {
	$title = wp_strip_all_tags( get_the_archive_title() );
	$lead  = wp_strip_all_tags( get_the_archive_description() );
}
$journal_url = $posts_page ? get_permalink( $posts_page ) : home_url( '/' );
$trail       = is_home() ? array( array( $title, '' ) ) : array( array( __( 'Journal', 'kalanara' ), $journal_url ), array( $title, '' ) );
get_template_part( 'template-parts/page-head', null, array( 'title' => $title, 'lead' => $lead, 'trail' => $trail ) );
?>
<div class="section section--tight">
	<div class="container">
		<div class="journal-tools">
			<nav aria-label="<?php esc_attr_e( 'Categories', 'kalanara' ); ?>">
				<ul class="jump-links">
					<li><a href="<?php echo esc_url( $journal_url ); ?>" <?php echo is_home() ? 'aria-current="page"' : ''; ?>><?php esc_html_e( 'All', 'kalanara' ); ?></a></li>
					<?php foreach ( get_categories( array( 'hide_empty' => true ) ) as $cat ) : ?>
						<li><a href="<?php echo esc_url( get_category_link( $cat ) ); ?>" <?php echo is_category( $cat->term_id ) ? 'aria-current="page"' : ''; ?>><?php echo esc_html( $cat->name ); ?></a></li>
					<?php endforeach; ?>
				</ul>
			</nav>
			<?php get_search_form(); ?>
		</div>

		<?php if ( have_posts() ) : ?>
			<div class="post-grid">
				<?php
				while ( have_posts() ) {
					the_post();
					get_template_part( 'template-parts/post-card' );
				}
				?>
			</div>
			<?php
			the_posts_pagination( array(
				'prev_text' => __( '← Newer', 'kalanara' ),
				'next_text' => __( 'Older →', 'kalanara' ),
			) );
			?>
		<?php else : ?>
			<div class="empty-state">
				<h2><?php esc_html_e( 'Nothing found', 'kalanara' ); ?></h2>
				<p><?php esc_html_e( 'Try another search, or browse all articles.', 'kalanara' ); ?></p>
				<a class="btn btn--outline" href="<?php echo esc_url( $journal_url ); ?>"><?php esc_html_e( 'All articles', 'kalanara' ); ?></a>
			</div>
		<?php endif; ?>
	</div>
</div>
<?php
get_footer();
