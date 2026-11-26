<?php
/**
 * Hotel contact details (editable in Appearance → Customize → Hotel details)
 * and a "refresh booking data" button for editors.
 *
 * File: wordpress/plugins/kalanara-core/includes/settings.php
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Defaults are fictional demo values. */
function kalanara_contact_defaults(): array {
	return array(
		'address'   => "Jalan Lentera No. 18, Kalanara District\nJakarta 12345, Indonesia (fictional)",
		'phone'     => '+62 21 555 0199',
		'email'     => 'stay@example.com',
		'events'    => 'events@example.com',
		'instagram' => '',
		'facebook'  => '',
		'linkedin'  => '',
		// Analytics and map: .env values are the defaults, editors can override in the Customizer
		'ga4_id'    => (string) getenv( 'GA4_MEASUREMENT_ID' ),
		'map_query' => getenv( 'MAP_EMBED_QUERY' ) ? (string) getenv( 'MAP_EMBED_QUERY' ) : 'Monas, Jakarta',
	);
}

/** "G-ABC123" if valid, otherwise "" (so a typo can never inject anything into the page). */
function kalanara_ga4_id(): string {
	$id = strtoupper( trim( kalanara_contact( 'ga4_id' ) ) );
	return preg_match( '/^G-[A-Z0-9]{4,}$/', $id ) ? $id : '';
}

function kalanara_contact( string $key ): string {
	$defaults = kalanara_contact_defaults();
	return (string) get_theme_mod( 'kalanara_' . $key, $defaults[ $key ] ?? '' );
}

add_action( 'customize_register', function ( WP_Customize_Manager $wp_customize ) {
	$wp_customize->add_section( 'kalanara_hotel', array(
		'title'    => __( 'Hotel details', 'kalanara' ),
		'priority' => 30,
	) );
	$fields = array(
		'address'   => array( __( 'Address', 'kalanara' ), 'textarea', 'sanitize_textarea_field' ),
		'phone'     => array( __( 'Phone', 'kalanara' ), 'text', 'sanitize_text_field' ),
		'email'     => array( __( 'Reservations email', 'kalanara' ), 'email', 'sanitize_email' ),
		'events'    => array( __( 'Events email', 'kalanara' ), 'email', 'sanitize_email' ),
		'instagram' => array( __( 'Instagram URL', 'kalanara' ), 'url', 'esc_url_raw' ),
		'facebook'  => array( __( 'Facebook URL', 'kalanara' ), 'url', 'esc_url_raw' ),
		'linkedin'  => array( __( 'LinkedIn URL', 'kalanara' ), 'url', 'esc_url_raw' ),
		'ga4_id'    => array( __( 'Google Analytics 4 Measurement ID (G-XXXXXXXXXX). Empty = analytics off', 'kalanara' ), 'text', 'sanitize_text_field' ),
		'map_query' => array( __( 'Map location (address or place name shown on the map)', 'kalanara' ), 'text', 'sanitize_text_field' ),
	);
	foreach ( $fields as $key => [ $label, $type, $sanitize ] ) {
		$wp_customize->add_setting( 'kalanara_' . $key, array(
			'default'           => kalanara_contact_defaults()[ $key ],
			'sanitize_callback' => $sanitize,
		) );
		$wp_customize->add_control( 'kalanara_' . $key, array(
			'label'   => $label,
			'section' => 'kalanara_hotel',
			'type'    => $type,
		) );
	}
} );

/* Admin bar button: "Refresh booking data" clears the cached prices immediately. */
add_action( 'admin_bar_menu', function ( WP_Admin_Bar $bar ) {
	if ( current_user_can( 'edit_posts' ) ) {
		$bar->add_node( array(
			'id'    => 'kalanara-refresh',
			'title' => __( 'Refresh booking data', 'kalanara' ),
			'href'  => wp_nonce_url( admin_url( 'admin-post.php?action=kalanara_refresh' ), 'kalanara_refresh' ),
		) );
	}
}, 100 );

add_action( 'admin_post_kalanara_refresh', function () {
	check_admin_referer( 'kalanara_refresh' );
	if ( ! current_user_can( 'edit_posts' ) ) {
		wp_die( esc_html__( 'Not allowed.', 'kalanara' ), 403 );
	}
	kalanara_clear_api_cache();
	wp_safe_redirect( wp_get_referer() ? wp_get_referer() : admin_url() );
	exit;
} );
