<?php
/**
 * One room: marketing content from WordPress + live facts from the booking API.
 * File: wordpress/themes/kalanara/single-kln_room.php
 */
get_header();
if ( ! kalanara_has_core() ) {
	get_footer();
	return;
}
kalanara_enqueue( 'kalanara-booking-bar' );

while ( have_posts() ) :
	the_post();
	$room  = get_post();
	$facts = kalanara_room_facts( $room );
	$view  = get_post_meta( $room->ID, 'kalanara_view', true );
	if ( $facts ) {
		// Analytics event for consent.js: room facts only, nothing personal
		$event = array(
			'currency' => 'IDR',
			'value'    => (float) $facts['base_price'],
			'items'    => array( array(
				'item_id'       => kalanara_room_api_slug( $room ),
				'item_name'     => get_the_title( $room ),
				'item_category' => 'room',
				'price'         => (float) $facts['base_price'],
			) ),
		);
		printf( '<div hidden data-track="view_item" data-track-params="%s"></div>', esc_attr( wp_json_encode( $event ) ) );
	}
	?>
	<div class="container">
		<section class="room-hero" aria-labelledby="page-title">
			<?php kalanara_breadcrumbs( array( array( __( 'Rooms & Suites', 'kalanara' ), kalanara_rooms_url() ), array( get_the_title(), '' ) ) ); ?>
			<h1 id="page-title"><?php the_title(); ?></h1>
			<?php if ( has_excerpt() ) : ?><p class="lead"><?php echo esc_html( get_the_excerpt() ); ?></p><?php endif; ?>
			<?php if ( $facts ) : ?>
				<ul class="facts" aria-label="<?php esc_attr_e( 'Key facts', 'kalanara' ); ?>">
					<li><span><?php esc_html_e( 'Size', 'kalanara' ); ?></span><strong><?php echo esc_html( (float) $facts['room_size_sqm'] . ' m²' ); ?></strong></li>
					<li><span><?php esc_html_e( 'Guests', 'kalanara' ); ?></span><strong><?php echo esc_html( sprintf( __( 'Up to %d', 'kalanara' ), (int) $facts['capacity'] ) ); ?></strong></li>
					<li><span><?php esc_html_e( 'Beds', 'kalanara' ); ?></span><strong><?php echo esc_html( $facts['bed_configuration'] ); ?></strong></li>
					<?php if ( $view ) : ?><li><span><?php esc_html_e( 'Outlook', 'kalanara' ); ?></span><strong><?php echo esc_html( $view ); ?></strong></li><?php endif; ?>
				</ul>
			<?php else : ?>
				<p class="notice-inline"><?php esc_html_e( 'Live room details are temporarily unavailable. You can still check availability below.', 'kalanara' ); ?></p>
			<?php endif; ?>
		</section>

		<?php if ( has_post_thumbnail() ) : ?>
			<figure class="room-feature-image"><?php the_post_thumbnail( 'full', array( 'fetchpriority' => 'high' ) ); ?></figure>
		<?php endif; ?>

		<div class="room-body">
			<div class="prose entry-content">
				<h2><?php esc_html_e( 'About this room', 'kalanara' ); ?></h2>
				<?php the_content(); ?>
				<?php if ( ! empty( $facts['amenities'] ) ) : ?>
					<h2><?php esc_html_e( 'In your room', 'kalanara' ); ?></h2>
					<ul class="amenity-list">
						<?php foreach ( $facts['amenities'] as $amenity ) : ?><li><?php echo esc_html( $amenity ); ?></li><?php endforeach; ?>
					</ul>
				<?php endif; ?>
				<h2><?php esc_html_e( 'Good to know', 'kalanara' ); ?></h2>
				<dl class="policies">
					<dt><?php esc_html_e( 'Check-in', 'kalanara' ); ?></dt><dd><?php esc_html_e( 'From 14:00', 'kalanara' ); ?></dd>
					<dt><?php esc_html_e( 'Check-out', 'kalanara' ); ?></dt><dd><?php esc_html_e( 'Until 12:00', 'kalanara' ); ?></dd>
					<dt><?php esc_html_e( 'Smoking', 'kalanara' ); ?></dt><dd><?php esc_html_e( 'All rooms are non-smoking', 'kalanara' ); ?></dd>
					<dt><?php esc_html_e( 'Cancellation', 'kalanara' ); ?></dt><dd><?php esc_html_e( 'Free until 7 days before arrival (demo policy)', 'kalanara' ); ?></dd>
				</dl>
			</div>

			<aside class="book-card" id="book" aria-labelledby="book-title">
				<h2 class="book-card__title" id="book-title"><?php esc_html_e( 'Book this room', 'kalanara' ); ?></h2>
				<?php if ( $facts ) : ?>
					<p class="book-card__price"><?php esc_html_e( 'From', 'kalanara' ); ?> <strong><?php echo esc_html( kalanara_format_money( $facts['base_price'] ) ); ?></strong> <?php esc_html_e( 'per night, including breakfast', 'kalanara' ); ?></p>
				<?php endif; ?>
				<?php echo kalanara_render_booking_form( 'stacked', kalanara_room_api_slug( $room ) ); // phpcs:ignore -- escaped inside ?>
				<p class="book-card__note"><?php esc_html_e( 'Demo site: no real reservations or payments are made.', 'kalanara' ); ?></p>
			</aside>
		</div>
	</div>

	<?php $others = kalanara_get_rooms( 3, array( $room->ID ) ); ?>
	<?php if ( $others ) : ?>
		<section class="section section--stone" aria-labelledby="others-title">
			<div class="container">
				<header class="section-head"><p class="eyebrow"><?php esc_html_e( 'Other ways to stay', 'kalanara' ); ?></p><h2 id="others-title"><?php esc_html_e( 'You might also like', 'kalanara' ); ?></h2></header>
				<div class="room-list room-list--three">
					<?php foreach ( $others as $other ) { echo kalanara_render_room_card( $other ); } // phpcs:ignore -- escaped inside ?>
				</div>
			</div>
		</section>
	<?php endif; ?>
	<?php
endwhile;
get_footer();
