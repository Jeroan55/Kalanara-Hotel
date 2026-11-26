<?php
/**
 * Plugin Name:       Kalanara Core
 * Description:       Rooms, offers and the booking system connection for Kalanara City Hotel (portfolio project).
 * Version:           1.0.0
 * Requires at least: 6.5
 * Requires PHP:      8.1
 * Author:            Kalanara portfolio project
 * License:           GPL-2.0-or-later
 * Text Domain:       kalanara
 *
 * File: wordpress/plugins/kalanara-core/kalanara-core.php
 *
 * Why a plugin and not the theme? Content types and the booking system are
 * FUNCTIONALITY: they must keep working if the design (theme) is ever replaced.
 */

// Stop direct access: this file must only run inside WordPress.
if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'KALANARA_CORE_VERSION', '1.0.0' );
define( 'KALANARA_CORE_FILE', __FILE__ );
define( 'KALANARA_CORE_DIR', plugin_dir_path( __FILE__ ) );

require_once KALANARA_CORE_DIR . 'includes/api-client.php';
require_once KALANARA_CORE_DIR . 'includes/post-types.php';
require_once KALANARA_CORE_DIR . 'includes/meta-boxes.php';
require_once KALANARA_CORE_DIR . 'includes/settings.php';
require_once KALANARA_CORE_DIR . 'includes/render.php';
require_once KALANARA_CORE_DIR . 'includes/shortcodes.php';
require_once KALANARA_CORE_DIR . 'includes/assets.php';
require_once KALANARA_CORE_DIR . 'includes/admin-columns.php';
require_once KALANARA_CORE_DIR . 'includes/seo.php';
require_once KALANARA_CORE_DIR . 'includes/security.php';

// Pretty URLs like /rooms/deluxe-room/ need WordPress to rebuild its URL rules once.
register_activation_hook( __FILE__, function () {
	kalanara_register_post_types();
	flush_rewrite_rules();
} );
register_deactivation_hook( __FILE__, 'flush_rewrite_rules' );
