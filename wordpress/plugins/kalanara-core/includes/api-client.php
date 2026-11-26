<?php
/**
 * Server-side connection to the FastAPI reservation system.
 *
 * File: wordpress/plugins/kalanara-core/includes/api-client.php
 *
 * WordPress owns marketing content; the API owns facts that change with the
 * business (price, capacity, beds, amenities). Room pages combine both,
 * linked by the room type "slug" (docs/architecture.md).
 *
 * Responses are cached in WordPress "transients" for 5 minutes, so a busy page
 * doesn't call the API on every visit, and the site still renders if the API
 * is briefly down.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'KALANARA_CACHE_SECONDS', 5 * MINUTE_IN_SECONDS );
define( 'KALANARA_FAILURE_SECONDS', MINUTE_IN_SECONDS );

/** API address used by WordPress's PHP, inside Docker's network. */
function kalanara_api_internal_base(): string {
	$base = getenv( 'KALANARA_API_INTERNAL' );
	return rtrim( $base ? $base : 'http://api:8000/api', '/' );
}

/** API address used by visitors' browsers (JavaScript). */
function kalanara_api_public_base(): string {
	$base = getenv( 'KALANARA_API_PUBLIC' );
	return rtrim( $base ? $base : '/api', '/' );
}

/**
 * GET a JSON resource from the API, with caching.
 *
 * @return array|null Decoded JSON, or null if the API is unavailable.
 */
function kalanara_api_get( string $path ): ?array {
	$cache_key = 'kalanara_api_' . md5( $path );
	$cached    = get_transient( $cache_key );
	if ( is_array( $cached ) ) {
		return isset( $cached['__unavailable'] ) ? null : $cached;
	}

	$response = wp_remote_get(
		kalanara_api_internal_base() . $path,
		array(
			'timeout' => 3, // never let a slow API make the whole page slow
			'headers' => array( 'Accept' => 'application/json' ),
		)
	);
	$status = is_wp_error( $response ) ? 0 : (int) wp_remote_retrieve_response_code( $response );
	$data   = 200 === $status ? json_decode( wp_remote_retrieve_body( $response ), true ) : null;

	if ( ! is_array( $data ) ) {
		$reason = is_wp_error( $response ) ? $response->get_error_message() : "HTTP $status";
		error_log( "Kalanara: API request $path failed ($reason)" );
		// Remember the failure briefly, so we don't wait 3 seconds on every page view
		set_transient( $cache_key, array( '__unavailable' => true ), KALANARA_FAILURE_SECONDS );
		return null;
	}

	set_transient( $cache_key, $data, KALANARA_CACHE_SECONDS );
	return $data;
}

/** All active room types from the API, keyed by slug. */
function kalanara_room_types(): array {
	$by_slug = array();
	foreach ( (array) kalanara_api_get( '/rooms' ) as $room_type ) {
		if ( is_array( $room_type ) && isset( $room_type['slug'] ) ) {
			$by_slug[ $room_type['slug'] ] = $room_type;
		}
	}
	return $by_slug;
}

/** The API slug a Room post is linked to (falls back to the post's own slug). */
function kalanara_room_api_slug( WP_Post $post ): string {
	$slug = (string) get_post_meta( $post->ID, 'kalanara_api_slug', true );
	return '' !== $slug ? $slug : $post->post_name;
}

/** Live facts (price, capacity, beds, size, amenities) for a Room post, or null. */
function kalanara_room_facts( WP_Post $post ): ?array {
	return kalanara_room_types()[ kalanara_room_api_slug( $post ) ] ?? null;
}

/** Clear the cache, e.g. after prices were changed in the staff dashboard. */
function kalanara_clear_api_cache(): void {
	delete_transient( 'kalanara_api_' . md5( '/rooms' ) );
}

function kalanara_format_money( $amount ): string {
	return 'IDR ' . number_format( (float) $amount, 0, '.', ',' );
}
