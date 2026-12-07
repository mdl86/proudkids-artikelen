<?php
/**
 * Plugin Name: Proudkids – artikelen ophalen
 * Description: Houdt de beheerder buiten beeld (geen auteurspagina, geen gebruikerslijst) en haalt nieuwe artikelen op uit de GitHub-map mdl86/proudkids-artikelen en plaatst ze. Leest alleen uit die ene map en laat alleen artikeltekst door.
 * Version: 1.4.0
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! defined( 'EV_BRON_BASIS' ) ) {
	define( 'EV_BRON_BASIS', 'https://raw.githubusercontent.com/mdl86/proudkids-artikelen/main/' );
}

/* ---------- Planning: elk uur kijken ---------- */

register_activation_hook( __FILE__, function () {
	if ( ! wp_next_scheduled( 'ev_ophalen_uur' ) ) {
		wp_schedule_event( time() + 60, 'hourly', 'ev_ophalen_uur' );
	}
} );
register_deactivation_hook( __FILE__, function () {
	wp_clear_scheduled_hook( 'ev_ophalen_uur' );
} );
add_action( 'ev_ophalen_uur', 'ev_ophalen_uitvoeren' );

/* ---------- Seintje van buitenaf: hooguit eens per twee minuten ---------- */

add_action( 'rest_api_init', function () {
	register_rest_route( 'proudkids/v1', '/ophalen', array(
		'methods'             => 'GET',
		'permission_callback' => '__return_true',
		'callback'            => function () {
			if ( get_transient( 'ev_ophalen_rem' ) ) {
				return array( 'status' => 'te snel na de vorige keer' );
			}
			set_transient( 'ev_ophalen_rem', 1, 2 * MINUTE_IN_SECONDS );
			$uit = ev_ophalen_uitvoeren();
			return array( 'status' => 'klaar', 'nieuw' => count( $uit['nieuw'] ), 'bijgewerkt' => count( $uit['bijgewerkt'] ) );
		},
	) );
} );

function ev_ophalen_json( $pad ) {
	$antwoord = wp_remote_get( EV_BRON_BASIS . $pad, array( 'timeout' => 20, 'redirection' => 0 ) );
	if ( is_wp_error( $antwoord ) || 200 !== wp_remote_retrieve_response_code( $antwoord ) ) {
		return null;
	}
	$tekst = wp_remote_retrieve_body( $antwoord );
	if ( strlen( $tekst ) > 300000 ) {
		return null;
	}
	$gegevens = json_decode( $tekst, true );
	return is_array( $gegevens ) ? $gegevens : null;
}

function ev_ophalen_bestaand( $slug ) {
	$gevonden = get_posts( array(
		'name'        => $slug,
		'post_type'   => 'post',
		'post_status' => array( 'publish', 'draft', 'pending', 'future', 'private', 'trash' ),
		'numberposts' => 1,
	) );
	if ( $gevonden ) {
		return $gevonden[0];
	}
	// Een artikel in de prullenbak heet "<slug>__trashed".
	$weg = get_posts( array( 'name' => $slug . '__trashed', 'post_type' => 'post', 'post_status' => 'trash', 'numberposts' => 1 ) );
	return $weg ? $weg[0] : null;
}

