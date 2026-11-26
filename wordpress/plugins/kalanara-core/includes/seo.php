<?php
/**
 * Structured data (schema.org JSON-LD) and robots.txt rules.
 *
 * File: wordpress/plugins/kalanara-core/includes/seo.php
 *
 * Yoast SEO already outputs titles, descriptions, canonical URLs, Open Graph
 * tags, the XML sitemap and a basic schema graph. This file adds what Yoast
 * can't know: that the site is a HOTEL, with address, check-in times,
 * amenities, and live room facts and prices from the booking system.
 *
 * Deliberately NOT included: star ratings or review scores. The reviews on
 * this demo site are fictional, and marking up invented reviews breaks
 * Google's guidelines.
 *
 * Check the output with https://validator.schema.org or Google's Rich Results Test.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'wp_head', function () {
	$data = null;
	if ( is_front_page() ) {
		$data = kalanara_hotel_schema();
	} elseif ( is_singular( 'kln_room' ) ) {
		$data = kalanara_room_schema( get_post() );
	}
	if ( $data ) {
		// JSON_HEX_TAG turns "<" into <, so no text can close the <script> early
		echo '<script type="application/ld+json">'
			. wp_json_encode( $data, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG )
			. "</script>\n";
	}
}, 20 );

function kalanara_hotel_id(): string {
	return home_url( '/#hotel' );
}

function kalanara_hotel_schema(): array {
	$prices  = array_map( 'floatval', array_column( kalanara_room_types(), 'base_price' ) );
	$hero_id = (int) get_option( 'kalanara_media_hero' );
	$query   = kalanara_contact( 'map_query' );

	$hotel = array(
		'@context'       => 'https://schema.org',
		'@type'          => 'Hotel',
		'@id'            => kalanara_hotel_id(),
		'name'           => get_bloginfo( 'name' ),
		'description'    => 'A 48-room boutique city hotel in Jakarta with a rooftop pool, all-day dining and quiet, design-led rooms. (Fictional hotel, portfolio project.)',
		'url'            => home_url( '/' ),
		'telephone'      => kalanara_contact( 'phone' ),
		'email'          => kalanara_contact( 'email' ),
		'address'        => array(
			'@type'           => 'PostalAddress',
			'streetAddress'   => 'Jalan Lentera No. 18, Kalanara District',
			'addressLocality' => 'Jakarta',
			'postalCode'      => '12345',
			'addressCountry'  => 'ID',
		),
		'hasMap'         => 'https://www.google.com/maps/search/?api=1&query=' . rawurlencode( $query ),
		'checkinTime'    => '14:00',
		'checkoutTime'   => '12:00',
		'petsAllowed'    => false,
		'currenciesAccepted' => 'IDR',
		'amenityFeature' => array_map(
			static fn( $name ) => array( '@type' => 'LocationFeatureSpecification', 'name' => $name, 'value' => true ),
			array( 'Rooftop swimming pool', 'Restaurant', 'Bar', 'Fitness center', 'Spa', 'Meeting rooms', 'Free Wi-Fi', 'Free parking', '24-hour front desk' )
		),
	);
	if ( $prices ) {
		$hotel['priceRange'] = kalanara_format_money( min( $prices ) ) . ' – ' . kalanara_format_money( max( $prices ) ) . ' per night';
	}
	if ( $hero_id && wp_get_attachment_url( $hero_id ) ) {
		$hotel['image'] = wp_get_attachment_url( $hero_id );
	}
	return $hotel;
}

function kalanara_room_schema( WP_Post $post ): array {
	$facts = kalanara_room_facts( $post );
	$url   = get_permalink( $post );
	$room  = array(
		'@type'            => 'HotelRoom',
		'@id'              => $url . '#room',
		'name'             => get_the_title( $post ),
		'description'      => get_the_excerpt( $post ),
		'url'              => $url,
		'containedInPlace' => array( '@type' => 'Hotel', '@id' => kalanara_hotel_id(), 'name' => get_bloginfo( 'name' ) ),
	);
	$image = get_the_post_thumbnail_url( $post, 'large' );
	if ( $image ) {
		$room['image'] = $image;
	}
	$graph = array( $room );

	if ( $facts ) {
		$graph[0]['occupancy'] = array( '@type' => 'QuantitativeValue', 'maxValue' => (int) $facts['capacity'], 'unitText' => 'guests' );
		$graph[0]['bed']       = array( '@type' => 'BedDetails', 'typeOfBed' => $facts['bed_configuration'] );
		$graph[0]['floorSize'] = array( '@type' => 'QuantitativeValue', 'value' => (float) $facts['room_size_sqm'], 'unitCode' => 'MTK' ); // MTK = square metre
		$graph[0]['amenityFeature'] = array_map(
			static fn( $name ) => array( '@type' => 'LocationFeatureSpecification', 'name' => $name, 'value' => true ),
			(array) ( $facts['amenities'] ?? array() )
		);
		$graph[] = array(
			'@type'              => 'Offer',
			'itemOffered'        => array( '@id' => $url . '#room' ),
			'url'                => $url,
			'priceCurrency'      => 'IDR',
			'priceSpecification' => array(
				'@type'         => 'UnitPriceSpecification',
				'price'         => (float) $facts['base_price'],
				'priceCurrency' => 'IDR',
				'unitText'      => 'night',
			),
		);
	}
	return array( '@context' => 'https://schema.org', '@graph' => $graph );
}

/**
 * robots.txt: stop crawlers wasting time on search-result variations like
 * /rooms/?check_in=2026-12-10&guests=2 (endless combinations, same content).
 *
 * The booking pages are NOT blocked here on purpose: they carry a "noindex"
 * tag instead (set in Yoast). A page blocked in robots.txt can't be crawled,
 * so Google would never see its noindex tag; a classic SEO mistake.
 */
add_filter( 'robots_txt', function ( string $output, bool $public ) {
	if ( $public ) {
		$output .= "\n# Kalanara: don't crawl availability searches\nDisallow: /*?*check_in=\nDisallow: /*?*ref=\n";
	}
	return $output;
}, 20, 2 );
