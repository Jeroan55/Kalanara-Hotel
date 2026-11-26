<?php /** Search form. File: wordpress/themes/kalanara/searchform.php */
$field_id = 'search-' . wp_unique_id();
?>
<form role="search" method="get" class="search-form" action="<?php echo esc_url( home_url( '/' ) ); ?>">
	<label class="visually-hidden" for="<?php echo esc_attr( $field_id ); ?>"><?php esc_html_e( 'Search the journal', 'kalanara' ); ?></label>
	<input id="<?php echo esc_attr( $field_id ); ?>" type="search" name="s" value="<?php echo esc_attr( get_search_query() ); ?>" placeholder="<?php esc_attr_e( 'Search articles…', 'kalanara' ); ?>">
	<button class="btn btn--primary" type="submit"><?php esc_html_e( 'Search', 'kalanara' ); ?></button>
</form>
