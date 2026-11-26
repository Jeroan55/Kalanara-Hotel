<?php
/**
 * Front-end JavaScript (ES modules) and its configuration.
 *
 * File: wordpress/plugins/kalanara-core/assets/... are the same modules as the
 * static prototype; window.KALANARA tells them the WordPress URLs and API address.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

const KALANARA_MODULES = array(
	'kalanara-booking-bar'  => 'booking-bar.js',
	'kalanara-rooms'        => 'rooms-filter.js',
	'kalanara-booking-page' => 'booking-page.js',
	'kalanara-confirmation' => 'confirmation.js',
	'kalanara-consent'      => 'consent.js',
	'kalanara-map'          => 'map.js',
);

add_action( 'init', function () {
	foreach ( KALANARA_MODULES as $id => $file ) {
		// Modules import their helpers (api.js, format.js, config.js) by relative path
		wp_register_script_module( $id, plugins_url( 'assets/js/' . $file, KALANARA_CORE_FILE ), array(), KALANARA_CORE_VERSION );
	}
} );

/** Ask for a module from a shortcode or template; it's printed once, in the footer. */
function kalanara_enqueue( string $id ): void {
	wp_enqueue_script_module( $id );
}

/** Configuration for the modules, printed early in <head>. */
add_action( 'wp_head', function () {
	$images = array();
	foreach ( kalanara_get_rooms() as $room ) {
		$url = get_the_post_thumbnail_url( $room, 'medium_large' );
		if ( $url ) {
			$images[ kalanara_room_api_slug( $room ) ] = $url;
		}
	}
	$config = array(
		'apiBase'    => kalanara_api_public_base(),
		'urls'       => array(
			'rooms'        => kalanara_rooms_url(),
			'book'         => kalanara_page_url( 'book' ),
			'confirmation' => kalanara_page_url( 'booking-confirmation' ),
		),
		'roomImages' => $images,
		'ga4'        => array( 'id' => kalanara_ga4_id() ),
	);
	$config['urls']['privacy'] = get_privacy_policy_url() ? get_privacy_policy_url() : kalanara_page_url( 'privacy-policy' );
	// The consent banner (and analytics) only exist when a Measurement ID is set
	if ( $config['ga4']['id'] ) {
		kalanara_enqueue( 'kalanara-consent' );
	}
	// wp_json_encode escapes "<", so nothing in the data can break out of the <script>
	wp_print_inline_script_tag( 'window.KALANARA = ' . wp_json_encode( $config, JSON_HEX_TAG | JSON_HEX_AMP ) . ';' );
}, 1 );
