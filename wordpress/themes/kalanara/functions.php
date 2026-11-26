<?php
/**
 * Kalanara theme setup: design only. Rooms, offers and booking live in the
 * Kalanara Core plugin, so changing the theme never breaks reservations.
 *
 * File: wordpress/themes/kalanara/functions.php
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'KALANARA_THEME_VERSION', '1.1.0' );

add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );          // WordPress (and Yoast) manage <title>
	add_theme_support( 'post-thumbnails' );    // featured images
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script', 'navigation-widgets' ) );
	add_theme_support( 'editor-styles' );
	// The block editor previews content with the real site styles
	add_editor_style( array( 'assets/css/tokens.css', 'assets/css/base.css', 'assets/css/components.css',
		'assets/css/pages/home.css', 'assets/css/pages/info.css', 'assets/css/wp.css' ) );

	// Pages get an "Excerpt" box: it's shown as the lead text under the page title
	add_post_type_support( 'page', 'excerpt' );
	// Show only our own patterns, so editors pick sections that match the design
	remove_theme_support( 'core-block-patterns' );

	register_nav_menus( array(
		'primary' => __( 'Main navigation', 'kalanara' ),
		'footer'  => __( 'Footer: Explore', 'kalanara' ),
	) );
} );

/* Patterns in /patterns are registered automatically; this gives them a category. */
add_action( 'init', function () {
	register_block_pattern_category( 'kalanara', array(
		'label'       => __( 'Kalanara sections', 'kalanara' ),
		'description' => __( 'Pre-designed sections in the hotel style.', 'kalanara' ),
	) );
} );

add_action( 'wp_enqueue_scripts', function () {
	$uri   = get_theme_file_uri( 'assets/css/' );
	$files = array( 'tokens', 'base', 'components', 'pages/home', 'pages/rooms', 'pages/info', 'pages/booking', 'wp' );
	$deps  = array();
	foreach ( $files as $file ) {
		$handle = 'kalanara-' . str_replace( '/', '-', $file );
		wp_enqueue_style( $handle, $uri . $file . '.css', $deps, KALANARA_THEME_VERSION );
		$deps = array( $handle ); // load in order: later files build on earlier ones
	}
	wp_enqueue_script_module( 'kalanara-main', get_theme_file_uri( 'assets/js/main.js' ), array(), KALANARA_THEME_VERSION );
} );

/* ---------- Performance ---------- */
// Emoji support script + styles: ~15 KB on every page; modern devices show emoji natively
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
remove_action( 'admin_print_scripts', 'print_emoji_detection_script' );
remove_action( 'admin_print_styles', 'print_emoji_styles' );
add_filter( 'emoji_svg_url', '__return_false' );

// Start downloading the fonts immediately (only if they've been added to assets/fonts)
add_action( 'wp_head', function () {
	foreach ( array( 'jost-variable.woff2', 'cormorant-garamond-500.woff2' ) as $font ) {
		if ( file_exists( get_theme_file_path( 'assets/fonts/' . $font ) ) ) {
			printf( '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n", esc_url( get_theme_file_uri( 'assets/fonts/' . $font ) ) );
		}
	}
}, 2 );

/* Menu links get the prototype's class, so the existing CSS styles them. */
add_filter( 'nav_menu_link_attributes', function ( array $atts, $item, $args ) {
	if ( isset( $args->theme_location ) && 'primary' === $args->theme_location ) {
		$atts['class'] = 'site-nav__link';
	}
	return $atts;
}, 10, 3 );

/* Rooms listing (/rooms/): all rooms, in the editor's chosen order. */
add_action( 'pre_get_posts', function ( WP_Query $query ) {
	if ( ! is_admin() && $query->is_main_query() && $query->is_post_type_archive( 'kln_room' ) ) {
		$query->set( 'posts_per_page', -1 );
		$query->set( 'orderby', array( 'menu_order' => 'ASC', 'title' => 'ASC' ) );
	}
} );

add_filter( 'excerpt_length', static fn() => 28 );
add_filter( 'excerpt_more', static fn() => '…' );

/** Small helper: is the Kalanara Core plugin active? Templates degrade gracefully without it. */
function kalanara_has_core(): bool {
	return function_exists( 'kalanara_render_room_card' );
}

/** Breadcrumb trail for the page heading band. */
function kalanara_breadcrumbs( array $trail ): void {
	echo '<nav class="breadcrumb" aria-label="' . esc_attr__( 'Breadcrumb', 'kalanara' ) . '"><ol>';
	echo '<li><a href="' . esc_url( home_url( '/' ) ) . '">' . esc_html__( 'Home', 'kalanara' ) . '</a></li>';
	foreach ( $trail as $i => [ $label, $url ] ) {
		$last = array_key_last( $trail ) === $i;
		echo $last || ! $url
			? '<li><span aria-current="page">' . esc_html( $label ) . '</span></li>'
			: '<li><a href="' . esc_url( $url ) . '">' . esc_html( $label ) . '</a></li>';
	}
	echo '</ol></nav>';
}
