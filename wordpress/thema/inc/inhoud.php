<?php
/**
 * Blokpatronen en de startinhoud die bij het activeren wordt aangemaakt.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* ---------- Bouwstenen voor blok-opmaak ---------- */

function ev_b_p( $tekst, $klasse = '' ) {
	if ( $klasse ) {
		return '<!-- wp:paragraph {"className":"' . $klasse . '"} -->' . "\n" . '<p class="' . $klasse . '">' . $tekst . '</p>' . "\n" . '<!-- /wp:paragraph -->' . "\n\n";
	}
	return "<!-- wp:paragraph -->\n<p>" . $tekst . "</p>\n<!-- /wp:paragraph -->\n\n";
}

function ev_b_h2( $tekst, $anker = '' ) {
	if ( $anker ) {
		return '<!-- wp:heading {"anchor":"' . $anker . '"} -->' . "\n" . '<h2 class="wp-block-heading" id="' . $anker . '">' . $tekst . "</h2>\n<!-- /wp:heading -->\n\n";
	}
	return "<!-- wp:heading -->\n" . '<h2 class="wp-block-heading">' . $tekst . "</h2>\n<!-- /wp:heading -->\n\n";
}

function ev_b_lijst( $punten, $genummerd = false ) {
	$tag = $genummerd ? 'ol' : 'ul';
	$uit = $genummerd ? '<!-- wp:list {"ordered":true} -->' : '<!-- wp:list -->';
	$uit .= "\n<" . $tag . ' class="wp-block-list">';
	foreach ( $punten as $punt ) {
		$uit .= "<!-- wp:list-item -->\n<li>" . $punt . "</li>\n<!-- /wp:list-item -->\n\n";
	}
	return rtrim( $uit ) . '</' . $tag . ">\n<!-- /wp:list -->\n\n";
}

function ev_b_groep( $klasse, $binnen ) {
	return '<!-- wp:group {"className":"' . $klasse . '"} -->' . "\n" . '<div class="wp-block-group ' . $klasse . '">' . rtrim( $binnen ) . "</div>\n<!-- /wp:group -->\n\n";
}

function ev_b_tabel( $kop, $rijen, $klasse = '', $bijschrift = '' ) {
	$uit  = $klasse ? '<!-- wp:table {"className":"' . $klasse . '"} -->' : '<!-- wp:table -->';
	$uit .= "\n" . '<figure class="wp-block-table' . ( $klasse ? ' ' . $klasse : '' ) . '"><table class="has-fixed-layout"><thead><tr>';
	foreach ( $kop as $cel ) {
		$uit .= '<th>' . $cel . '</th>';
	}
	$uit .= '</tr></thead><tbody>';
	foreach ( $rijen as $rij ) {
		$uit .= '<tr>';
		foreach ( $rij as $cel ) {
			$uit .= '<td>' . $cel . '</td>';
		}
		$uit .= '</tr>';
	}
	$uit .= '</tbody></table>';
	if ( $bijschrift ) {
		$uit .= '<figcaption class="wp-element-caption">' . $bijschrift . '</figcaption>';
	}
	return $uit . "</figure>\n<!-- /wp:table -->\n\n";
}

function ev_b_vraag( $vraag, $antwoord ) {
	return "<!-- wp:details -->\n" . '<details class="wp-block-details"><summary>' . $vraag . '</summary>' . rtrim( ev_b_p( $antwoord ) ) . "</details>\n<!-- /wp:details -->\n\n";
}

/* ---------- Onderdelen ---------- */

function ev_deel_kort( $punten ) {
	return ev_b_groep( 'ev-kort', ev_b_p( 'In het kort', 'ev-kort__titel' ) . ev_b_lijst( $punten ) );
}

function ev_patronen() {
	return array(
		'in-het-kort' => array( 'In het kort', ev_deel_kort( array( 'Eerste punt.', 'Tweede punt.', 'Derde punt.' ) ) ),
		'vraag'       => array( 'Veelgestelde vraag', ev_b_vraag( 'De vraag', 'Het antwoord.' ) ),
		'bronnen'     => array( 'Bronnen', ev_b_groep( 'ev-bronnen', ev_b_p( 'Bronnen', 'ev-bronnen__titel' ) . ev_b_lijst( array( '<a href="https://www.rijksoverheid.nl/">Naam van de bron</a>' ), true ) . ev_b_p( 'Alle bronnen geraadpleegd op [datum].' ) ) ),
	);
}

/* ---------- Startinhoud ---------- */

