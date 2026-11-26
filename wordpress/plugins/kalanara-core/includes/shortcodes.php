<?php
/**
 * Shortcodes editors can place in any page with the Gutenberg "Shortcode" block.
 *
 * File: wordpress/plugins/kalanara-core/includes/shortcodes.php
 *
 *   [kalanara_booking_bar]          date/guest search (homepage)
 *   [kalanara_featured_rooms count="3"]
 *   [kalanara_offers]               current promotions
 *   [kalanara_contact_details]      address, phone, emails (from Customizer)
 *   [kalanara_map]                  location map
 *   [kalanara_booking]              the guest-details booking page
 *   [kalanara_confirmation]         confirmation / find my booking
 *
 * Each shortcode loads only the JavaScript it needs.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'init', function () {
	add_shortcode( 'kalanara_booking_bar', function () {
		kalanara_enqueue( 'kalanara-booking-bar' );
		return '<div class="container hero-booking" id="booking"><h2 class="visually-hidden">'
			. esc_html__( 'Check availability', 'kalanara' ) . '</h2>' . kalanara_render_booking_form( 'bar' ) . '</div>';
	} );

	add_shortcode( 'kalanara_featured_rooms', function ( $atts ) {
		$atts  = shortcode_atts( array( 'count' => 3 ), $atts, 'kalanara_featured_rooms' );
		$rooms = kalanara_get_rooms( max( 1, min( 6, (int) $atts['count'] ) ) );
		if ( ! $rooms ) {
			return '';
		}
		$cards = implode( '', array_map( static fn( $room ) => kalanara_render_room_card( $room ), $rooms ) );
		return '<div class="room-grid">' . $cards . '</div>'
			. '<p class="section-foot"><a class="btn btn--outline" href="' . esc_url( kalanara_rooms_url() ) . '">'
			. esc_html__( 'View all rooms & suites', 'kalanara' ) . '</a></p>';
	} );

	add_shortcode( 'kalanara_offers', 'kalanara_render_offers' );
	add_shortcode( 'kalanara_contact_details', 'kalanara_render_contact_details' );
	add_shortcode( 'kalanara_map', 'kalanara_render_map' );

	add_shortcode( 'kalanara_booking', function () {
		kalanara_enqueue( 'kalanara-booking-page' );
		return kalanara_render_booking_page();
	} );

	add_shortcode( 'kalanara_confirmation', function () {
		kalanara_enqueue( 'kalanara-confirmation' );
		return kalanara_render_confirmation_page();
	} );
} );
