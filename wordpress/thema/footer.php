<?php
/**
 * Voet van elke pagina.
 */
$ev_werk = get_page_by_path( 'hoe-wij-werken' );
?>
</main>
<footer class="ev-footer">
	<div class="ev-wrap ev-footer__in">
		<div class="ev-footer__kolommen">
			<div>
				<span class="ev-logo__woord">proud<span>kids</span></span>
				<span class="ev-footer__slogan">Eerlijke uitleg voor ouders, zonder verkooppraat.</span>
			</div>
			<div>
				<span class="ev-footer__kop">Onderwerpen</span>
				<ul>
					<?php foreach ( ev_onderwerpen() as $ev_cat ) : ?>
						<li><a href="<?php echo esc_url( get_category_link( $ev_cat ) ); ?>"><?php echo esc_html( $ev_cat->name ); ?></a></li>
					<?php endforeach; ?>
				</ul>
			</div>
			<?php if ( $ev_werk ) : ?>
			<div>
				<span class="ev-footer__kop">Over ons</span>
				<ul>
					<li><a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>">Hoe wij werken</a></li>
					<li><a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>#producten">Hoe wij over producten schrijven</a></li>
					<li><a href="<?php echo esc_url( get_permalink( $ev_werk ) ); ?>#verdienen">Hoe wij geld verdienen</a></li>
				</ul>
			</div>
			<?php endif; ?>
			<div>
				<span class="ev-footer__kop">Service</span>
				<?php
				wp_nav_menu( array(
					'theme_location' => 'footer',
					'container'      => false,
					'depth'          => 1,
					'fallback_cb'    => 'ev_footer_terugval',
				) );
				?>
			</div>
		</div>
		<p class="ev-footer__onder">© <?php echo esc_html( wp_date( 'Y' ) ); ?> <?php echo esc_html( ev_instelling( 'ev_footer_tekst' ) ); ?></p>
	</div>
</footer>
<?php wp_footer(); ?>
</body>
</html>
