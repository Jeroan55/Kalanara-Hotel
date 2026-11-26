<?php
/**
 * Configure Yoast SEO for Kalanara. Run by setup.sh:  wp eval-file /scripts/seo.php
 * File: wordpress/scripts/seo.php
 *
 * Everything here can also be changed by editors in wp-admin → Yoast SEO
 * (see docs/wordpress-editor-guide.md). This script just sets sensible defaults.
 */
if ( ! class_exists( 'WPSEO_Options' ) ) {
	WP_CLI::warning( 'Yoast SEO is not active; skipping SEO settings.' );
	return;
}

$hero_id  = (int) get_option( 'kalanara_media_hero' );
$settings = array(
	// Titles look like "Deluxe Room | Kalanara City Hotel"
	'separator'                => 'sc-pipe',
	'title-page'               => '%%title%% %%sep%% %%sitename%%',
	'title-post'               => '%%title%% %%sep%% %%sitename%% Journal',
	'title-kln_room'           => '%%title%% %%sep%% Boutique hotel room in Jakarta %%sep%% %%sitename%%',
	'title-ptarchive-kln_room' => 'Rooms & Suites %%sep%% %%sitename%%, Jakarta',
	// Meta descriptions fall back to the excerpt (editors fill these in per page)
	'metadesc-page'            => '%%excerpt%%',
	'metadesc-post'            => '%%excerpt%%',
	'metadesc-kln_room'        => '%%excerpt%%',
	'metadesc-ptarchive-kln_room' => 'Compare our Deluxe Room, Executive, Family and Presidential Suites in Jakarta: sizes, beds and live rates. Book direct for the best price.',
	// Thin pages that shouldn't appear in Google
	'noindex-author-wpseo'     => true,
	'disable-author'           => true,   // single-author site: author archives duplicate the blog
	'disable-date'             => true,
	'noindex-tax-post_format'  => true,
	'breadcrumbs-enable'       => false,  // the theme prints its own breadcrumbs
	// Who the site represents (used in structured data / Google's knowledge panel)
	'company_or_person'        => 'company',
	'company_name'             => 'Kalanara City Hotel',
	'website_name'             => 'Kalanara City Hotel',
	// Default image when a page is shared on social media
	'opengraph'                => true,
	'og_default_image_id'      => $hero_id,
	'og_default_image'         => $hero_id ? wp_get_attachment_url( $hero_id ) : '',
);
foreach ( $settings as $key => $value ) {
	WPSEO_Options::set( $key, $value );
}

// The homepage gets its own carefully written title and description
$home = (int) get_option( 'page_on_front' );
if ( $home ) {
	update_post_meta( $home, '_yoast_wpseo_title', 'Kalanara City Hotel | Boutique Hotel in Jakarta with Rooftop Pool' );
	update_post_meta( $home, '_yoast_wpseo_metadesc', 'A 48-room boutique city hotel in Jakarta with a rooftop pool, all-day dining and quiet, design-led rooms. Check availability and book direct.' );
}
WP_CLI::success( 'Yoast SEO configured.' );
