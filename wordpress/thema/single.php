<?php
/**
 * Artikel.
 */
get_header();

while ( have_posts() ) :
	the_post();
	$ev_cat = ev_hoofdcategorie();
	list( $ev_inhoud, $ev_toc ) = ev_inhoud_met_toc( apply_filters( 'the_content', get_the_content() ) );
	$ev_werk = get_page_by_path( 'hoe-wij-werken' );
	$ev_meer = get_posts( array(
		'numberposts'  => 3,
		'post__not_in' => array( get_the_ID() ),
		'category__in' => $ev_cat ? array( $ev_cat->term_id ) : array(),
	) );
	if ( ! $ev_meer ) {
		$ev_meer = get_posts( array( 'numberposts' => 3, 'post__not_in' => array( get_the_ID() ) ) );
	}
	?>
	<section class="ev-kop ev-zacht">
		<div class="ev-wrap ev-kop__in">
			<nav class="ev-kruimel" aria-label="Kruimelpad">
				<a href="<?php echo esc_url( home_url( '/' ) ); ?>">Home</a>
				<?php if ( $ev_cat ) : ?>
					<span aria-hidden="true">/</span>
					<a href="<?php echo esc_url( get_category_link( $ev_cat ) ); ?>"><?php echo esc_html( $ev_cat->name ); ?></a>
				<?php endif; ?>
			</nav>
			<h1><?php the_title(); ?></h1>
			<?php if ( has_excerpt() ) : ?>
				<p class="ev-kop__intro"><?php echo esc_html( get_the_excerpt() ); ?></p>
			<?php endif; ?>
			<div class="ev-kop__meta">
				<span>Door de redactie van Proudkids</span>
				<span>Bijgewerkt op <time datetime="<?php echo esc_attr( get_the_modified_date( 'c' ) ); ?>"><?php echo esc_html( ev_datum() ); ?></time></span>
				<span><?php echo esc_html( ev_leestijd() ); ?> minuten leestijd</span>
			</div>
		</div>
	</section>

	<div class="ev-wrap ev-artikel-rij">
		<article class="ev-artikel">
			<?php if ( ev_heeft_betaalde_links( $ev_inhoud ) ) : ?>
				<p class="ev-melding">In dit artikel staan links naar winkels. Koop je daar iets, dan krijgen wij soms een vergoeding.
					<?php if ( $ev_werk ) : ?><a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>#verdienen">Hoe wij geld verdienen</a><?php endif; ?>
				</p>
			<?php endif; ?>
			<?php
			// De inhoudsopgave komt na het blok "In het kort" als het artikel daarmee begint.
			$ev_kort_einde = 0;
			if ( preg_match( '/^\s*<div class="wp-block-group ev-kort">.*?<\/ul>\s*(<\/div>\s*){1,2}/s', $ev_inhoud, $ev_m ) ) {
				$ev_kort_einde = strlen( $ev_m[0] );
			}
			?>
			<?php if ( has_post_thumbnail() ) : ?>
				<figure class="ev-kopbeeld"><?php the_post_thumbnail( 'large', array( 'loading' => 'eager', 'fetchpriority' => 'high' ) ); ?></figure>
			<?php endif; ?>
			<div class="ev-inhoud">
				<?php
				echo substr( $ev_inhoud, 0, $ev_kort_einde ); // phpcs:ignore WordPress.Security.EscapeOutput
				echo $ev_toc; // phpcs:ignore WordPress.Security.EscapeOutput
				// Advertentie tussen de veelgestelde vragen en de bronnen (of na de tekst als er geen bronnenblok is).
				$ev_rest = substr( $ev_inhoud, $ev_kort_einde );
				$ev_adv  = function_exists( 'ev_daisycon_banner' ) ? ev_daisycon_banner( 'breed', 'artikel-onder' ) : '';
				$ev_bron = strpos( $ev_rest, '<div class="wp-block-group ev-bronnen' );
				if ( $ev_adv && false !== $ev_bron ) {
					$ev_rest = substr( $ev_rest, 0, $ev_bron ) . $ev_adv . substr( $ev_rest, $ev_bron );
					$ev_adv  = '';
				}
				echo $ev_rest . $ev_adv; // phpcs:ignore WordPress.Security.EscapeOutput
				?>
			</div>
			<p class="ev-over">
				<strong>Over dit artikel</strong>
				Geschreven door de redactie van Proudkids.<?php if ( false !== strpos( $ev_inhoud, 'ev-bronnen' ) ) : ?> De feiten zijn nagekeken bij de bronnen die in het artikel staan.<?php endif; ?> Dit artikel is algemene informatie en geen medisch advies.
				<?php if ( $ev_werk ) : ?>
					<a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>">Lees hoe wij werken</a> of <a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>#fout-melden">meld een fout</a>.
				<?php endif; ?>
			</p>
		</article>

		<aside class="ev-zij">
			<div class="ev-zijkaart">
				<span class="ev-zijkaart__kop">Andere leeftijd?</span>
				<p>Kies de fase waar jullie in zitten en lees de artikelen die daarbij horen.</p>
				<a class="ev-knop" href="<?php echo esc_url( home_url( '/#keuzehulp' ) ); ?>">Kies een leeftijd</a>
			</div>
			<?php if ( $ev_meer ) : ?>
			<div class="ev-leesook">
				<span class="ev-leesook__kop">Lees ook</span>
				<?php foreach ( $ev_meer as $ev_post ) : ?>
					<a href="<?php echo esc_url( get_permalink( $ev_post ) ); ?>"><?php echo esc_html( get_the_title( $ev_post ) ); ?></a>
				<?php endforeach; ?>
			</div>
			<?php endif; ?>
			<?php
			if ( function_exists( 'ev_daisycon_banner' ) ) {
				echo ev_daisycon_banner( 'blok', 'zijbalk' ); // phpcs:ignore WordPress.Security.EscapeOutput
			}
			?>
		</aside>
	</div>
	<?php
endwhile;

get_footer();
