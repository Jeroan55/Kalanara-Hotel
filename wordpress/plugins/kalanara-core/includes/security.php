<?php
/**
 * WordPress hardening.
 *
 * File: wordpress/plugins/kalanara-core/includes/security.php
 * Overview and reasoning: docs/security.md
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* ---------------------------------------------------------------
 * 1. Fewer doors: switch off features this site doesn't use.
 * ------------------------------------------------------------- */

// XML-RPC: an old remote-publishing API, a favourite target for password guessing
add_filter( 'xmlrpc_enabled', '__return_false' );
add_filter( 'wp_headers', function ( array $headers ): array {
	unset( $headers['X-Pingback'] );
	return $headers;
} );

// Don't advertise the WordPress version (helps attackers pick known exploits)
remove_action( 'wp_head', 'wp_generator' );
add_filter( 'the_generator', '__return_empty_string' );

/* ---------------------------------------------------------------
 * 2. Don't reveal usernames (half of what a password guesser needs).
 * ------------------------------------------------------------- */

// /?author=1 normally redirects to /author/<username>/
add_action( 'template_redirect', function () {
	if ( is_author() || isset( $_GET['author'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification -- read-only check
		wp_safe_redirect( home_url( '/' ), 301 );
		exit;
	}
} );

// The REST API lists users at /wp-json/wp/v2/users; hide it from visitors
add_filter( 'rest_endpoints', function ( array $endpoints ): array {
	if ( ! is_user_logged_in() ) {
		unset( $endpoints['/wp/v2/users'], $endpoints['/wp/v2/users/(?P<id>[\d]+)'] );
	}
	return $endpoints;
} );

/* ---------------------------------------------------------------
 * 3. Limit failed logins: 5 per address per 15 minutes.
 * ------------------------------------------------------------- */

define( 'KALANARA_LOGIN_LIMIT', 5 );
define( 'KALANARA_LOGIN_WINDOW', 15 * MINUTE_IN_SECONDS );

/**
 * The visitor's IP address. Behind the reverse proxy (production) every request
 * arrives from the proxy, so we trust X-Forwarded-For only when told to
 * (KALANARA_TRUSTED_PROXY=1); otherwise anyone could fake the header.
 */
function kalanara_client_ip(): string {
	$ip = $_SERVER['REMOTE_ADDR'] ?? '';
	if ( getenv( 'KALANARA_TRUSTED_PROXY' ) === '1' && ! empty( $_SERVER['HTTP_X_FORWARDED_FOR'] ) ) {
		$chain = array_map( 'trim', explode( ',', (string) $_SERVER['HTTP_X_FORWARDED_FOR'] ) );
		$ip    = end( $chain ); // the address our own proxy saw (the last hop it appended)
	}
	return (string) filter_var( $ip, FILTER_VALIDATE_IP ) ?: 'unknown';
}

function kalanara_login_key(): string {
	return 'kalanara_login_fail_' . md5( kalanara_client_ip() );
}

function kalanara_login_locked(): bool {
	return (int) get_transient( kalanara_login_key() ) >= KALANARA_LOGIN_LIMIT;
}

// Refuse before the password is even checked while the address is locked out
add_filter( 'authenticate', function ( $user ) {
	if ( kalanara_login_locked() ) {
		return new WP_Error( 'kalanara_locked', __( 'Too many failed login attempts. Please wait 15 minutes and try again.', 'kalanara' ) );
	}
	return $user;
}, 30 );

add_action( 'wp_login_failed', function () {
	$key = kalanara_login_key();
	set_transient( $key, (int) get_transient( $key ) + 1, KALANARA_LOGIN_WINDOW );
} );

add_action( 'wp_login', function () {
	delete_transient( kalanara_login_key() );
} );

// One vague message for every failure: don't say whether the username exists
add_filter( 'login_errors', function () {
	return kalanara_login_locked()
		? esc_html__( 'Too many failed login attempts. Please wait 15 minutes and try again.', 'kalanara' )
		: esc_html__( 'Incorrect username or password.', 'kalanara' );
} );

/* ---------------------------------------------------------------
 * 4. Security headers on the public site.
 * ------------------------------------------------------------- */

/** Origin (scheme://host:port) of a URL, or '' for relative URLs like "/api". */
function kalanara_origin( string $url ): string {
	$parts = wp_parse_url( $url );
	if ( empty( $parts['scheme'] ) || empty( $parts['host'] ) ) {
		return '';
	}
	return $parts['scheme'] . '://' . $parts['host'] . ( isset( $parts['port'] ) ? ':' . $parts['port'] : '' );
}

/**
 * Content-Security-Policy: the list of places this site may load things from.
 * Sent as REPORT-ONLY for now: browsers log violations (DevTools → Console)
 * without blocking anything, because plugins add scripts we don't control.
 * Once the console stays clean, switch the header name to enforce it.
 */
function kalanara_csp(): string {
	$api = kalanara_origin( kalanara_api_public_base() );
	$ga  = 'https://www.googletagmanager.com https://*.google-analytics.com https://*.analytics.google.com';
	return implode( '; ', array(
		"default-src 'self'",
		"script-src 'self' 'unsafe-inline' https://www.googletagmanager.com",
		"style-src 'self' 'unsafe-inline'",
		"img-src 'self' data: $ga",
		trim( "connect-src 'self' $api" ) . " $ga",
		"frame-src https://maps.google.com https://www.google.com",
		"font-src 'self'",
		"object-src 'none'",
		"base-uri 'self'",
		"form-action 'self'",
		"frame-ancestors 'self'",
	) );
}

add_action( 'send_headers', function () {
	if ( is_admin() ) {
		return; // wp-admin sends its own headers
	}
	header( 'X-Content-Type-Options: nosniff' );
	header( 'Referrer-Policy: strict-origin-when-cross-origin' );
	header( 'X-Frame-Options: SAMEORIGIN' );
	header( 'Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=()' );
	header( 'Content-Security-Policy-Report-Only: ' . kalanara_csp() );
} );
