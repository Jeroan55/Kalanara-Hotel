<?php
/**
 * Rooms listing at /rooms/: WordPress room pages + live availability from the API.
 * File: wordpress/themes/kalanara/archive-kln_room.php
 */
get_header();
get_template_part( 'template-parts/page-head', null, array(
	'title' => __( 'Rooms & Suites', 'kalanara' ),
	'lead'  => __( 'Four ways to stay, from a calm Deluxe Room to a top-floor suite with its own terrace.', 'kalanara' ),
) );

if ( ! kalanara_has_core() ) {
	echo '<div class="container section"><p>' . esc_html__( 'Please activate the Kalanara Core plugin.', 'kalanara' ) . '</p></div>';
	get_footer();
	return;
}
kalanara_enqueue( 'kalanara-booking-bar' );
kalanara_enqueue( 'kalanara-rooms' );
?>
<div class="container rooms-layout">
	<aside class="filters" aria-labelledby="filters-title">
		<h2 class="filters__title" id="filters-title"><?php esc_html_e( 'Your stay', 'kalanara' ); ?></h2>
		<?php echo kalanara_render_booking_form( 'stacked' ); // phpcs:ignore -- escaped inside ?>
		<p class="notice-inline" data-live-status aria-live="polite"><?php esc_html_e( 'Choose your dates to see live availability and prices.', 'kalanara' ); ?></p>
	</aside>

	<section aria-labelledby="results-title">
		<h2 class="visually-hidden" id="results-title"><?php esc_html_e( 'Room types', 'kalanara' ); ?></h2>
		<div class="results-bar">
			<p class="results-summary" aria-live="polite" data-results-summary></p>
			<div class="sort">
				<label for="sort"><?php esc_html_e( 'Sort by', 'kalanara' ); ?></label>
				<select class="select" id="sort">
					<option value="featured"><?php esc_html_e( 'Featured', 'kalanara' ); ?></option>
					<option value="price-asc"><?php esc_html_e( 'Price: low to high', 'kalanara' ); ?></option>
					<option value="price-desc"><?php esc_html_e( 'Price: high to low', 'kalanara' ); ?></option>
					<option value="size-desc"><?php esc_html_e( 'Size: largest first', 'kalanara' ); ?></option>
				</select>
			</div>
		</div>
		<div class="room-list" data-room-list>
			<?php
			while ( have_posts() ) {
				the_post();
				echo kalanara_render_room_card( get_post(), array( 'listing' => true, 'heading' => 'h2' ) ); // phpcs:ignore -- escaped inside
			}
			?>
		</div>
		<div class="empty-state" data-empty hidden>
			<h3><?php esc_html_e( 'Nothing available for that search', 'kalanara' ); ?></h3>
			<p><?php esc_html_e( 'Try different dates or add another room, or contact us about group bookings.', 'kalanara' ); ?></p>
			<a class="btn btn--outline" href="<?php echo esc_url( kalanara_page_url( 'contact' ) ); ?>"><?php esc_html_e( 'Contact us', 'kalanara' ); ?></a>
		</div>
	</section>
</div>
<?php
get_footer();
