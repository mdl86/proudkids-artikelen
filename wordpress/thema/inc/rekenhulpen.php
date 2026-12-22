<?php
/**
 * Rekenhulpen in artikelen.
 *
 * Een artikel zet een rekenhulp neer met een eigen alinea die alleen `[rekenhulp:naam]` bevat.
 * Het rekenwerk gebeurt in de browser (assets/js/rekenhulpen.js); er wordt niets opgeslagen of verstuurd.
 */

defined( 'ABSPATH' ) || exit;

function ev_rekenhulp_uitgerekende_datum() {
	ob_start();
	?>
	<div class="ev-rekenhulp" data-rekenhulp="uitgerekende-datum">
		<p class="ev-rekenhulp__titel">Bereken je uitgerekende datum en hoeveel weken je zwanger bent</p>
		<form class="ev-rekenhulp__form" novalidate>
			<fieldset class="ev-rekenhulp__keuze">
				<legend>Waar ga je van uit?</legend>
				<label><input type="radio" name="methode" value="menstruatie" checked> De eerste dag van mijn laatste menstruatie</label>
				<label><input type="radio" name="methode" value="eisprong"> De datum van de eisprong of bevruchting</label>
				<label><input type="radio" name="methode" value="uitgerekend"> De uitgerekende datum die ik al weet</label>
			</fieldset>
			<div class="ev-rekenhulp__velden">
				<label class="ev-rekenhulp__veld">
					<span data-label-datum>Eerste dag laatste menstruatie</span>
					<input type="date" name="datum" required>
				</label>
				<label class="ev-rekenhulp__veld" data-cyclus>
					<span>Lengte van je cyclus (dagen)</span>
					<input type="number" name="cyclus" min="21" max="45" step="1" value="28" inputmode="numeric">
				</label>
			</div>
			<button type="submit" class="ev-rekenhulp__knop">Bereken</button>
		</form>
		<div class="ev-rekenhulp__uitkomst" aria-live="polite" hidden></div>
		<p class="ev-rekenhulp__let-op">Dit is een schatting. Na de termijnecho geldt de datum die je verloskundige of gynaecoloog vaststelt. Je gegevens blijven op je eigen telefoon of computer; ze worden niet opgeslagen of verstuurd.</p>
	</div>
	<?php
	return ob_get_clean();
}

function ev_rekenhulp_verlof() {
	ob_start();
	?>
	<div class="ev-rekenhulp" data-rekenhulp="verlof">
		<p class="ev-rekenhulp__titel">Bereken je zwangerschaps- en bevallingsverlof</p>
		<form class="ev-rekenhulp__form" novalidate>
			<div class="ev-rekenhulp__velden">
				<label class="ev-rekenhulp__veld">
					<span>Uitgerekende datum</span>
					<input type="date" name="datum" required>
				</label>
				<label class="ev-rekenhulp__veld">
					<span data-label-geboren>Geboortedatum (alleen als je kind er al is)</span>
					<input type="date" name="geboren">
				</label>
			</div>
			<fieldset class="ev-rekenhulp__keuze">
				<legend>Hoeveel kinderen verwacht je?</legend>
				<label><input type="radio" name="aantal" value="een" checked> Eén kind</label>
				<label><input type="radio" name="aantal" value="meerling"> Een tweeling of meerling</label>
			</fieldset>
			<fieldset class="ev-rekenhulp__keuze">
				<legend>Wanneer wil je met verlof?</legend>
				<label><input type="radio" name="start" value="0" checked> <span data-start="0">6 weken van tevoren (zo vroeg mogelijk)</span></label>
				<label><input type="radio" name="start" value="1"> <span data-start="1">5 weken van tevoren</span></label>
				<label><input type="radio" name="start" value="2"> <span data-start="2">4 weken van tevoren (zo laat mogelijk)</span></label>
			</fieldset>
			<button type="submit" class="ev-rekenhulp__knop">Bereken</button>
		</form>
		<div class="ev-rekenhulp__uitkomst" aria-live="polite" hidden></div>
		<p class="ev-rekenhulp__let-op">Dit is een berekening met de regels voor werknemers van het UWV en de Rijksoverheid. Ziektedagen in de weken waarin je al met verlof mocht, een ziekenhuisopname van je kind en afspraken in je cao kunnen de uitkomst veranderen. Vraag je werkgever of het UWV naar de data die voor jou gelden. Je gegevens blijven op je eigen telefoon of computer; ze worden niet opgeslagen of verstuurd.</p>
	</div>
	<?php
	return ob_get_clean();
}

// De namenlijst is een eigen selectie (assets/data/namen.json): namen die in Nederland voorkomen, zonder aantallen.
function ev_namen() {
	static $namen = null;
	if ( null === $namen ) {
		$namen  = array( 'jongen' => array(), 'meisje' => array() );
		$ruw    = json_decode( (string) @file_get_contents( get_template_directory() . '/assets/data/namen.json' ), true );
		foreach ( array( 'jongen', 'meisje' ) as $soort ) {
			if ( isset( $ruw[ $soort ] ) && is_array( $ruw[ $soort ] ) ) {
				foreach ( $ruw[ $soort ] as $naam ) {
					if ( is_string( $naam ) && preg_match( '/^[\p{L}\'-]{2,20}$/u', $naam ) ) {
						$namen[ $soort ][] = $naam;
					}
				}
			}
		}
	}
	return $namen;
}

