<?php
/**
 * HTML for rooms, offers and the booking widgets.
 *
 * File: wordpress/plugins/kalanara-core/includes/render.php
 *
 * The markup matches the static prototype exactly, so the same CSS and
 * JavaScript work unchanged. Every value printed is escaped for its context:
 * esc_html() for text, esc_attr() for attributes, esc_url() for links.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** URL of a page by its slug, e.g. kalanara_page_url('book'). */
function kalanara_page_url( string $slug ): string {
	$page = get_page_by_path( $slug );
	return $page ? get_permalink( $page ) : home_url( '/' . $slug . '/' );
}

function kalanara_rooms_url(): string {
	$url = get_post_type_archive_link( 'kln_room' );
	return $url ? $url : home_url( '/rooms/' );
}

/** Published Room posts in menu order (set "Order" in the editor sidebar). */
function kalanara_get_rooms( int $limit = -1, array $exclude = array() ): array {
	return get_posts( array(
		'post_type'      => 'kln_room',
		'post_status'    => 'publish',
		'posts_per_page' => $limit,
		'orderby'        => array( 'menu_order' => 'ASC', 'title' => 'ASC' ),
		'post__not_in'   => $exclude,
	) );
}

/**
 * One room card.
 *
 * @param array $args listing (bool): full card with data for filtering/booking; heading: h2|h3.
 */
function kalanara_render_room_card( WP_Post $post, array $args = array() ): string {
	$args    = wp_parse_args( $args, array( 'listing' => false, 'heading' => 'h3' ) );
	$heading = 'h2' === $args['heading'] ? 'h2' : 'h3';
	$facts   = kalanara_room_facts( $post );
	$link    = get_permalink( $post );

	$data = '';
	if ( $args['listing'] ) {
		// The rooms page JavaScript filters and sorts using these
		$data = sprintf(
			' data-room data-slug="%s" data-order="%d" data-price="%s" data-capacity="%d" data-size="%s"',
			esc_attr( kalanara_room_api_slug( $post ) ),
			(int) $post->menu_order,
			esc_attr( (string) ( $facts['base_price'] ?? 0 ) ),
			(int) ( $facts['capacity'] ?? 10 ), // unknown: don't hide it from anyone
			esc_attr( (string) ( $facts['room_size_sqm'] ?? 0 ) )
		);
	}

	$meta = array();
	if ( $facts ) {
		$meta[] = (float) $facts['room_size_sqm'] . ' m²';
		$meta[] = sprintf( _n( 'Up to %d guest', 'Up to %d guests', (int) $facts['capacity'], 'kalanara' ), (int) $facts['capacity'] );
		$meta[] = $facts['bed_configuration'];
	}
	$highlights = array_slice( array_filter( array_map( 'trim', explode( ',', (string) get_post_meta( $post->ID, 'kalanara_highlights', true ) ) ) ), 0, 3 );

	ob_start();
	?>
	<article class="room-card"<?php echo $data; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above ?>>
		<div class="room-card__media">
			<?php
			echo get_the_post_thumbnail( $post, 'medium_large', array( 'loading' => 'lazy' ) );
			?>
		</div>
		<div class="room-card__body">
			<<?php echo $heading; ?> class="room-card__title"><a href="<?php echo esc_url( $link ); ?>" data-room-link><?php echo esc_html( get_the_title( $post ) ); ?></a></<?php echo $heading; ?>>
			<?php if ( $meta ) : ?>
				<ul class="room-card__meta" aria-label="<?php esc_attr_e( 'Room details', 'kalanara' ); ?>">
					<?php foreach ( $meta as $item ) : ?><li><?php echo esc_html( $item ); ?></li><?php endforeach; ?>
				</ul>
			<?php endif; ?>
			<?php if ( $args['listing'] ) : ?>
				<p class="room-card__desc"><?php echo esc_html( get_the_excerpt( $post ) ); ?></p>
				<?php if ( $highlights ) : ?>
					<ul class="chips" aria-label="<?php esc_attr_e( 'Highlights', 'kalanara' ); ?>">
						<?php foreach ( $highlights as $chip ) : ?><li><?php echo esc_html( $chip ); ?></li><?php endforeach; ?>
					</ul>
				<?php endif; ?>
				<p class="room-card__availability" data-availability hidden></p>
			<?php endif; ?>
			<p class="room-card__price">
				<?php if ( $facts ) : ?>
					<?php esc_html_e( 'From', 'kalanara' ); ?> <strong><?php echo esc_html( kalanara_format_money( $facts['base_price'] ) ); ?></strong> <?php esc_html_e( 'per night', 'kalanara' ); ?>
				<?php else : ?>
					<?php esc_html_e( 'See rates and availability', 'kalanara' ); ?>
				<?php endif; ?>
				<?php if ( $args['listing'] ) : ?><span class="room-card__total" data-total></span><?php endif; ?>
			</p>
			<?php if ( $args['listing'] ) : ?>
				<p class="room-card__actions"><a class="btn btn--primary" href="<?php echo esc_url( $link . '#book' ); ?>" data-room-link data-book-link><?php esc_html_e( 'Book this room', 'kalanara' ); ?></a></p>
			<?php endif; ?>
		</div>
	</article>
	<?php
	return (string) ob_get_clean();
}

