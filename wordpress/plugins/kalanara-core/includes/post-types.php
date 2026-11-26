<?php
/**
 * Custom content types: Rooms and Offers.
 *
 * File: wordpress/plugins/kalanara-core/includes/post-types.php
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action( 'init', 'kalanara_register_post_types' );

function kalanara_register_post_types(): void {
	register_post_type(
		'kln_room',
		array(
			'labels'        => array(
				'name'          => __( 'Rooms', 'kalanara' ),
				'singular_name' => __( 'Room', 'kalanara' ),
				'add_new_item'  => __( 'Add room page', 'kalanara' ),
				'edit_item'     => __( 'Edit room page', 'kalanara' ),
				'all_items'     => __( 'All rooms', 'kalanara' ),
			),
			'description'   => 'Marketing pages for each room type. Prices and capacity come from the booking system.',
			'public'        => true,
			'has_archive'   => 'rooms',                         // the listing lives at /rooms/
			'rewrite'       => array( 'slug' => 'rooms', 'with_front' => false ), // /rooms/deluxe-room/
			'menu_icon'     => 'dashicons-building',
			'menu_position' => 20,
			'supports'      => array( 'title', 'editor', 'excerpt', 'thumbnail', 'page-attributes', 'custom-fields', 'revisions' ),
			'show_in_rest'  => true,                            // Gutenberg editor + /wp-json/wp/v2/rooms
			'rest_base'     => 'rooms',
			// A new room page starts with this layout, so editors know what to write
			'template'      => array(
				array( 'core/paragraph', array( 'placeholder' => 'Describe the room in 2–3 sentences: the feeling, the view, what makes it special.' ) ),
				array( 'core/paragraph', array( 'placeholder' => 'Practical details: bed options, bathroom, who it suits best.' ) ),
			),
		)
	);

	register_post_type(
		'kln_offer',
		array(
			'labels'             => array(
				'name'          => __( 'Offers', 'kalanara' ),
				'singular_name' => __( 'Offer', 'kalanara' ),
				'add_new_item'  => __( 'Add offer', 'kalanara' ),
				'edit_item'     => __( 'Edit offer', 'kalanara' ),
			),
			'description'        => 'Promotions shown on the homepage.',
			'public'             => false,  // no page of its own; shown via [kalanara_offers]
			'show_ui'            => true,
			'show_in_rest'       => true,
			'rest_base'          => 'offers',
			'menu_icon'          => 'dashicons-tag',
			'menu_position'      => 21,
			'supports'           => array( 'title', 'excerpt', 'thumbnail', 'page-attributes', 'custom-fields' ),
		)
	);

	// Meta fields: registered so they're validated, saved and visible in the REST API
	$meta = array(
		'kln_room'  => array(
			'kalanara_api_slug'   => 'sanitize_title',
			'kalanara_view'       => 'sanitize_text_field',
			'kalanara_highlights' => 'sanitize_text_field',
		),
		'kln_offer' => array(
			'kalanara_label' => 'sanitize_text_field',
			'kalanara_terms' => 'sanitize_text_field',
			'kalanara_link'  => 'esc_url_raw',
		),
	);
	foreach ( $meta as $post_type => $fields ) {
		foreach ( $fields as $key => $sanitize ) {
			register_post_meta(
				$post_type,
				$key,
				array(
					'type'              => 'string',
					'single'            => true,
					'default'           => '',
					'show_in_rest'      => true,
					'sanitize_callback' => $sanitize,
					'auth_callback'     => static fn() => current_user_can( 'edit_posts' ),
				)
			);
		}
	}
}
