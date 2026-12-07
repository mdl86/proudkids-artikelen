/* Rekenhulpen van Proudkids. Alles wordt in de browser berekend; er wordt niets opgeslagen of verstuurd. */
(function () {
	'use strict';

	var DAG = 24 * 60 * 60 * 1000;

	function datumUit(waarde) {
		var d = /^(\d{4})-(\d{2})-(\d{2})$/.exec(waarde || '');
		if (!d) { return null; }
		var datum = new Date(+d[1], +d[2] - 1, +d[3], 12);
		return isNaN(datum.getTime()) ? null : datum;
	}
	function plus(datum, dagen) { return new Date(datum.getTime() + dagen * DAG); }
	function verschil(a, b) { return Math.round((b.getTime() - a.getTime()) / DAG); }
	function lang(datum) {
		return datum.toLocaleDateString('nl-NL', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
	}
	function kort(datum) {
		return datum.toLocaleDateString('nl-NL', { day: 'numeric', month: 'long', year: 'numeric' });
	}
	function weken(dagen) {
		var w = Math.floor(dagen / 7), d = dagen % 7;
		return w + (w === 1 ? ' week' : ' weken') + (d ? ' en ' + d + (d === 1 ? ' dag' : ' dagen') : '');
	}
	function el(tag, tekst, klasse) {
		var e = document.createElement(tag);
		if (tekst) { e.textContent = tekst; }
		if (klasse) { e.className = klasse; }
		return e;
	}

	function uitgerekendeDatum(blok) {
		var form = blok.querySelector('form');
		var uit = blok.querySelector('.ev-rekenhulp__uitkomst');
		var cyclusVeld = blok.querySelector('[data-cyclus]');
		var labelDatum = blok.querySelector('[data-label-datum]');

		function methode() { return form.querySelector('input[name="methode"]:checked').value; }
		function wissel() {
			var m = methode() === 'menstruatie';
			cyclusVeld.hidden = !m;
			labelDatum.textContent = m ? 'Eerste dag laatste menstruatie' : 'Datum van de eisprong of bevruchting';
		}
		form.querySelectorAll('input[name="methode"]').forEach(function (r) { r.addEventListener('change', wissel); });
		wissel();

		function fout(tekst) {
			uit.hidden = false;
			uit.replaceChildren(el('p', tekst, 'ev-rekenhulp__fout'));
		}

		form.addEventListener('submit', function (e) {
			e.preventDefault();
			var datum = datumUit(form.datum.value);
			if (!datum) { return fout('Vul een datum in.'); }
			var start; // dag 0 van de zwangerschap (rekenkundig: eerste dag laatste menstruatie)
			if (methode() === 'menstruatie') {
				var cyclus = parseInt(form.cyclus.value, 10);
				if (!(cyclus >= 21 && cyclus <= 45)) { return fout('Vul een cycluslengte tussen 21 en 45 dagen in.'); }
				start = plus(datum, cyclus - 28);
			} else {
				start = plus(datum, -14);
			}
			var vandaag = new Date(); vandaag.setHours(12, 0, 0, 0);
			var duur = verschil(start, vandaag);
			if (verschil(datum, vandaag) < 0) { return fout('Die datum ligt in de toekomst. Kies een datum die al geweest is.'); }
			if (duur > 44 * 7) { return fout('Die datum ligt meer dan 44 weken terug. Kies een recentere datum.'); }

			var ad = plus(start, 280);
			var dagNa = plus(ad, 1);
			var rijen = [
				['13 wekenecho (als je die wilt)', kort(plus(start, 12 * 7 + 3)) + ' t/m ' + kort(plus(start, 14 * 7 + 3))],
				['20 wekenecho', kort(plus(start, 18 * 7)) + ' t/m ' + kort(plus(start, 21 * 7))],
				['Zwangerschapsverlof gaat in', 'tussen ' + kort(plus(dagNa, -42)) + ' en ' + kort(plus(dagNa, -28))],
				['Normale periode om te bevallen (37 tot 42 weken)', kort(plus(start, 37 * 7)) + ' t/m ' + kort(plus(start, 42 * 7))],
				['41 weken zwanger', kort(plus(start, 41 * 7))]
			];

			var nodes = [];
			nodes.push(el('p', 'Je uitgerekende datum', 'ev-rekenhulp__label'));
			nodes.push(el('p', lang(ad), 'ev-rekenhulp__datum'));
			if (duur >= 0) {
				nodes.push(el('p', 'Vandaag ben je ' + weken(duur) + ' zwanger (' + Math.floor(duur / 7) + '+' + (duur % 7) + ').', 'ev-rekenhulp__nu'));
			}
			var tabel = el('table'), kop = el('thead'), rij = el('tr');
			rij.append(el('th', 'Wat'), el('th', 'Wanneer'));
			kop.append(rij);
			var lijf = el('tbody');
			rijen.forEach(function (r) {
				var tr = el('tr');
				var wanneer = el('td', r[1]);
				wanneer.setAttribute('data-label', 'Wanneer');
				tr.append(el('td', r[0]), wanneer);
				lijf.append(tr);
			});
			tabel.append(kop, lijf);
			var figuur = el('figure', '', 'wp-block-table ev-stapel');
			figuur.append(tabel);
			nodes.push(figuur);
			uit.hidden = false;
			uit.replaceChildren.apply(uit, nodes);
		});
	}

	var hulpen = { 'uitgerekende-datum': uitgerekendeDatum };
	document.querySelectorAll('[data-rekenhulp]').forEach(function (blok) {
		var f = hulpen[blok.getAttribute('data-rekenhulp')];
		if (f) { f(blok); }
	});
})();