/**
 * The date/guests/rooms form.
 *
 * @param string      $variant   "bar" (homepage) or "stacked" (sidebar, room page).
 * @param string|null $room_slug On a room page: go straight to booking that room.
 */
function kalanara_render_booking_form( string $variant = 'bar', ?string $room_slug = null ): string {
	$action = $room_slug ? kalanara_page_url( 'book' ) : kalanara_rooms_url();
	$class  = 'stacked' === $variant ? 'booking-bar booking-bar--stacked' : 'booking-bar';
	$button = $room_slug ? __( 'Continue to booking', 'kalanara' ) : ( 'stacked' === $variant ? __( 'Update search', 'kalanara' ) : __( 'Check availability', 'kalanara' ) );

	ob_start();
	?>
	<form class="<?php echo esc_attr( $class ); ?>" action="<?php echo esc_url( $action ); ?>" method="get" novalidate data-booking-form>
		<?php if ( $room_slug ) : ?>
			<input type="hidden" name="room_type" value="<?php echo esc_attr( $room_slug ); ?>">
		<?php endif; ?>
		<div class="booking-bar__field"><label for="check-in"><?php esc_html_e( 'Check in', 'kalanara' ); ?></label><input type="date" id="check-in" name="check_in" required></div>
		<div class="booking-bar__field"><label for="check-out"><?php esc_html_e( 'Check out', 'kalanara' ); ?></label><input type="date" id="check-out" name="check_out" required></div>
		<div class="booking-bar__field"><label for="guests"><?php esc_html_e( 'Guests', 'kalanara' ); ?></label>
			<select id="guests" name="guests">
				<?php for ( $n = 1; $n <= 8; $n++ ) : ?>
					<option value="<?php echo (int) $n; ?>" <?php selected( $n, 2 ); ?>><?php echo esc_html( sprintf( _n( '%d guest', '%d guests', $n, 'kalanara' ), $n ) ); ?></option>
				<?php endfor; ?>
			</select>
		</div>
		<div class="booking-bar__field"><label for="rooms"><?php esc_html_e( 'Rooms', 'kalanara' ); ?></label>
			<select id="rooms" name="rooms">
				<?php for ( $n = 1; $n <= 4; $n++ ) : ?>
					<option value="<?php echo (int) $n; ?>"><?php echo esc_html( sprintf( _n( '%d room', '%d rooms', $n, 'kalanara' ), $n ) ); ?></option>
				<?php endfor; ?>
			</select>
		</div>
		<button class="btn btn--primary booking-bar__submit" type="submit"><?php echo esc_html( $button ); ?></button>
		<p class="booking-bar__error" role="alert" data-booking-error></p>
	</form>
	<?php
	return (string) ob_get_clean();
}

