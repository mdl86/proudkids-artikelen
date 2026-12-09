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

function ev_rekenhulpen() {
	return array(
		'uitgerekende-datum' => 'ev_rekenhulp_uitgerekende_datum',
		'verlof'             => 'ev_rekenhulp_verlof',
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
