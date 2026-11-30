<?php
/**
 * Gewone pagina.
 */
get_header();

while ( have_posts() ) :
	the_post();
	list( $ev_inhoud, $ev_toc ) = ev_inhoud_met_toc( apply_filters( 'the_content', get_the_content() ) );
	?>
	<section class="ev-kop ev-zacht">
		<div class="ev-wrap ev-kop__in">
			<h1><?php the_title(); ?></h1>
			<?php if ( has_excerpt() ) : ?>
				<p class="ev-kop__intro"><?php echo esc_html( get_the_excerpt() ); ?></p>
			<?php endif; ?>
		</div>
	</section>
	<div class="ev-pagina">
		<div class="ev-inhoud">
			<?php
			echo $ev_toc; // phpcs:ignore WordPress.Security.EscapeOutput
			echo $ev_inhoud; // phpcs:ignore WordPress.Security.EscapeOutput
			?>
		</div>
	</div>
	<?php
endwhile;

get_footer();