function kalanara_render_offers(): string {
	$offers = get_posts( array(
		'post_type'      => 'kln_offer',
		'post_status'    => 'publish',
		'posts_per_page' => 4,
		'orderby'        => array( 'menu_order' => 'ASC', 'date' => 'DESC' ),
	) );
	if ( ! $offers ) {
		return '';
	}
	ob_start();
	?>
	<div class="offer-grid">
		<?php foreach ( $offers as $offer ) : ?>
			<?php
			$label = get_post_meta( $offer->ID, 'kalanara_label', true );
			$terms = get_post_meta( $offer->ID, 'kalanara_terms', true );
			$link  = get_post_meta( $offer->ID, 'kalanara_link', true );
			?>
			<article class="offer" data-reveal>
				<?php echo get_the_post_thumbnail( $offer, 'medium_large', array( 'loading' => 'lazy' ) ); ?>
				<div class="offer__body">
					<?php if ( $label ) : ?><p class="offer__tag"><?php echo esc_html( $label ); ?></p><?php endif; ?>
					<h3><?php echo esc_html( get_the_title( $offer ) ); ?></h3>
					<p><?php echo esc_html( get_the_excerpt( $offer ) ); ?></p>
					<?php if ( $terms ) : ?><p class="offer__terms"><?php echo esc_html( $terms ); ?></p><?php endif; ?>
					<?php if ( $link ) : ?><a class="link-arrow" href="<?php echo esc_url( $link ); ?>"><?php esc_html_e( 'Offer details', 'kalanara' ); ?></a><?php endif; ?>
				</div>
			</article>
		<?php endforeach; ?>
	</div>
	<?php
	return (string) ob_get_clean();
}

function kalanara_render_contact_details(): string {
	$phone = kalanara_contact( 'phone' );
	ob_start();
	?>
	<div class="contact-details">
		<div class="contact-block"><h3><?php esc_html_e( 'Address', 'kalanara' ); ?></h3><address><?php echo nl2br( esc_html( kalanara_contact( 'address' ) ) ); ?></address></div>
		<div class="contact-block"><h3><?php esc_html_e( 'Phone', 'kalanara' ); ?></h3>
			<p><a href="tel:<?php echo esc_attr( preg_replace( '/[^0-9+]/', '', $phone ) ); ?>"><?php echo esc_html( $phone ); ?></a> <small>(fictional)</small><br><?php esc_html_e( 'Front desk open 24 hours', 'kalanara' ); ?></p></div>
		<div class="contact-block"><h3><?php esc_html_e( 'Email', 'kalanara' ); ?></h3>
			<ul>
				<li><?php esc_html_e( 'Reservations:', 'kalanara' ); ?> <a href="mailto:<?php echo esc_attr( kalanara_contact( 'email' ) ); ?>"><?php echo esc_html( kalanara_contact( 'email' ) ); ?></a></li>
				<li><?php esc_html_e( 'Events & meetings:', 'kalanara' ); ?> <a href="mailto:<?php echo esc_attr( kalanara_contact( 'events' ) ); ?>"><?php echo esc_html( kalanara_contact( 'events' ) ); ?></a></li>
			</ul>
		</div>
	</div>
	<?php
	return (string) ob_get_clean();
}

/**
 * Google Map, loaded only when the visitor clicks (privacy: no request to
 * Google before that). Location: Appearance → Customize → Hotel details.
 */
function kalanara_render_map(): string {
	kalanara_enqueue( 'kalanara-map' );
	$query = kalanara_contact( 'map_query' );
	$link  = 'https://www.google.com/maps/search/?api=1&query=' . rawurlencode( $query );
	return '<div class="location__map" data-map data-map-query="' . esc_attr( $query ) . '">'
		. '<p>' . esc_html__( 'Demo location:', 'kalanara' ) . ' <strong>' . esc_html( $query ) . '</strong></p>'
		. '<button class="btn btn--outline" type="button" data-map-load>' . esc_html__( 'Show map', 'kalanara' ) . '</button>'
		. '<p class="location__map-note">' . esc_html__( 'Loads Google Maps, which may set cookies.', 'kalanara' )
		. ' <a href="' . esc_url( $link ) . '" target="_blank" rel="noopener">' . esc_html__( 'Open in Google Maps', 'kalanara' ) . '</a></p>'
		. '</div>';
}

