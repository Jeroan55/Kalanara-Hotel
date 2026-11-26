<?php
/**
 * Extra column in Rooms → All rooms: is each room linked to the booking
 * system, and what does it cost right now?
 *
 * File: wordpress/plugins/kalanara-core/includes/admin-columns.php
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_filter( 'manage_kln_room_posts_columns', function ( array $columns ): array {
	$new = array();
	foreach ( $columns as $key => $label ) {
		$new[ $key ] = $label;
		if ( 'title' === $key ) {
			$new['kalanara_booking'] = __( 'Booking system', 'kalanara' );
		}
	}
	return $new;
} );

add_action( 'manage_kln_room_posts_custom_column', function ( string $column, int $post_id ) {
	if ( 'kalanara_booking' !== $column ) {
		return;
	}
	$post  = get_post( $post_id );
	$facts = $post ? kalanara_room_facts( $post ) : null;
	if ( $facts ) {
		printf(
			'<strong>%s</strong><br><span class="description">%s · %s</span>',
			esc_html( kalanara_format_money( $facts['base_price'] ) . ' / night' ),
			esc_html( kalanara_room_api_slug( $post ) ),
			esc_html( sprintf( _n( 'sleeps %d', 'sleeps %d', (int) $facts['capacity'], 'kalanara' ), (int) $facts['capacity'] ) )
		);
	} elseif ( kalanara_room_types() ) {
		// The API answered, but this room's slug isn't in it
		echo '<span style="color:#a3261b">⚠ ' . esc_html__( 'Not linked: choose the room type in the editor sidebar', 'kalanara' ) . '</span>';
	} else {
		echo '<span class="description">' . esc_html__( 'Booking system unreachable', 'kalanara' ) . '</span>';
	}
}, 10, 2 );