function ev_ophalen_uitvoeren() {
	$uit   = array( 'nieuw' => array(), 'bijgewerkt' => array(), 'fouten' => array() );
	ev_ophalen_banners();
	$index = ev_ophalen_json( 'index.json' );
	if ( null === $index ) {
		$uit['fouten'][] = 'index niet bereikbaar';
		update_option( 'ev_ophalen_laatst', array( 'tijd' => time(), 'uit' => $uit ), false );
		return $uit;
	}

	$beheerders = get_users( array( 'role' => 'administrator', 'number' => 1, 'orderby' => 'ID', 'fields' => 'ID' ) );
	$auteur     = $beheerders ? (int) $beheerders[0] : 0;
	$gedaan     = 0;

	foreach ( $index as $regel ) {
		if ( $gedaan >= 5 || ! is_array( $regel ) || empty( $regel['slug'] ) ) {
			continue;
		}
		$slug = (string) $regel['slug'];
		if ( ! preg_match( '/^[a-z0-9]+(-[a-z0-9]+)*$/', $slug ) || strlen( $slug ) > 80 ) {
			continue;
		}
		$versie   = isset( $regel['versie'] ) ? (int) $regel['versie'] : 1;
		$bestaand = ev_ophalen_bestaand( $slug );
		if ( $bestaand ) {
			// Alleen artikelen die deze plugin zelf heeft geplaatst en de artikelen die van de oude site zijn overgenomen, worden bijgewerkt. Wat in de prullenbak ligt, blijft daar.
			$huidige = (int) get_post_meta( $bestaand->ID, '_ev_versie', true );
			$van_oud = (bool) get_post_meta( $bestaand->ID, '_ev_oud_pad', true );
			if ( 'trash' === $bestaand->post_status || ( ! $huidige && ! $van_oud ) || $versie <= $huidige ) {
				continue;
			}
		}

		$a = ev_ophalen_json( 'artikelen/' . $slug . '.json' );
		if ( ! $a || empty( $a['titel'] ) || empty( $a['inhoud'] ) || empty( $a['categorie'] ) || ( isset( $a['slug'] ) && $a['slug'] !== $slug ) ) {
			$uit['fouten'][] = $slug . ': bestand ontbreekt of is onvolledig';
			continue;
		}
		$categorie = get_term_by( 'slug', sanitize_title( $a['categorie'] ), 'category' );
		if ( ! $categorie ) {
			$uit['fouten'][] = $slug . ': onbekende categorie';
			continue;
		}

		$bericht = array(
			'post_type'     => 'post',
			'post_title'    => sanitize_text_field( $a['titel'] ),
			'post_excerpt'  => sanitize_textarea_field( isset( $a['samenvatting'] ) ? $a['samenvatting'] : '' ),
			'post_content'  => wp_slash( wp_kses_post( (string) $a['inhoud'] ) ),
			'post_category' => array( (int) $categorie->term_id ),
		);
		$gedaan++;

		if ( $bestaand ) {
			$bericht['ID'] = $bestaand->ID;
			$id            = wp_update_post( $bericht, true );
			if ( ! is_wp_error( $id ) ) {
				update_post_meta( $id, '_ev_versie', $versie );
				$uit['bijgewerkt'][] = $slug;
			}
		} else {
			$bericht['post_name']   = $slug;
			$bericht['post_status'] = ( isset( $a['status'] ) && 'draft' === $a['status'] ) ? 'draft' : 'publish';
			$bericht['post_author'] = $auteur;
			$id                     = wp_insert_post( $bericht, true );
			if ( ! is_wp_error( $id ) ) {
				update_post_meta( $id, '_ev_versie', $versie );
				$uit['nieuw'][] = $slug;
			}
		}
		if ( is_wp_error( $id ) ) {
			$uit['fouten'][] = $slug . ': ' . $id->get_error_message();
		} elseif ( ! empty( $a['beeld'] ) && get_post_meta( $id, '_ev_beeld_bron', true ) !== $a['beeld'] ) {
			$fout = ev_ophalen_beeld( $id, (string) $a['beeld'], isset( $a['beeld_alt'] ) ? (string) $a['beeld_alt'] : '' );
			if ( $fout ) {
				$uit['fouten'][] = $slug . ': beeld niet geplaatst (' . $fout . ')';
			}
		}
	}

	update_option( 'ev_ophalen_laatst', array( 'tijd' => time(), 'uit' => $uit ), false );
	return $uit;
}

/* ---------- Banners van Daisycon (banners.json, elke nacht bijgewerkt door de robot) ---------- */

function ev_ophalen_banners() {
	$lijst = ev_ophalen_json( 'banners.json' );
	if ( null === $lijst ) {
		return; // Niet bereikbaar: de vorige lijst blijft staan.
	}
	$goed = array();
	foreach ( $lijst as $b ) {
		if ( ! is_array( $b ) || empty( $b['link'] ) || empty( $b['beeld'] ) ) {
			continue;
		}
		$link  = (string) $b['link'];
		$beeld = (string) $b['beeld'];
		$br    = isset( $b['breedte'] ) ? (int) $b['breedte'] : 0;
		$ho    = isset( $b['hoogte'] ) ? (int) $b['hoogte'] : 0;
		if ( ! preg_match( '#^https://[a-z0-9-]+(\.[a-z0-9-]+)+/c/\?[A-Za-z0-9=&%._~-]+$#', $link )
			|| ! preg_match( '#^https://static-dscn\.net/[A-Za-z0-9/?=&%._~-]+$#', $beeld )
			|| $br < 300 || $br > 1400 || $ho < 30 || $ho > 400 ) {
			continue;
		}
		$goed[] = array(
			'link'      => $link,
			'beeld'     => $beeld,
			'breedte'   => $br,
			'hoogte'    => $ho,
			'programma' => sanitize_text_field( isset( $b['programma'] ) ? $b['programma'] : '' ),
		);
		if ( count( $goed ) >= 20 ) {
			break;
		}
	}
	update_option( 'ev_banners', $goed, false );
}

// Eén banner per dag, op volle breedte, met "Advertentie" erboven. Leeg als er geen goedgekeurde banner is.
function ev_daisycon_banner() {
	$lijst = get_option( 'ev_banners' );
	if ( ! is_array( $lijst ) || ! $lijst ) {
		return '';
	}
	$b = $lijst[ (int) wp_date( 'z' ) % count( $lijst ) ];
	return '<section class="ev-wrap ev-advertentie" style="padding-top:8px;padding-bottom:40px;text-align:center">'
		. '<span class="ev-klein" style="display:block;margin-bottom:6px">Advertentie</span>'
		. '<a href="' . esc_url( $b['link'] ) . '" rel="sponsored nofollow noopener" target="_blank">'
		. '<img src="' . esc_url( $b['beeld'] ) . '" width="' . (int) $b['breedte'] . '" height="' . (int) $b['hoogte'] . '" alt="' . esc_attr( $b['programma'] ? 'Advertentie: ' . $b['programma'] : 'Advertentie' ) . '" loading="lazy" style="max-width:100%;height:auto;border:0;display:inline-block">'
		. '</a></section>';
}