/** Booking page (guest details) — markup used by booking-page.js. */
function kalanara_render_booking_page(): string {
	$rooms = esc_url( kalanara_rooms_url() );
	ob_start();
	?>
	<div class="container" data-booking-page>
		<div class="state" data-state="loading" role="status">
			<p class="loading-line"><span class="spinner" aria-hidden="true"></span> <?php esc_html_e( 'Checking availability for your dates…', 'kalanara' ); ?></p>
		</div>
		<div class="state" data-state="missing" hidden>
			<h2><?php esc_html_e( 'Choose your room and dates first', 'kalanara' ); ?></h2>
			<p><?php esc_html_e( "We need to know which room you'd like and when you're staying.", 'kalanara' ); ?></p>
			<a class="btn btn--primary" href="<?php echo $rooms; ?>"><?php esc_html_e( 'See rooms & availability', 'kalanara' ); ?></a>
		</div>
		<div class="state" data-state="unavailable" hidden>
			<h2><?php esc_html_e( "That room isn't available", 'kalanara' ); ?></h2>
			<p data-state-message></p>
			<div class="state__actions">
				<a class="btn btn--primary" href="<?php echo $rooms; ?>" data-back-to-rooms><?php esc_html_e( 'See other rooms for these dates', 'kalanara' ); ?></a>
				<a class="btn btn--outline" href="<?php echo esc_url( kalanara_page_url( 'contact' ) ); ?>"><?php esc_html_e( 'Contact us', 'kalanara' ); ?></a>
			</div>
		</div>
		<div class="state" data-state="error" hidden>
			<h2><?php esc_html_e( "We couldn't load your booking", 'kalanara' ); ?></h2>
			<p data-state-message></p>
			<div class="state__actions">
				<button class="btn btn--primary" type="button" data-retry><?php esc_html_e( 'Try again', 'kalanara' ); ?></button>
				<a class="btn btn--outline" href="<?php echo $rooms; ?>" data-back-to-rooms><?php esc_html_e( 'Back to rooms', 'kalanara' ); ?></a>
			</div>
		</div>

		<div class="booking-layout" data-state="form" hidden>
			<section class="booking-form-card" aria-labelledby="details-title">
				<h2 id="details-title"><?php esc_html_e( 'Guest details', 'kalanara' ); ?></h2>
				<p class="booking-note"><?php esc_html_e( "We'll send the confirmation to this email address. Fields marked * are required.", 'kalanara' ); ?></p>
				<p class="form-status form-status--error" role="alert" tabindex="-1" hidden data-form-alert></p>
				<form class="form" novalidate data-guest-form>
					<div class="field">
						<label for="full-name"><?php esc_html_e( 'Full name *', 'kalanara' ); ?></label>
						<input id="full-name" name="full_name" type="text" autocomplete="name" maxlength="120" required aria-describedby="full-name-error">
						<p class="field__error" id="full-name-error"></p>
					</div>
					<div class="form__row form__row--2">
						<div class="field">
							<label for="email"><?php esc_html_e( 'Email *', 'kalanara' ); ?></label>
							<input id="email" name="email" type="email" autocomplete="email" required aria-describedby="email-error">
							<p class="field__error" id="email-error"></p>
						</div>
						<div class="field">
							<label for="phone"><?php esc_html_e( 'Phone *', 'kalanara' ); ?></label>
							<input id="phone" name="phone" type="tel" autocomplete="tel" maxlength="20" required aria-describedby="phone-hint phone-error">
							<p class="field__hint" id="phone-hint"><?php esc_html_e( 'Include your country code, e.g. +62', 'kalanara' ); ?></p>
							<p class="field__error" id="phone-error"></p>
						</div>
					</div>
					<div class="field">
						<label for="special-requests"><?php esc_html_e( 'Special requests', 'kalanara' ); ?> <span class="optional">(<?php esc_html_e( 'optional', 'kalanara' ); ?>)</span></label>
						<textarea id="special-requests" name="special_requests" maxlength="1000" aria-describedby="special-requests-hint special-requests-error"></textarea>
						<p class="field__hint" id="special-requests-hint"><span data-counter>0 / 1000</span> <?php esc_html_e( "characters. Requests can't be guaranteed, but we'll do our best.", 'kalanara' ); ?></p>
						<p class="field__error" id="special-requests-error"></p>
					</div>
					<div class="field">
						<label class="check" for="terms">
							<input id="terms" name="terms" type="checkbox" required aria-describedby="terms-error">
							<span><?php
								printf(
									/* translators: %s: privacy policy link */
									esc_html__( 'I agree to the booking terms (free cancellation until 7 days before arrival) and the %s. *', 'kalanara' ),
									'<a href="' . esc_url( get_privacy_policy_url() ? get_privacy_policy_url() : kalanara_page_url( 'privacy-policy' ) ) . '">' . esc_html__( 'privacy policy', 'kalanara' ) . '</a>'
								);
							?></span>
						</label>
						<p class="field__error" id="terms-error"></p>
					</div>
					<p class="booking-note"><?php esc_html_e( 'No payment is taken now. This is a booking request: our team confirms it by email.', 'kalanara' ); ?> <em><?php esc_html_e( 'Demo site: no real reservations are made.', 'kalanara' ); ?></em></p>
					<p><button class="btn btn--primary" type="submit"><?php esc_html_e( 'Request booking', 'kalanara' ); ?></button></p>
				</form>
			</section>
			<aside class="summary-card" aria-labelledby="summary-title">
				<img src="" alt="" width="800" height="600" data-summary-image>
				<div class="summary-card__body">
					<p class="eyebrow"><?php esc_html_e( 'Your stay', 'kalanara' ); ?></p>
					<h2 id="summary-title" data-summary="room"></h2>
					<dl class="summary-list">
						<dt><?php esc_html_e( 'Check-in', 'kalanara' ); ?></dt><dd data-summary="check_in"></dd>
						<dt><?php esc_html_e( 'Check-out', 'kalanara' ); ?></dt><dd data-summary="check_out"></dd>
						<dt><?php esc_html_e( 'Length', 'kalanara' ); ?></dt><dd data-summary="nights"></dd>
						<dt><?php esc_html_e( 'Guests', 'kalanara' ); ?></dt><dd data-summary="party"></dd>
						<dt><?php esc_html_e( 'Rate', 'kalanara' ); ?></dt><dd data-summary="rate"></dd>
					</dl>
					<p class="summary-total"><span><?php esc_html_e( 'Total', 'kalanara' ); ?></span><strong data-summary="total"></strong></p>
					<a class="link-arrow" href="<?php echo $rooms; ?>" data-back-to-rooms><?php esc_html_e( 'Change room or dates', 'kalanara' ); ?></a>
				</div>
			</aside>
		</div>
	</div>
	<?php
	return (string) ob_get_clean();
}

