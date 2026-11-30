<?php
/**
 * Verhuizing van de oude site (JouwWeb): artikelen overnemen, oude adressen doorverwijzen,
 * onderwerpen op hun oude adres houden (/baby/ in plaats van /category/baby/) en de beelden zelf gaan bewaren.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function ev_onderwerp_slugs() {
	return array( 'zwangerschap', 'baby', 'peuter', 'kleuter', 'schoolkids' );
}

/* ---------- Onderwerpen zonder /category/ in het adres ---------- */

function ev_adressen_regels() {
	$slugs = implode( '|', ev_onderwerp_slugs() );
	add_rewrite_rule( '^(' . $slugs . ')/?$', 'index.php?category_name=$matches[1]', 'top' );
	add_rewrite_rule( '^(' . $slugs . ')/page/([0-9]+)/?$', 'index.php?category_name=$matches[1]&paged=$matches[2]', 'top' );
	add_rewrite_rule( '^(' . $slugs . ')/feed/?$', 'index.php?category_name=$matches[1]&feed=rss2', 'top' );
}
add_action( 'init', 'ev_adressen_regels' );

function ev_adressen_verversen() {
	ev_adressen_regels();
	flush_rewrite_rules();
	update_option( 'ev_adressen_versie', EV_VERSIE );
}
add_action( 'init', function () {
	if ( get_option( 'ev_adressen_versie' ) !== EV_VERSIE && get_option( 'permalink_structure' ) ) {
		ev_adressen_verversen();
	}
}, 20 );

add_filter( 'category_link', function ( $link, $term_id ) {
	$term = get_term( $term_id, 'category' );
	if ( $term && ! is_wp_error( $term ) && 0 === (int) $term->parent && in_array( $term->slug, ev_onderwerp_slugs(), true ) && get_option( 'permalink_structure' ) ) {
		return home_url( user_trailingslashit( $term->slug ) );
	}
	return $link;
}, 10, 2 );

/* ---------- Oude adressen doorverwijzen ---------- */

/**
 * Geeft het nieuwe adres bij een oud pad, of een lege tekst.
 */
function ev_oud_doel( $pad ) {
	$pad = '/' . trim( strtolower( rawurldecode( $pad ) ), '/' );

	// Oude artikelen: /baby/2463523_babyvoeding, /peuter/blogs-2/2475580_tijd-voor-zindelijkheid, /blogs/2467820_babyuitzet.
	if ( preg_match( '#/[0-9]{6,8}_([a-z0-9-]+)$#', $pad, $m ) ) {
		$post = get_page_by_path( $m[1], OBJECT, 'post' );
		if ( $post && 'publish' === $post->post_status ) {
			return get_permalink( $post );
		}
		// Onbekend artikel: naar het onderwerp, en anders naar de homepage.
		$delen = explode( '/', trim( $pad, '/' ) );
		if ( in_array( $delen[0], ev_onderwerp_slugs(), true ) ) {
			return home_url( user_trailingslashit( $delen[0] ) );
		}
		return home_url( '/' );
	}

	// Oude overzichten: /baby-s, /zwangerschap/blogs, /baby/blogs-1, /category/baby.
	if ( '/baby-s' === $pad ) {
		return home_url( user_trailingslashit( 'baby' ) );
	}
	$slugs = implode( '|', ev_onderwerp_slugs() );
	if ( preg_match( '#^/(' . $slugs . ')/blogs(-[0-9]+)?$#', $pad, $m ) || preg_match( '#^/category/(' . $slugs . ')$#', $pad, $m ) ) {
		return home_url( user_trailingslashit( $m[1] ) );
	}
	return '';
}

add_action( 'template_redirect', function () {
	if ( is_admin() || empty( $_SERVER['REQUEST_URI'] ) ) {
		return;
	}
	$pad   = (string) wp_parse_url( wp_unslash( $_SERVER['REQUEST_URI'] ), PHP_URL_PATH );
	$basis = (string) wp_parse_url( home_url( '/' ), PHP_URL_PATH );
	if ( '/' !== $basis && 0 === strpos( $pad, $basis ) ) {
		$pad = substr( $pad, strlen( $basis ) - 1 );
	}
	$doel = ev_oud_doel( $pad );
	if ( $doel ) {
		wp_safe_redirect( $doel, 301 );
		exit;
	}
}, 0 );