/* ---------- Foto bovenaan het artikel: alleen van Pexels of Pixabay (wordt naar de eigen mediabibliotheek gehaald) ---------- */

function ev_ophalen_beeld( $post_id, $url, $alt ) {
	if ( ! preg_match( '#^https://images\.pexels\.com/photos/[0-9]+/[A-Za-z0-9_-]+\.(jpe?g|png)(\?[A-Za-z0-9=&%._-]*)?$#', $url )
		&& ! preg_match( '#^https://pixabay\.com/get/[A-Za-z0-9_-]+\.(jpe?g|png)$#', $url ) ) {
		return 'adres niet toegestaan';
	}
	require_once ABSPATH . 'wp-admin/includes/media.php';
	require_once ABSPATH . 'wp-admin/includes/file.php';
	require_once ABSPATH . 'wp-admin/includes/image.php';
	$alt  = sanitize_text_field( $alt );
	$foto = media_sideload_image( $url, $post_id, $alt ? $alt : null, 'id' );
	if ( is_wp_error( $foto ) || ! $foto ) {
		return is_wp_error( $foto ) ? $foto->get_error_message() : 'ophalen mislukt';
	}
	if ( $alt ) {
		update_post_meta( $foto, '_wp_attachment_image_alt', $alt );
	}
	set_post_thumbnail( $post_id, $foto );
	update_post_meta( $post_id, '_ev_beeld_bron', $url );
	return '';
}

/* ---------- Onder Gereedschap: laatste resultaat en een knop ---------- */

add_action( 'admin_menu', function () {
	add_management_page( 'Artikelen ophalen', 'Artikelen ophalen', 'manage_options', 'ev-ophalen', function () {
		if ( isset( $_POST['ev_nu'] ) && check_admin_referer( 'ev_ophalen_nu' ) ) {
			ev_ophalen_uitvoeren();
		}
		$laatst = get_option( 'ev_ophalen_laatst' );
		echo '<div class="wrap"><h1>Artikelen ophalen</h1><p>Bron: <code>' . esc_html( EV_BRON_BASIS ) . '</code></p>';
		if ( $laatst ) {
			echo '<p>Laatst gekeken: ' . esc_html( wp_date( 'j-n-Y H:i', $laatst['tijd'] ) ) . '</p><ul style="list-style:disc;padding-left:20px">';
			echo '<li>Nieuw: ' . esc_html( $laatst['uit']['nieuw'] ? implode( ', ', $laatst['uit']['nieuw'] ) : 'geen' ) . '</li>';
			echo '<li>Bijgewerkt: ' . esc_html( $laatst['uit']['bijgewerkt'] ? implode( ', ', $laatst['uit']['bijgewerkt'] ) : 'geen' ) . '</li>';
			echo '<li>Fouten: ' . esc_html( $laatst['uit']['fouten'] ? implode( '; ', $laatst['uit']['fouten'] ) : 'geen' ) . '</li></ul>';
		} else {
			echo '<p>Er is nog niet gekeken.</p>';
		}
		echo '<form method="post">';
		wp_nonce_field( 'ev_ophalen_nu' );
		echo '<p><button class="button button-primary" name="ev_nu" value="1">Nu ophalen</button></p></form></div>';
	} );
} );

/* ---------- De beheerder blijft buiten beeld ---------- */

// Geen gebruikers in de sitemap.
add_filter( 'wp_sitemaps_add_provider', function ( $aanbieder, $naam ) {
	return 'users' === $naam ? false : $aanbieder;
}, 10, 2 );

// Geen auteurspagina's: die gaan naar de homepage.
add_action( 'template_redirect', function () {
	if ( is_author() || isset( $_GET['author'] ) ) {
		wp_safe_redirect( home_url( '/' ), 301 );
		exit;
	}
}, 1 );

// De gebruikerslijst is alleen voor wie is ingelogd.
add_filter( 'rest_endpoints', function ( $eindpunten ) {
	if ( ! is_user_logged_in() ) {
		unset( $eindpunten['/wp/v2/users'], $eindpunten['/wp/v2/users/(?P<id>[\\d]+)'] );
	}
	return $eindpunten;
} );

// Geen auteursnaam in de feed en in oEmbed.
add_filter( 'the_author', function ( $naam ) {
	return is_feed() ? get_bloginfo( 'name' ) : $naam;
} );
add_filter( 'oembed_response_data', function ( $gegevens ) {
	unset( $gegevens['author_name'], $gegevens['author_url'] );
	return $gegevens;
} );
