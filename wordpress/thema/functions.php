<?php
/**
 * Proudkids: functies van het thema.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'EV_VERSIE', '1.0.6' );

require get_template_directory() . '/inc/overzetten.php';

require get_template_directory() . '/inc/inhoud.php';
require get_template_directory() . '/inc/rekenhulpen.php';

/* ---------- Basis ---------- */

add_action( 'after_setup_theme', function () {
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script' ) );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'editor-styles' );
	add_editor_style( 'style.css' );
	add_image_size( 'ev-kaart', 960, 520, true );
	register_nav_menus( array(
		'hoofd'  => 'Hoofdmenu',
		'footer' => 'Footer: servicelinks',
	) );
} );

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'proudkids', get_stylesheet_uri(), array(), EV_VERSIE );
	wp_enqueue_script( 'proudkids', get_template_directory_uri() . '/assets/js/site.js', array(), EV_VERSIE, array( 'strategy' => 'defer', 'in_footer' => true ) );
} );

add_action( 'wp_head', function () {
	$map = get_template_directory_uri() . '/assets/fonts/';
	echo '<link rel="preload" href="' . esc_url( $map . 'inter-latin-wght-normal.woff2' ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
	echo '<link rel="preload" href="' . esc_url( $map . 'space-grotesk-latin-wght-normal.woff2' ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
}, 1 );

// Minder ballast in de <head>.
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
remove_action( 'wp_head', 'wp_generator' );

/* ---------- Geen reacties: de site heeft geen klantcontact ---------- */

add_filter( 'comments_open', '__return_false', 20 );
add_filter( 'pings_open', '__return_false', 20 );
add_filter( 'comments_array', '__return_empty_array', 20 );
add_action( 'admin_menu', function () {
	remove_menu_page( 'edit-comments.php' );
} );
add_action( 'init', function () {
	remove_post_type_support( 'post', 'comments' );
	remove_post_type_support( 'page', 'comments' );
} );

add_filter( 'excerpt_length', function () {
	return 28;
} );
add_filter( 'excerpt_more', function () {
	return '…';
} );
add_action( 'init', function () {
	add_post_type_support( 'page', 'excerpt' );
} );

/* ---------- Instellingen (Weergave > Customizer) ---------- */

function ev_instelling( $naam ) {
	$standaard = array(
		'ev_hero_boven'   => 'Voor ouders van nu',
		'ev_hero_titel'   => 'Eerlijke uitleg voor ouders, van zwangerschap tot schoolkind.',
		'ev_hero_intro'   => 'Slapen, eten, zindelijk worden, babyspullen en regelzaken: wij leggen in gewone taal uit hoe het zit en waar je op kunt letten. Voor wie het niet perfect doet, maar wel met liefde.',
		'ev_basis_url'    => '',
		'ev_footer_tekst' => 'proudkids.nl. De informatie op deze site is algemeen en geen medisch of persoonlijk advies. Twijfel je over de gezondheid van je kind, bel dan je huisarts of het consultatiebureau.',
		'ev_email'        => 'info@proudkids.nl',
		'ev_mail_actie'   => '',
		'ev_mail_veld'    => 'email',
	);
	return get_theme_mod( $naam, isset( $standaard[ $naam ] ) ? $standaard[ $naam ] : '' );
}

add_action( 'customize_register', function ( $c ) {
	$c->add_section( 'ev_site', array( 'title' => 'Proudkids', 'priority' => 30 ) );
	$velden = array(
		'ev_hero_boven'   => array( 'Homepage: regel boven de titel', 'text' ),
		'ev_hero_titel'   => array( 'Homepage: titel', 'text' ),
		'ev_hero_intro'   => array( 'Homepage: inleiding', 'textarea' ),
		'ev_basis_url'    => array( 'Homepage: link van de knop "Lees het nieuwste artikel" (leeg = nieuwste artikel)', 'url' ),
		'ev_footer_tekst' => array( 'Footer: regel onderaan (na het jaartal)', 'textarea' ),
		'ev_email'        => array( 'Contactadres (e-mail)', 'email' ),
		'ev_mail_actie'   => array( 'Nieuwsbrief: adres waar het formulier naartoe gaat (leeg = blok verbergen)', 'url' ),
		'ev_mail_veld'    => array( 'Nieuwsbrief: naam van het e-mailveld bij je aanbieder', 'text' ),
	);
	foreach ( $velden as $id => $veld ) {
		$schoon = 'sanitize_text_field';
		if ( 'url' === $veld[1] ) {
			$schoon = 'esc_url_raw';
		} elseif ( 'email' === $veld[1] ) {
			$schoon = 'sanitize_email';
		} elseif ( 'textarea' === $veld[1] ) {
			$schoon = 'sanitize_textarea_field';
		}
		$c->add_setting( $id, array( 'default' => ev_instelling( $id ), 'sanitize_callback' => $schoon ) );
		$c->add_control( $id, array( 'label' => $veld[0], 'section' => 'ev_site', 'type' => $veld[1] ) );
	}
} );

add_shortcode( 'ev_email', function () {
	// Nooit terugvallen op het beheerdersadres: dat is privé. Alleen een adres op het eigen domein mag publiek.
	$adres = ev_instelling( 'ev_email' );
	if ( ! $adres || ! preg_match( '/@proudkids\\.nl$/i', $adres ) ) {
		$adres = 'info@proudkids.nl';
	}
	$adres = antispambot( $adres );
	return '<a href="mailto:' . esc_attr( $adres ) . '">' . esc_html( $adres ) . '</a>';
} );

/* ---------- Iconen ---------- */

function ev_icoon( $naam, $maat = 20 ) {
	$paden = array(
		'hart'           => '<path fill="currentColor" stroke="none" d="M12 20.5s-7.5-4.7-7.5-10.4A4.3 4.3 0 0 1 12 7.4a4.3 4.3 0 0 1 7.5 2.7c0 5.7-7.5 10.4-7.5 10.4z"/>',
		'zoek'           => '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
		'menu'           => '<path d="M4 7h16M4 12h16M4 17h16"/>',
		'pijl'           => '<path d="M5 12h14M13 6l6 6-6 6"/>',
		'chevron'        => '<path d="M9 6l6 6-6 6"/>',
		'vink'           => '<path d="M5 12l5 5 9-10"/>',
		'zwangerschap'   => '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
		'baby'           => '<path d="M9 3h6M10 3v3M14 3v3M8 9a2 2 0 0 1 2-3h4a2 2 0 0 1 2 3v10a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2zM8 13h8"/>',
		'peuter'         => '<rect x="3" y="12" width="8" height="8" rx="1"/><rect x="13" y="12" width="8" height="8" rx="1"/><rect x="8" y="3" width="8" height="8" rx="1"/>',
		'kleuter'        => '<path d="M4 20l1-5L16 4l4 4L9 19zM14 6l4 4"/>',
		'schoolkids'     => '<path d="M9 6V5a3 3 0 0 1 6 0v1M6 9a3 3 0 0 1 3-3h6a3 3 0 0 1 3 3v10a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2zM9 13h6v3H9z"/>',
	);
	if ( ! isset( $paden[ $naam ] ) ) {
		$naam = 'hart';
	}
	return '<svg aria-hidden="true" focusable="false" width="' . (int) $maat . '" height="' . (int) $maat . '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' . $paden[ $naam ] . '</svg>';
}

/* ---------- Sjabloonhulpjes ---------- */

/**
 * Datum in het Nederlands, ook als de sitetaal anders staat.
 */
function ev_datum( $post = null ) {
	$maanden = array( 1 => 'januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december' );
	$tijd    = get_post_modified_time( 'U', false, $post );
	return wp_date( 'j', $tijd ) . ' ' . $maanden[ (int) wp_date( 'n', $tijd ) ] . ' ' . wp_date( 'Y', $tijd );
}

function ev_leestijd( $post = null ) {
	$woorden = str_word_count( wp_strip_all_tags( get_post_field( 'post_content', $post ) ) );
	return max( 1, (int) ceil( $woorden / 220 ) );
}

function ev_hoofdcategorie( $post = null ) {
	$cats = get_the_category( $post ? $post->ID : get_the_ID() );
	foreach ( $cats as $cat ) {
		if ( 'uncategorized' !== $cat->slug && 'geen-categorie' !== $cat->slug ) {
			return $cat;
		}
	}
	return null;
}

function ev_onderwerpen() {
	return get_categories( array(
		'hide_empty' => false,
		'parent'     => 0,
		'exclude'    => array( (int) get_option( 'default_category' ) ),
		'orderby'    => 'term_id',
		'number'     => 6,
	) );
}

function ev_menu_terugval() {
	echo '<ul>';
	foreach ( ev_onderwerpen() as $cat ) {
		$actief = ( is_category( $cat->term_id ) || ( is_single() && has_category( $cat->term_id ) ) ) ? ' class="current-cat"' : '';
		echo '<li' . $actief . '><a href="' . esc_url( get_category_link( $cat ) ) . '">' . esc_html( $cat->name ) . '</a></li>';
	}
	echo '</ul>';
}

function ev_footer_terugval() {
	echo '<ul>';
	$werk = get_page_by_path( 'hoe-wij-werken' );
	if ( $werk ) {
		$url = get_permalink( $werk );
		echo '<li><a href="' . esc_url( $url ) . '#contact">Contact</a></li>';
		echo '<li><a href="' . esc_url( $url ) . '#fout-melden">Fout melden</a></li>';
	}
	if ( get_privacy_policy_url() ) {
		echo '<li><a href="' . esc_url( get_privacy_policy_url() ) . '">Privacy en cookies</a></li>';
	}
	echo '</ul>';
}

function ev_kaart( $post, $rand = false ) {
	$cat = ev_hoofdcategorie( $post );
	echo '<a class="ev-kaart' . ( $rand ? ' ev-kaart--rand' : '' ) . '" href="' . esc_url( get_permalink( $post ) ) . '"><span class="ev-kaart__tekst">';
	if ( $cat ) {
		echo '<span class="ev-kaart__cat">' . esc_html( $cat->name ) . '</span>';
	}
	echo '<span class="ev-kaart__titel">' . esc_html( get_the_title( $post ) ) . '</span></span>' . ev_icoon( 'chevron' ) . '</a>';
}

function ev_beeld( $post, $maat = 'ev-kaart' ) {
	if ( has_post_thumbnail( $post ) ) {
		return get_the_post_thumbnail( $post, $maat, array( 'loading' => 'lazy' ) );
	}
	return '<img src="' . esc_url( get_template_directory_uri() . '/assets/img/proudkids.svg' ) . '" alt="" width="1200" height="520" loading="lazy">';
}

/**
 * Geeft de inhoud terug met ankers op de tussenkoppen, plus de inhoudsopgave.
 */
function ev_inhoud_met_toc( $inhoud ) {
	$koppen = array();
	$inhoud = preg_replace_callback( '/<h2([^>]*)>(.*?)<\/h2>/is', function ( $m ) use ( &$koppen ) {
		$tekst = trim( wp_strip_all_tags( $m[2] ) );
		if ( '' === $tekst ) {
			return $m[0];
		}
		if ( preg_match( '/\sid="([^"]+)"/', $m[1], $id ) ) {
			$anker = $id[1];
			$attr  = $m[1];
		} else {
			$anker = sanitize_title( $tekst );
			$attr  = $m[1] . ' id="' . esc_attr( $anker ) . '"';
		}
		$koppen[] = array( $anker, $tekst );
		return '<h2' . $attr . '>' . $m[2] . '</h2>';
	}, $inhoud );

	$toc = '';
	if ( count( $koppen ) >= 3 ) {
		$toc = '<nav class="ev-toc" aria-label="In dit artikel"><div class="ev-toc__kop">In dit artikel</div><ol>';
		foreach ( $koppen as $kop ) {
			$toc .= '<li><a href="#' . esc_attr( $kop[0] ) . '">' . esc_html( $kop[1] ) . '</a></li>';
		}
		$toc .= '</ol></nav>';
	}
	return array( $inhoud, $toc );
}

function ev_heeft_betaalde_links( $inhoud ) {
	return false !== strpos( $inhoud, 'sponsored' );
}

/* ---------- Koopknoppen krijgen altijd rel="sponsored nofollow" ---------- */

add_filter( 'the_content', function ( $inhoud ) {
	return preg_replace_callback( '/<a\b[^>]*class="[^"]*\bev-koop\b[^"]*"[^>]*>/i', function ( $m ) {
		$tag = preg_replace( '/\srel="[^"]*"/i', '', $m[0] );
		return substr( $tag, 0, -1 ) . ' rel="sponsored nofollow noopener">';
	}, $inhoud );
}, 9 );

/* ---------- Eenvoudige SEO-basis, alleen zonder SEO-plugin ---------- */

function ev_seo_plugin_actief() {
	return defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'SEOPRESS_VERSION' ) || defined( 'AIOSEO_VERSION' );
}

add_action( 'wp_head', function () {
	if ( ev_seo_plugin_actief() ) {
		return;
	}
	$omschrijving = '';
	if ( is_front_page() ) {
		$omschrijving = ev_instelling( 'ev_hero_intro' );
	} elseif ( is_singular() ) {
		$omschrijving = get_the_excerpt();
	} elseif ( is_category() ) {
		$omschrijving = wp_strip_all_tags( category_description() );
	}
	if ( $omschrijving ) {
		echo '<meta name="description" content="' . esc_attr( wp_strip_all_tags( $omschrijving ) ) . '">' . "\n";
	}
	if ( is_singular( 'post' ) ) {
		$gegevens = array(
			'@context'         => 'https://schema.org',
			'@type'            => 'Article',
			'headline'         => get_the_title(),
			'datePublished'    => get_the_date( 'c' ),
			'dateModified'     => get_the_modified_date( 'c' ),
			'mainEntityOfPage' => get_permalink(),
			'author'           => array( '@type' => 'Organization', 'name' => get_bloginfo( 'name' ), 'url' => home_url( '/' ) ),
			'publisher'        => array( '@type' => 'Organization', 'name' => get_bloginfo( 'name' ) ),
		);
		if ( has_post_thumbnail() ) {
			$gegevens['image'] = get_the_post_thumbnail_url( null, 'full' );
		}
		echo '<script type="application/ld+json">' . wp_json_encode( $gegevens, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . '</script>' . "\n";
	}
}, 5 );

/* ---------- Blokpatronen voor de artikelonderdelen ---------- */

add_action( 'init', function () {
	register_block_pattern_category( 'proudkids', array( 'label' => 'Proudkids' ) );
	foreach ( ev_patronen() as $slug => $patroon ) {
		register_block_pattern( 'proudkids/' . $slug, array(
			'title'      => $patroon[0],
			'categories' => array( 'proudkids' ),
			'content'    => $patroon[1],
		) );
	}
} );