function ev_start_werkwijze() {
	$i  = ev_b_h2( 'Hoe we schrijven', 'schrijven' );
	$i .= ev_b_p( 'Proudkids legt in gewone taal uit hoe dingen zitten voor ouders: van zwangerschap en babytijd tot de basisschool. Nieuwe artikelen worden nagekeken voordat ze online gaan. Bij cijfers, adviezen en regels hoort een bron, en die staat onder het artikel.' );
	$i .= ev_b_p( 'Bovenaan elk artikel staat wanneer het voor het laatst is bijgewerkt. Oudere artikelen op deze site zijn persoonlijker van toon en hebben niet altijd een bronnenlijst.' );
	$i .= ev_b_h2( 'Geen medisch advies', 'medisch' );
	$i .= ev_b_p( 'Wij zijn geen arts, verloskundige of jeugdverpleegkundige. Wat je hier leest is algemene informatie. Maak je je zorgen over je zwangerschap of over de gezondheid of ontwikkeling van je kind, neem dan contact op met je huisarts, verloskundige of het consultatiebureau. Bij spoed bel je de huisartsenpost of 112.' );
	$i .= ev_b_h2( 'Hoe we over producten schrijven', 'producten' );
	$i .= ev_b_p( 'We testen producten niet zelf. We beschrijven wat de fabrikant of winkel opgeeft en wat onafhankelijke partijen zoals de Consumentenbond erover zeggen. Prijzen noemen we met de datum en de winkel waar we ze hebben gezien.' );
	$i .= ev_b_h2( 'Hoe we verdienen', 'verdienen' );
	$i .= ev_b_p( 'Bij sommige links krijgen wij een vergoeding van de winkel als je daar iets koopt. Jij betaalt daardoor niet meer. Bij artikelen met zulke links staat dat bovenaan.' );
	$i .= ev_b_p( 'Niemand kan een plek in een artikel of een positief oordeel kopen.' );
	$i .= ev_b_h2( 'Fout melden', 'fout-melden' );
	$i .= ev_b_p( 'Klopt er iets niet? Mail naar [ev_email] met de pagina en wat er fout is. We passen het aan.' );
	$i .= ev_b_h2( 'Contact', 'contact' );
	$i .= ev_b_p( 'Mail naar [ev_email].' );
	return $i;
}

/**
 * Regelt bij het activeren alles wat nodig is: adressen, taal, onderwerpen, twee pagina's en de artikelen van de oude site.
 * Draait één keer en overschrijft niets wat al bestaat.
 */
add_action( 'after_switch_theme', function () {
	if ( get_option( 'ev_inhoud_gemaakt' ) ) {
		return;
	}
	update_option( 'ev_inhoud_gemaakt', 1 );

	// Nette adressen (/titel-van-artikel/). De doorverwijzingen vanaf de oude site rekenen daarop, dus een adres met een datum erin wordt ook omgezet.
	if ( '/%postname%/' !== get_option( 'permalink_structure' ) ) {
		global $wp_rewrite;
		$wp_rewrite->set_permalink_structure( '/%postname%/' );
		flush_rewrite_rules();
	}

	// Sitetaal op Nederlands als die nog op de Engelse standaard staat. Lukt het ophalen van het taalpakket niet, dan blijft alles zoals het was.
	if ( 'en_US' === get_locale() && current_user_can( 'install_languages' ) ) {
		require_once ABSPATH . 'wp-admin/includes/translation-install.php';
		require_once ABSPATH . 'wp-admin/includes/file.php';
		$taal = wp_download_language_pack( 'nl_NL' );
		if ( $taal ) {
			update_option( 'WPLANG', 'nl_NL' );
		}
	}

	// De voorbeeldinhoud van WordPress gaat naar de prullenbak (terug te zetten), alleen als die nooit is aangepast.
	foreach ( array( array( 'hello-world', 'post' ), array( 'hallo-wereld', 'post' ), array( 'sample-page', 'page' ), array( 'voorbeeld-pagina', 'page' ) ) as $voorbeeld ) {
		$oud = get_page_by_path( $voorbeeld[0], OBJECT, $voorbeeld[1] );
		if ( $oud && $oud->post_date === $oud->post_modified ) {
			wp_trash_post( $oud->ID );
		}
	}

	$onderwerpen = array(
		'zwangerschap' => array( 'Zwangerschap', 'Van de eerste echo tot het inrichten van de babykamer: voorbereiding, herkenning en praktische lijstjes.' ),
		'baby'         => array( 'Baby', 'Van krampjes tot slaapritme en eerste hapjes: praktische uitleg voor de babytijd.' ),
		'peuter'       => array( 'Peuter', 'Zindelijk worden, driftbuien, slapen en eten: opvoeden met gevoel in de peutertijd.' ),
		'kleuter'      => array( 'Kleuter', 'Gedrag, ontwikkeling en zelfvertrouwen van kinderen van 4 tot 6 jaar.' ),
		'schoolkids'   => array( 'Schoolkids', 'De basisschooltijd: zelfstandigheid, emoties, uitjes en traktaties.' ),
	);
	$cat_ids = array();
	foreach ( $onderwerpen as $slug => $gegevens ) {
		$bestaand = get_term_by( 'slug', $slug, 'category' );
		if ( $bestaand ) {
			$cat_ids[ $slug ] = (int) $bestaand->term_id;
			continue;
		}
		$nieuw = wp_insert_term( $gegevens[0], 'category', array( 'slug' => $slug, 'description' => $gegevens[1] ) );
		if ( ! is_wp_error( $nieuw ) ) {
			$cat_ids[ $slug ] = (int) $nieuw['term_id'];
		}
	}

	if ( ! get_page_by_path( 'hoe-wij-werken' ) ) {
		wp_insert_post( array(
			'post_type'    => 'page',
			'post_status'  => 'publish',
			'post_title'   => 'Hoe wij werken',
			'post_name'    => 'hoe-wij-werken',
			'post_excerpt' => 'Wat je op Proudkids leest, wat wij wel en niet zijn en waar we aan verdienen.',
			'post_content' => ev_start_werkwijze(),
		) );
	}

	if ( 'page' !== get_option( 'show_on_front' ) ) {
		$home = wp_insert_post( array(
			'post_type'    => 'page',
			'post_status'  => 'publish',
			'post_title'   => 'Home',
			'post_name'    => 'home',
			'post_content' => '',
		) );
		if ( $home && ! is_wp_error( $home ) ) {
			update_option( 'show_on_front', 'page' );
			update_option( 'page_on_front', $home );
		}
	}

	ev_oud_overzetten( $cat_ids );
	ev_adressen_verversen();
} );
