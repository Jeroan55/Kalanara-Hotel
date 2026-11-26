<?php
/**
 * Site header (from the prototype). File: wordpress/themes/kalanara/header.php
 */
$overlay = is_front_page() ? ' site-header--overlay' : '';
$rooms   = function_exists( 'kalanara_rooms_url' ) ? kalanara_rooms_url() : home_url( '/rooms/' );
?>
<!doctype html>
<html <?php language_attributes(); ?> class="no-js">
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<script>document.documentElement.classList.replace("no-js", "js");</script>
	<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link" href="#main"><?php esc_html_e( 'Skip to main content', 'kalanara' ); ?></a>
<p class="demo-notice"><?php esc_html_e( 'Portfolio demonstration: Kalanara is a fictional hotel. No real bookings or payments are made.', 'kalanara' ); ?></p>

<header class="site-header<?php echo esc_attr( $overlay ); ?>" data-header>
	<div class="container site-header__inner">
		<a class="wordmark" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="<?php echo esc_attr( get_bloginfo( 'name' ) . ', ' . __( 'home', 'kalanara' ) ); ?>">
			<span class="wordmark__name">KALANARA</span>
			<span class="wordmark__sub">City Hotel</span>
		</a>
		<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" data-nav-toggle>
			<span class="nav-toggle__bars" aria-hidden="true"></span>
			<span><?php esc_html_e( 'Menu', 'kalanara' ); ?></span>
		</button>
		<nav class="site-nav" id="site-nav" aria-label="<?php esc_attr_e( 'Main', 'kalanara' ); ?>" data-nav>
			<?php
			wp_nav_menu( array(
				'theme_location' => 'primary',
				'container'      => false,
				'menu_class'     => 'site-nav__list',
				'depth'          => 1,
				'fallback_cb'    => false,
			) );
			?>
			<a class="btn btn--primary site-nav__cta" href="<?php echo esc_url( $rooms ); ?>"><?php esc_html_e( 'Book now', 'kalanara' ); ?></a>
		</nav>
	</div>
</header>

<main id="main">
