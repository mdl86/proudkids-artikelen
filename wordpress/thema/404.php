<?php
/**
 * Pagina niet gevonden.
 */
get_header();
?>
<section class="ev-kop ev-zacht">
	<div class="ev-wrap ev-kop__in">
		<h1>Deze pagina bestaat niet</h1>
		<p class="ev-kop__intro">Het adres klopt niet of de pagina is verplaatst. Zoek hieronder of ga terug naar de homepage.</p>
	</div>
</section>
<div class="ev-pagina">
	<?php get_search_form(); ?>
	<p style="padding-top:20px"><a class="ev-knop ev-knop--rand" href="<?php echo esc_url( home_url( '/' ) ); ?>">Naar de homepage</a></p>
</div>
<?php
get_footer();