function ev_rekenhulp_namenkiezer() {
	$namen   = ev_namen();
	$letters = range( 'A', 'Z' );
	ob_start();
	?>
	<div class="ev-rekenhulp ev-nk" data-rekenhulp="namenkiezer">
		<p class="ev-rekenhulp__titel">Zoek een babynaam op beginletter en lengte</p>
		<form class="ev-rekenhulp__form" novalidate hidden>
			<fieldset class="ev-rekenhulp__keuze ev-namen__soort">
				<legend>Voor wie zoek je een naam?</legend>
				<label><input type="radio" name="soort" value="jongen" checked> Jongen</label>
				<label><input type="radio" name="soort" value="meisje"> Meisje</label>
				<label><input type="radio" name="soort" value="allebei"> Allebei</label>
			</fieldset>
			<fieldset class="ev-namen__knoppen" data-filter="letter">
				<legend>Beginletter</legend>
				<button type="button" data-waarde="" aria-pressed="true">Alle</button>
				<?php foreach ( $letters as $letter ) : ?>
					<button type="button" data-waarde="<?php echo esc_attr( $letter ); ?>" aria-pressed="false"><?php echo esc_html( $letter ); ?></button>
				<?php endforeach; ?>
			</fieldset>
			<fieldset class="ev-namen__knoppen" data-filter="lengte">
				<legend>Aantal letters</legend>
				<button type="button" data-waarde="" aria-pressed="true">Alle</button>
				<button type="button" data-waarde="3" aria-pressed="false">3 of minder</button>
				<button type="button" data-waarde="4" aria-pressed="false">4</button>
				<button type="button" data-waarde="5" aria-pressed="false">5</button>
				<button type="button" data-waarde="6" aria-pressed="false">6</button>
				<button type="button" data-waarde="7" aria-pressed="false">7 of meer</button>
			</fieldset>
			<label class="ev-rekenhulp__veld ev-namen__zoek">
				<span>Of typ een stukje van de naam</span>
				<input type="search" name="deel" autocomplete="off" maxlength="20" placeholder="bijvoorbeeld: ie">
			</label>
		</form>
		<div class="ev-rekenhulp__uitkomst ev-namen__uitkomst" aria-live="polite" hidden></div>
		<div class="ev-namen__lijstje" hidden>
			<p class="ev-rekenhulp__kop">Jullie lijstje</p>
			<ul class="ev-namen__rij"></ul>
			<p><button type="button" class="ev-rekenhulp__knop" data-kopieer>Kopieer het lijstje</button> <span class="ev-namen__gekopieerd" role="status"></span></p>
		</div>
		<script type="application/json" data-namen><?php echo wp_json_encode( $namen, JSON_UNESCAPED_UNICODE | JSON_HEX_TAG | JSON_HEX_AMP ); ?></script>
		<div class="ev-namen__alfabet">
			<?php foreach ( array( 'jongen' => 'Jongensnamen', 'meisje' => 'Meisjesnamen' ) as $soort => $kop ) : ?>
				<p class="ev-rekenhulp__kop"><?php echo esc_html( $kop ); ?> per beginletter</p>
				<?php
				$per = array();
				foreach ( $namen[ $soort ] as $naam ) {
					$per[ strtoupper( substr( remove_accents( $naam ), 0, 1 ) ) ][] = $naam;
				}
				foreach ( $letters as $letter ) :
					if ( empty( $per[ $letter ] ) ) {
						continue;
					}
					?>
					<details><summary><?php echo esc_html( $kop . ' met een ' . $letter . ' (' . count( $per[ $letter ] ) . ')' ); ?></summary><p><?php echo esc_html( implode( ', ', $per[ $letter ] ) ); ?></p></details>
				<?php endforeach; ?>
			<?php endforeach; ?>
		</div>
		<p class="ev-rekenhulp__let-op">Dit is onze eigen selectie van <?php echo (int) count( array_unique( array_merge( $namen['jongen'], $namen['meisje'] ) ) ); ?> namen die in Nederland voorkomen. Het is geen volledige lijst en zegt niets over hoe vaak een naam gegeven wordt. Je lijstje wordt alleen op je eigen telefoon of computer bewaard; er wordt niets verstuurd.</p>
	</div>
	<?php
	return ob_get_clean();
}

function ev_rekenhulpen() {
	return array(
		'uitgerekende-datum' => 'ev_rekenhulp_uitgerekende_datum',
		'verlof'             => 'ev_rekenhulp_verlof',
		'namenkiezer'        => 'ev_rekenhulp_namenkiezer',
	);
}

add_filter( 'the_content', function ( $inhoud ) {
	if ( false === strpos( $inhoud, '[rekenhulp:' ) ) {
		return $inhoud;
	}
	return preg_replace_callback( '#(?:<p>\s*)?\[rekenhulp:([a-z-]+)\](?:\s*</p>)?#', function ( $m ) {
		$hulpen = ev_rekenhulpen();
		return isset( $hulpen[ $m[1] ] ) ? call_user_func( $hulpen[ $m[1] ] ) : '';
	}, $inhoud );
}, 8 );

add_action( 'wp_enqueue_scripts', function () {
	if ( is_singular() && false !== strpos( (string) get_post_field( 'post_content', get_queried_object_id() ), '[rekenhulp:' ) ) {
		wp_enqueue_script( 'proudkids-rekenhulpen', get_template_directory_uri() . '/assets/js/rekenhulpen.js', array(), EV_VERSIE, array( 'strategy' => 'defer', 'in_footer' => true ) );
	}
} );
