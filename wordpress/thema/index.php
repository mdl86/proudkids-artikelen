<?php
/**
 * Overzichten: onderwerp, zoekresultaten en het artikelarchief.
 */
get_header();

$ev_titel = 'Alle artikelen';
$ev_intro = '';
if ( is_category() ) {
	$ev_titel = single_cat_title( '', false );
	$ev_intro = wp_strip_all_tags( category_description() );
} elseif ( is_search() ) {
	$ev_titel = 'Zoekresultaten voor "' . get_search_query() . '"';
} elseif ( is_archive() ) {
	$ev_titel = wp_strip_all_tags( get_the_archive_title() );
}
?>
<section class="ev-kop ev-zacht">
	<div class="ev-wrap ev-kop__in">
		<nav class="ev-kruimel" aria-label="Kruimelpad"><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a></nav>
		<h1><?php echo esc_html( $ev_titel ); ?></h1>
		<?php if ( $ev_intro ) : ?>
			<p class="ev-kop__intro"><?php echo esc_html( $ev_intro ); ?></p>
		<?php endif; ?>
	</div>
</section>
<div class="ev-pagina ev-pagina--breed">
	<?php if ( have_posts() ) : ?>
		<div class="ev-lijst">
			<?php
			while ( have_posts() ) {
				the_post();
				ev_kaart( get_post(), true );
			}
			?>
		</div>
		<?php
		if ( function_exists( 'ev_daisycon_banner' ) ) {
			echo ev_daisycon_banner( 'breed', is_search() ? 'zoeken' : 'overzicht' ); // phpcs:ignore WordPress.Security.EscapeOutput
		}
		?>
		<div class="ev-paginering"><?php echo paginate_links( array( 'prev_text' => 'Vorige', 'next_text' => 'Volgende' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?></div>
	<?php elseif ( is_search() ) : ?>
		<p class="ev-leeg">Niets gevonden. Probeer een ander woord, of kies een onderwerp in het menu.</p>
		<div style="padding-top:20px;max-width:560px"><?php get_search_form(); ?></div>
	<?php else : ?>
		<p class="ev-leeg">Hier staan nog geen artikelen.</p>
		<p style="padding-top:20px"><a class="ev-knop ev-knop--rand" href="<?php echo esc_url( home_url( '/' ) ); ?>">Terug naar de homepage</a></p>
	<?php endif; ?>
</div>
<?php
get_footer();
