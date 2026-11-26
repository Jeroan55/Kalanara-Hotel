<?php
/**
 * Editor boxes for the extra fields on Rooms and Offers.
 *
 * File: wordpress/plugins/kalanara-core/includes/meta-boxes.php
 *
 * Every save checks: a nonce (proves the form came from our editor screen, CSRF
 * protection), the user's permission, and sanitizes each value before storing.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'add_meta_boxes', function () {
	add_meta_box( 'kalanara_room', __( 'Booking system', 'kalanara' ), 'kalanara_room_meta_box', 'kln_room', 'side', 'high' );
	add_meta_box( 'kalanara_offer', __( 'Offer details', 'kalanara' ), 'kalanara_offer_meta_box', 'kln_offer', 'normal', 'high' );
} );

function kalanara_room_meta_box( WP_Post $post ): void {
	wp_nonce_field( 'kalanara_save_meta', 'kalanara_meta_nonce' );
	$current = (string) get_post_meta( $post->ID, 'kalanara_api_slug', true );
	$types   = kalanara_room_types();
	?>
	<p>
		<label for="kalanara_api_slug"><strong><?php esc_html_e( 'Room type in the booking system', 'kalanara' ); ?></strong></label>
		<?php if ( $types ) : ?>
			<select id="kalanara_api_slug" name="kalanara_api_slug" class="widefat">
				<option value=""><?php esc_html_e( '— choose —', 'kalanara' ); ?></option>
				<?php foreach ( $types as $slug => $type ) : ?>
					<option value="<?php echo esc_attr( $slug ); ?>" <?php selected( $current, $slug ); ?>>
						<?php echo esc_html( $type['name'] . ' (' . kalanara_format_money( $type['base_price'] ) . ')' ); ?>
					</option>
				<?php endforeach; ?>
			</select>
		<?php else : ?>
			<input id="kalanara_api_slug" name="kalanara_api_slug" type="text" class="widefat" value="<?php echo esc_attr( $current ); ?>">
			<em><?php esc_html_e( 'The booking system is unreachable, so type the slug (e.g. deluxe-room).', 'kalanara' ); ?></em>
		<?php endif; ?>
	</p>
	<p class="description"><?php esc_html_e( 'Price, capacity, beds, size and amenities come from the booking system. Change them in the staff dashboard.', 'kalanara' ); ?></p>
	<p>
		<label for="kalanara_view"><strong><?php esc_html_e( 'Outlook', 'kalanara' ); ?></strong></label>
		<input id="kalanara_view" name="kalanara_view" type="text" class="widefat" placeholder="City view"
			value="<?php echo esc_attr( get_post_meta( $post->ID, 'kalanara_view', true ) ); ?>">
	</p>
	<p>
		<label for="kalanara_highlights"><strong><?php esc_html_e( 'Highlights (comma separated, max 3)', 'kalanara' ); ?></strong></label>
		<input id="kalanara_highlights" name="kalanara_highlights" type="text" class="widefat" placeholder="City view, Rain shower, Work desk"
			value="<?php echo esc_attr( get_post_meta( $post->ID, 'kalanara_highlights', true ) ); ?>">
	</p>
	<?php
}

function kalanara_offer_meta_box( WP_Post $post ): void {
	wp_nonce_field( 'kalanara_save_meta', 'kalanara_meta_nonce' );
	$fields = array(
		'kalanara_label' => array( __( 'Label (e.g. Weekends)', 'kalanara' ), 'text' ),
		'kalanara_terms' => array( __( 'Terms (small print)', 'kalanara' ), 'text' ),
		'kalanara_link'  => array( __( 'Link for "Offer details"', 'kalanara' ), 'url' ),
	);
	echo '<p class="description">' . esc_html__( 'The offer description is the Excerpt; the image is the Featured image.', 'kalanara' ) . '</p>';
	foreach ( $fields as $key => [ $label, $type ] ) {
		printf(
			'<p><label for="%1$s"><strong>%2$s</strong></label><input id="%1$s" name="%1$s" type="%3$s" class="widefat" value="%4$s"></p>',
			esc_attr( $key ),
			esc_html( $label ),
			esc_attr( $type ),
			esc_attr( get_post_meta( $post->ID, $key, true ) )
		);
	}
}

add_action( 'save_post', function ( int $post_id, WP_Post $post ) {
	$fields = array(
		'kln_room'  => array( 'kalanara_api_slug', 'kalanara_view', 'kalanara_highlights' ),
		'kln_offer' => array( 'kalanara_label', 'kalanara_terms', 'kalanara_link' ),
	);
	if ( ! isset( $fields[ $post->post_type ] ) ) {
		return;
	}
	if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) {
		return; // autosaves don't send our fields
	}
	$nonce = isset( $_POST['kalanara_meta_nonce'] ) ? sanitize_text_field( wp_unslash( $_POST['kalanara_meta_nonce'] ) ) : '';
	if ( ! wp_verify_nonce( $nonce, 'kalanara_save_meta' ) || ! current_user_can( 'edit_post', $post_id ) ) {
		return;
	}
	foreach ( $fields[ $post->post_type ] as $key ) {
		if ( isset( $_POST[ $key ] ) ) {
			// update_post_meta runs the sanitize_callback registered in post-types.php
			update_post_meta( $post_id, $key, wp_unslash( $_POST[ $key ] ) );
		}
	}
}, 10, 2 );