/** Confirmation + "Find my booking" — markup used by confirmation.js. */
function kalanara_render_confirmation_page(): string {
	ob_start();
	?>
	<div class="container confirm" data-confirmation-page>
		<section data-view="details" hidden aria-labelledby="confirm-title">
			<div class="confirm__hero">
				<svg class="confirm__icon" viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="28" cy="28" r="26"/><path d="M17 29l7 7 15-16"/></svg>
				<h2 id="confirm-title" class="confirm__title" tabindex="-1" data-heading></h2>
				<p class="lead" data-intro></p>
			</div>
			<div class="reference-box">
				<div><p><?php esc_html_e( 'Booking reference', 'kalanara' ); ?></p><strong data-field="reference"></strong></div>
				<div><span class="status-badge" data-status-badge data-field="status"></span></div>
				<button class="btn btn--outline no-print" type="button" data-copy><?php esc_html_e( 'Copy reference', 'kalanara' ); ?></button>
			</div>
			<div class="details">
				<h3><?php esc_html_e( 'Stay', 'kalanara' ); ?></h3>
				<dl class="details-list">
					<dt><?php esc_html_e( 'Room', 'kalanara' ); ?></dt><dd data-field="room"></dd>
					<dt><?php esc_html_e( 'Check-in', 'kalanara' ); ?></dt><dd data-field="check_in"></dd>
					<dt><?php esc_html_e( 'Check-out', 'kalanara' ); ?></dt><dd data-field="check_out"></dd>
					<dt><?php esc_html_e( 'Length', 'kalanara' ); ?></dt><dd data-field="nights"></dd>
					<dt><?php esc_html_e( 'Guests', 'kalanara' ); ?></dt><dd data-field="party"></dd>
					<div class="total"><dt><?php esc_html_e( 'Total', 'kalanara' ); ?></dt><dd data-field="total"></dd></div>
				</dl>
				<h3><?php esc_html_e( 'Guest', 'kalanara' ); ?></h3>
				<dl class="details-list">
					<dt><?php esc_html_e( 'Name', 'kalanara' ); ?></dt><dd data-field="guest_name"></dd>
					<dt><?php esc_html_e( 'Email', 'kalanara' ); ?></dt><dd data-field="guest_email"></dd>
					<dt><?php esc_html_e( 'Phone', 'kalanara' ); ?></dt><dd data-field="guest_phone"></dd>
					<div data-requests-row><dt><?php esc_html_e( 'Requests', 'kalanara' ); ?></dt><dd data-field="requests"></dd></div>
				</dl>
			</div>
			<div class="details">
				<h3><?php esc_html_e( 'What happens next', 'kalanara' ); ?></h3>
				<ol class="next-steps">
					<li><?php esc_html_e( 'Our reservations team checks your request, usually within a few hours.', 'kalanara' ); ?></li>
					<li><?php esc_html_e( 'You receive a confirmation email. Payment is arranged at the hotel.', 'kalanara' ); ?></li>
					<li><?php esc_html_e( 'Free cancellation until 7 days before arrival (demo policy).', 'kalanara' ); ?></li>
				</ol>
				<p class="booking-note"><?php esc_html_e( 'Demo site: this is a portfolio project. No real reservation, email or payment is made.', 'kalanara' ); ?></p>
			</div>
			<div class="confirm__actions no-print">
				<button class="btn btn--primary" type="button" data-print><?php esc_html_e( 'Print or save as PDF', 'kalanara' ); ?></button>
				<a class="btn btn--outline" href="<?php echo esc_url( home_url( '/' ) ); ?>"><?php esc_html_e( 'Back to home', 'kalanara' ); ?></a>
			</div>
		</section>

		<section class="lookup" data-view="lookup" hidden aria-labelledby="lookup-title">
			<div>
				<h2 id="lookup-title"><?php esc_html_e( 'Find my booking', 'kalanara' ); ?></h2>
				<p class="lead"><?php esc_html_e( 'Enter your booking reference and the email address you booked with.', 'kalanara' ); ?></p>
			</div>
			<p class="form-status form-status--error" role="alert" tabindex="-1" hidden data-lookup-alert></p>
			<form class="form" novalidate data-lookup-form>
				<div class="field"><label for="reference"><?php esc_html_e( 'Booking reference', 'kalanara' ); ?></label><input id="reference" name="reference" type="text" autocomplete="off" placeholder="KLN-7K3M9Q" maxlength="10" required></div>
				<div class="field"><label for="lookup-email"><?php esc_html_e( 'Email address', 'kalanara' ); ?></label><input id="lookup-email" name="email" type="email" autocomplete="email" required></div>
				<p><button class="btn btn--primary" type="submit"><?php esc_html_e( 'Find booking', 'kalanara' ); ?></button></p>
			</form>
		</section>
	</div>
	<?php
	return (string) ob_get_clean();
}