/* ---------- Artikelen van de oude site overnemen ---------- */

/**
 * Draait één keer, bij het activeren. Bestaande artikelen met dezelfde slug blijven onaangeroerd.
 */
function ev_oud_overzetten( $cat_ids ) {
	if ( get_option( 'ev_oud_overgezet' ) ) {
		return;
	}
	update_option( 'ev_oud_overgezet', 1 );

	$bestand = get_template_directory() . '/inc/oud.json';
	if ( ! is_readable( $bestand ) ) {
		return;
	}
	$artikelen = json_decode( (string) file_get_contents( $bestand ), true ); // phpcs:ignore WordPress.WP.AlternativeFunctions
	if ( ! is_array( $artikelen ) ) {
		return;
	}
	$beheerders = get_users( array( 'role' => 'administrator', 'number' => 1, 'orderby' => 'ID', 'fields' => 'ID' ) );
	$auteur     = $beheerders ? (int) $beheerders[0] : get_current_user_id();

	foreach ( $artikelen as $a ) {
		if ( empty( $a['slug'] ) || get_page_by_path( $a['slug'], OBJECT, 'post' ) ) {
			continue;
		}
		$id = wp_insert_post( array(
			'post_type'     => 'post',
			'post_status'   => 'publish',
			'post_author'   => $auteur,
			'post_name'     => $a['slug'],
			'post_title'    => $a['titel'],
			'post_excerpt'  => $a['samenvatting'],
			'post_content'  => wp_slash( $a['inhoud'] ),
			'post_date'     => $a['datum'],
			'post_category' => isset( $cat_ids[ $a['categorie'] ] ) ? array( $cat_ids[ $a['categorie'] ] ) : array(),
		), true );
		if ( is_wp_error( $id ) ) {
			continue;
		}
		update_post_meta( $id, '_ev_oud_pad', $a['oud'] );
		if ( ! empty( $a['beeld'] ) ) {
			update_post_meta( $id, '_ev_oud_beeld', array( 'url' => $a['beeld'], 'alt' => isset( $a['beeld_alt'] ) ? $a['beeld_alt'] : '' ) );
		}
	}
	delete_option( 'ev_oud_beelden_klaar' );
	ev_oud_beelden_plannen();
}

/* ---------- Beelden van de oude site zelf bewaren, een paar per keer ---------- */

function ev_oud_beelden_plannen() {
	if ( ! wp_next_scheduled( 'ev_oud_beelden' ) ) {
		wp_schedule_single_event( time() + 30, 'ev_oud_beelden' );
	}
}
add_action( 'ev_oud_beelden', 'ev_oud_beelden_stap' );
add_action( 'admin_init', function () {
	if ( ! wp_doing_ajax() && get_option( 'ev_oud_overgezet' ) && ! get_option( 'ev_oud_beelden_klaar' ) ) {
		ev_oud_beelden_plannen();
	}
} );

/**
 * Haalt één beeld op en geeft het id van de bijlage terug, of 0. Elk adres wordt hooguit drie keer geprobeerd.
 */
function ev_oud_beeld_halen( $url, $post_id, $alt ) {
	$kaart = get_option( 'ev_oud_beeldkaart', array() );
	if ( isset( $kaart[ $url ] ) && $kaart[ $url ] > 0 && get_post( $kaart[ $url ] ) ) {
		return (int) $kaart[ $url ];
	}
	$pogingen = isset( $kaart[ $url ] ) ? (int) $kaart[ $url ] : 0; // negatief = aantal mislukte pogingen
	if ( $pogingen <= -3 ) {
		return 0;
	}
	require_once ABSPATH . 'wp-admin/includes/media.php';
	require_once ABSPATH . 'wp-admin/includes/file.php';
	require_once ABSPATH . 'wp-admin/includes/image.php';
	$id = media_sideload_image( $url, $post_id, $alt ? $alt : null, 'id' );
	if ( is_wp_error( $id ) || ! $id ) {
		$kaart[ $url ] = $pogingen - 1;
		update_option( 'ev_oud_beeldkaart', $kaart, false );
		return 0;
	}
	if ( $alt ) {
		update_post_meta( $id, '_wp_attachment_image_alt', $alt );
	}
	$kaart[ $url ] = (int) $id;
	update_option( 'ev_oud_beeldkaart', $kaart, false );
	return (int) $id;
}

