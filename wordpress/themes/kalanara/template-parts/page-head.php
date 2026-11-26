<?php
/**
 * Heading band at the top of inner pages.
 * Usage: get_template_part( 'template-parts/page-head', null, array( 'title' => ..., 'lead' => ..., 'trail' => array( array( 'Label', 'url' ) ) ) );
 * File: wordpress/themes/kalanara/template-parts/page-head.php
 */
$title = $args['title'] ?? get_the_title();
$lead  = $args['lead'] ?? '';
$trail = $args['trail'] ?? array( array( $title, '' ) );
?>
<section class="page-head" aria-labelledby="page-title">
	<div class="container">
		<?php kalanara_breadcrumbs( $trail ); ?>
		<?php if ( ! empty( $args['eyebrow'] ) ) : ?><p class="eyebrow"><?php echo esc_html( $args['eyebrow'] ); ?></p><?php endif; ?>
		<h1 id="page-title"><?php echo esc_html( $title ); ?></h1>
		<?php if ( $lead ) : ?><p class="lead"><?php echo esc_html( $lead ); ?></p><?php endif; ?>
	</div>
</section>
