<?php /** Page not found. File: wordpress/themes/kalanara/404.php */
get_header();
get_template_part( 'template-parts/page-head', null, array(
	'title' => __( 'Page not found', 'kalanara' ),
	'lead'  => __( "The page you're looking for has moved or never existed.", 'kalanara' ),
) );
?>
<div class="section section--tight">
	<div class="container empty-state">
		<p><?php esc_html_e( 'Try one of these instead:', 'kalanara' ); ?></p>
		<div class="state__actions">
			<a class="btn btn--primary" href="<?php echo esc_url( function_exists( 'kalanara_rooms_url' ) ? kalanara_rooms_url() : home_url( '/rooms/' ) ); ?>"><?php esc_html_e( 'Rooms & availability', 'kalanara' ); ?></a>
			<a class="btn btn--outline" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'Homepage', 'kalanara' ); ?></a>
		</div>
	</div>
</div>
<?php
get_footer();
