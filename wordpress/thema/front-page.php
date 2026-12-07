<?php
/**
 * Homepage.
 */
get_header();

$ev_nieuw = get_posts( array( 'numberposts' => 5, 'post_status' => 'publish' ) );
$ev_basis = ev_instelling( 'ev_basis_url' );
if ( ! $ev_basis && $ev_nieuw ) {
	$ev_basis = get_permalink( $ev_nieuw[0] );
}
$ev_keuzes = array();
foreach ( array( 'zwangerschap' => 'Ik ben zwanger', 'baby' => 'Ik heb een baby', 'peuter' => 'Ik heb een peuter', 'kleuter' => 'Ik heb een kleuter', 'schoolkids' => 'Mijn kind zit op de basisschool' ) as $ev_slug => $ev_tekst ) {
	$ev_term = get_term_by( 'slug', $ev_slug, 'category' );
	if ( $ev_term ) {
		$ev_keuzes[ $ev_tekst ] = get_category_link( $ev_term );
	}
}
$ev_onderwerpen = ev_onderwerpen();
?>
<section class="ev-hero ev-zacht">
	<div class="ev-wrap ev-hero__in">
		<div class="ev-hero__tekst">
			<p class="ev-boventitel"><?php echo esc_html( ev_instelling( 'ev_hero_boven' ) ); ?></p>
			<h1><?php echo esc_html( ev_instelling( 'ev_hero_titel' ) ); ?></h1>
			<p class="ev-hero__intro"><?php echo esc_html( ev_instelling( 'ev_hero_intro' ) ); ?></p>
			<div class="ev-hero__knoppen">
				<?php if ( $ev_keuzes ) : ?>
					<a class="ev-knop" href="#keuzehulp">Kies een leeftijd <?php echo ev_icoon( 'pijl', 18 ); ?></a>
				<?php endif; ?>
				<?php if ( $ev_basis ) : ?>
					<a class="ev-knop ev-knop--rand" href="<?php echo esc_url( $ev_basis ); ?>">Lees het nieuwste artikel</a>
				<?php endif; ?>
			</div>
			<ul class="ev-vinkjes">
				<li><span style="color:#1F6B4A;display:flex"><?php echo ev_icoon( 'vink', 18 ); ?></span>Bronnen bij nieuwe artikelen</li>
				<li><span style="color:#1F6B4A;display:flex"><?php echo ev_icoon( 'vink', 18 ); ?></span>Geen medisch advies, wel de weg ernaartoe</li>
				<li><span style="color:#1F6B4A;display:flex"><?php echo ev_icoon( 'vink', 18 ); ?></span>Geen verkooppraat</li>
			</ul>
			<div class="ev-advertentie" style="margin-top:20px">
				<span class="ev-klein" style="display:block;margin-bottom:4px">Advertentie</span>
				<a href="https://jf79.net/c/?si=16616&amp;li=1810680&amp;wi=420918&amp;ws=banner%20groot" rel="sponsored" target="_blank"><img src="https://static-dscn.net/16616/1810680/?wi=420918&amp;ws=banner%20groot" alt="" style="max-width:100%; height:auto; border:none;" /></a>
			</div>
		</div>
		<?php if ( $ev_keuzes ) : ?>
		<div id="keuzehulp" class="ev-keuze">
			<h2>Waar wil je beginnen?</h2>
			<p>Kies de fase waar jullie in zitten. Je krijgt de artikelen die daarbij horen.</p>
			<div class="ev-keuze__lijst">
				<?php foreach ( $ev_keuzes as $ev_tekst => $ev_url ) : ?>
					<a href="<?php echo esc_url( $ev_url ); ?>"><?php echo esc_html( $ev_tekst ); ?><?php echo ev_icoon( 'chevron', 18 ); ?></a>
				<?php endforeach; ?>
			</div>
		</div>
		<?php endif; ?>
	</div>
</section>