function ev_oud_beelden_stap() {
	if ( get_transient( 'ev_oud_beelden_bezig' ) ) {
		ev_oud_beelden_plannen();
		return;
	}
	set_transient( 'ev_oud_beelden_bezig', 1, 5 * MINUTE_IN_SECONDS );
	$gedaan  = 0;
	$maximum = 2;
	$open    = false;

	// 1. Het beeld bovenaan het artikel.
	$met_beeld = get_posts( array( 'post_type' => 'post', 'post_status' => 'any', 'numberposts' => 20, 'meta_key' => '_ev_oud_beeld', 'orderby' => 'ID', 'order' => 'ASC' ) );
	foreach ( $met_beeld as $post ) {
		if ( $gedaan >= $maximum ) {
			$open = true;
			break;
		}
		$beeld = get_post_meta( $post->ID, '_ev_oud_beeld', true );
		$kaart = get_option( 'ev_oud_beeldkaart', array() );
		$nieuw = empty( $kaart[ $beeld['url'] ] ) || $kaart[ $beeld['url'] ] < 0;
		$id    = ev_oud_beeld_halen( $beeld['url'], $post->ID, $beeld['alt'] );
		$gedaan += $nieuw ? 1 : 0;
		if ( $id ) {
			set_post_thumbnail( $post->ID, $id );
			delete_post_meta( $post->ID, '_ev_oud_beeld' );
		} else {
			$kaart = get_option( 'ev_oud_beeldkaart', array() );
			if ( isset( $kaart[ $beeld['url'] ] ) && $kaart[ $beeld['url'] ] <= -3 ) {
				delete_post_meta( $post->ID, '_ev_oud_beeld' ); // drie keer mislukt: zonder beeld verder
			} else {
				$open = true;
			}
		}
	}

	// 2. De beelden in de tekst.
	if ( $gedaan < $maximum ) {
		$met_tekst = get_posts( array( 'post_type' => 'post', 'post_status' => 'any', 'numberposts' => 20, 'meta_key' => '_ev_oud_pad', 's' => 'primary.jwwb.nl', 'orderby' => 'ID', 'order' => 'ASC' ) );
		foreach ( $met_tekst as $post ) {
			if ( ! preg_match_all( '#https://primary\.jwwb\.nl/[^"\s]+#', $post->post_content, $m ) ) {
				continue;
			}
			$inhoud = $post->post_content;
			foreach ( array_unique( $m[0] ) as $url ) {
				$kaart = get_option( 'ev_oud_beeldkaart', array() );
				if ( isset( $kaart[ $url ] ) && $kaart[ $url ] <= -3 ) {
					continue;
				}
				if ( $gedaan >= $maximum ) {
					$open = true;
					break;
				}
				$nieuw = empty( $kaart[ $url ] ) || $kaart[ $url ] < 0;
				$id    = ev_oud_beeld_halen( $url, $post->ID, '' );
				$gedaan += $nieuw ? 1 : 0;
				if ( $id ) {
					$bron = wp_get_attachment_image_url( $id, 'large' );
					if ( $bron ) {
						$inhoud = str_replace( $url, $bron, $inhoud );
					}
				} else {
					$open = true;
				}
			}
			if ( $inhoud !== $post->post_content ) {
				// De datum "bijgewerkt op" hoort niet te verspringen door het verhuizen van een plaatje.
				global $wpdb;
				$wpdb->update( $wpdb->posts, array( 'post_content' => $inhoud ), array( 'ID' => $post->ID ) ); // phpcs:ignore WordPress.DB.DirectDatabaseQuery
				clean_post_cache( $post->ID );
			}
			if ( $gedaan >= $maximum ) {
				$open = true;
				break;
			}
		}
	}

	delete_transient( 'ev_oud_beelden_bezig' );
	if ( $open || $gedaan >= $maximum ) {
		wp_schedule_single_event( time() + 45, 'ev_oud_beelden' );
	} else {
		update_option( 'ev_oud_beelden_klaar', 1 );
	}
}
