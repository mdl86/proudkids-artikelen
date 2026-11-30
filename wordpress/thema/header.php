<?php
/**
 * Kop van elke pagina.
 */
?><!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo( 'charset' ); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link" href="#inhoud">Naar de inhoud</a>
<header class="ev-header">
	<div class="ev-wrap ev-header__in">
		<a class="ev-logo" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="<?php echo esc_attr( get_bloginfo( 'name' ) ); ?>, naar de homepage">
			<span class="ev-logo__blok"><?php echo ev_icoon( 'hart', 18 ); ?></span>
			<span class="ev-logo__woord">proud<span>kids</span></span>
		</a>
		<nav class="ev-nav" aria-label="Hoofdmenu">
			<?php
			wp_nav_menu( array(
				'theme_location' => 'hoofd',
				'container'      => false,
				'depth'          => 1,
				'fallback_cb'    => 'ev_menu_terugval',
			) );
			?>
		</nav>
		<div class="ev-header__acties">
			<button class="ev-icoonknop" type="button" data-ev-toggle="ev-zoek" aria-expanded="false" aria-controls="ev-zoek" aria-label="Zoeken"><?php echo ev_icoon( 'zoek' ); ?></button>
			<button class="ev-icoonknop ev-menuknop" type="button" data-ev-toggle="ev-mobielmenu" aria-expanded="false" aria-controls="ev-mobielmenu" aria-label="Menu"><?php echo ev_icoon( 'menu' ); ?></button>
			<a class="ev-knop ev-knop--donker ev-knop--klein ev-header__cta" href="<?php echo esc_url( home_url( '/#keuzehulp' ) ); ?>">Kies een leeftijd</a>
		</div>
	</div>
	<div id="ev-zoek" class="ev-zoekbalk" hidden>
		<div class="ev-wrap"><?php get_search_form(); ?></div>
	</div>
	<nav id="ev-mobielmenu" class="ev-mobielmenu" aria-label="Menu" hidden>
		<?php
		wp_nav_menu( array(
			'theme_location' => 'hoofd',
			'container'      => false,
			'depth'          => 1,
			'fallback_cb'    => 'ev_menu_terugval',
		) );
		?>
	</nav>
</header>
<main id="inhoud">