<?php if ( $ev_onderwerpen ) : ?>
<section id="onderwerpen" class="ev-wrap ev-sectie">
	<h2 class="ev-sectiekop">Onderwerpen</h2>
	<div class="ev-onderwerpen">
		<?php foreach ( $ev_onderwerpen as $ev_cat ) : ?>
			<a class="ev-onderwerp" href="<?php echo esc_url( get_category_link( $ev_cat ) ); ?>">
				<span class="ev-onderwerp__icoon"><?php echo ev_icoon( $ev_cat->slug, 28 ); ?></span>
				<span class="ev-onderwerp__tekst">
					<span class="ev-onderwerp__naam"><?php echo esc_html( $ev_cat->name ); ?></span>
					<?php if ( $ev_cat->description ) : ?>
						<span class="ev-onderwerp__uitleg"><?php echo esc_html( $ev_cat->description ); ?></span>
					<?php endif; ?>
				</span>
			</a>
		<?php endforeach; ?>
	</div>
</section>
<?php endif; ?>

<?php if ( $ev_nieuw ) : ?>
<section class="ev-zacht">
	<div class="ev-wrap ev-sectie">
		<h2 class="ev-sectiekop">Nieuw en bijgewerkt</h2>
		<div class="ev-nieuw">
			<?php $ev_eerste = array_shift( $ev_nieuw ); ?>
			<a class="ev-uitgelicht" href="<?php echo esc_url( get_permalink( $ev_eerste ) ); ?>">
				<?php echo ev_beeld( $ev_eerste ); ?>
				<span class="ev-uitgelicht__tekst">
					<?php $ev_cat = ev_hoofdcategorie( $ev_eerste ); ?>
					<?php if ( $ev_cat ) : ?><span class="ev-label"><?php echo esc_html( $ev_cat->name ); ?></span><?php endif; ?>
					<span class="ev-uitgelicht__titel"><?php echo esc_html( get_the_title( $ev_eerste ) ); ?></span>
					<span class="ev-uitgelicht__intro"><?php echo esc_html( get_the_excerpt( $ev_eerste ) ); ?></span>
					<span class="ev-klein">Bijgewerkt <?php echo esc_html( ev_datum( $ev_eerste ) ); ?></span>
				</span>
			</a>
			<?php if ( $ev_nieuw ) : ?>
			<div class="ev-nieuw__lijst">
				<?php foreach ( $ev_nieuw as $ev_post ) { ev_kaart( $ev_post ); } ?>
			</div>
			<?php endif; ?>
		</div>
	</div>
</section>
<?php endif; ?>

<?php if ( is_page() && trim( get_post_field( 'post_content', get_queried_object_id() ) ) ) : ?>
<section class="ev-wrap ev-sectie">
	<div class="ev-inhoud">
		<?php
		while ( have_posts() ) {
			the_post();
			the_content();
		}
		?>
	</div>
</section>
<?php endif; ?>

<section class="ev-werkwijze">
	<div class="ev-wrap ev-sectie">
		<h2 class="ev-sectiekop">Zo werken wij</h2>
		<div class="ev-werkwijze__rij">
			<div><h3>Bronnen bij nieuwe artikelen</h3><p>Cijfers, adviezen en regels komen uit openbare bronnen, zoals het Voedingscentrum en de Rijksoverheid. Onder het artikel staat welke.</p></div>
			<div><h3>Geen dokter</h3><p>Wij leggen uit en verwijzen door. Bij zorgen over je kind bel je de huisarts of het consultatiebureau.</p></div>
			<div><h3>Open over geld</h3><p>We verdienen aan sommige links. Bij artikelen met zulke links staat dat erbij.</p></div>
		</div>
	</div>
</section>

<?php if ( ev_instelling( 'ev_mail_actie' ) ) : ?>
<section class="ev-wrap ev-sectie ev-mail">
	<div>
		<h2>Eén mail per maand</h2>
		<p>De nieuwste artikelen voor de leeftijd van jouw kind.</p>
	</div>
	<form method="post" action="<?php echo esc_url( ev_instelling( 'ev_mail_actie' ) ); ?>">
		<div class="ev-mail__veld">
			<label for="ev-mail">E-mailadres</label>
			<input id="ev-mail" type="email" name="<?php echo esc_attr( ev_instelling( 'ev_mail_veld' ) ); ?>" autocomplete="email" required placeholder="naam@voorbeeld.nl">
		</div>
		<button class="ev-knop ev-knop--donker" type="submit">Aanmelden</button>
	</form>
</section>
<?php endif; ?>

<?php
get_footer();
