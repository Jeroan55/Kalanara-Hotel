<?php
/**
 * Site footer. Contact details come from Appearance → Customize → Hotel details.
 * File: wordpress/themes/kalanara/footer.php
 */
$contact = function_exists( 'kalanara_contact' ) ? 'kalanara_contact' : static fn( $key ) => '';
$phone   = $contact( 'phone' );
$socials = array_filter( array(
	'Instagram' => $contact( 'instagram' ),
	'Facebook'  => $contact( 'facebook' ),
	'LinkedIn'  => $contact( 'linkedin' ),
) );
?>
</main>

<footer class="site-footer">
	<div class="container">
		<div class="site-footer__grid">
			<div>
				<a class="wordmark" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="<?php echo esc_attr( get_bloginfo( 'name' ) ); ?>">
					<span class="wordmark__name">KALANARA</span>
					<span class="wordmark__sub">City Hotel</span>
				</a>
				<address><?php echo nl2br( esc_html( $contact( 'address' ) ) ); ?></address>
			</div>
			<div>
				<h2><?php esc_html_e( 'Contact', 'kalanara' ); ?></h2>
				<ul>
					<?php if ( $phone ) : ?>
						<li><a href="tel:<?php echo esc_attr( preg_replace( '/[^0-9+]/', '', $phone ) ); ?>"><?php echo esc_html( $phone ); ?></a> (fictional)</li>
					<?php endif; ?>
					<?php if ( $contact( 'email' ) ) : ?>
						<li><a href="mailto:<?php echo esc_attr( $contact( 'email' ) ); ?>"><?php echo esc_html( $contact( 'email' ) ); ?></a></li>
					<?php endif; ?>
					<li><a href="<?php echo esc_url( home_url( '/contact/' ) ); ?>"><?php esc_html_e( 'Contact form', 'kalanara' ); ?></a></li>
					<li><a href="<?php echo esc_url( home_url( '/booking-confirmation/' ) ); ?>"><?php esc_html_e( 'Find my booking', 'kalanara' ); ?></a></li>
				</ul>
			</div>
			<div>
				<h2><?php esc_html_e( 'Explore', 'kalanara' ); ?></h2>
				<?php
				wp_nav_menu( array(
					'theme_location' => 'footer',
					'container'      => false,
					'depth'          => 1,
					'fallback_cb'    => false,
				) );
				?>
			</div>
			<?php if ( $socials ) : ?>
				<div>
					<h2><?php esc_html_e( 'Follow', 'kalanara' ); ?></h2>
					<ul>
						<?php foreach ( $socials as $name => $url ) : ?>
							<li><a href="<?php echo esc_url( $url ); ?>" rel="noopener"><?php echo esc_html( $name ); ?></a></li>
						<?php endforeach; ?>
					</ul>
				</div>
			<?php endif; ?>
		</div>
		<div class="site-footer__bottom">
			<p>© <?php echo esc_html( wp_date( 'Y' ) ); ?> <?php bloginfo( 'name' ); ?>. <?php esc_html_e( 'A fictional hotel created as an independent portfolio project.', 'kalanara' ); ?></p>
			<p class="site-footer__links">
				<?php if ( get_privacy_policy_url() ) : ?>
					<a href="<?php echo esc_url( get_privacy_policy_url() ); ?>"><?php esc_html_e( 'Privacy', 'kalanara' ); ?></a>
				<?php endif; ?>
				<?php if ( function_exists( 'kalanara_ga4_id' ) && kalanara_ga4_id() ) : ?>
					<button class="link-button" type="button" data-cookie-settings><?php esc_html_e( 'Cookie settings', 'kalanara' ); ?></button>
				<?php endif; ?>
			</p>
		</div>
	</div>
</footer>

<?php wp_footer(); ?>
</body>
</html>
