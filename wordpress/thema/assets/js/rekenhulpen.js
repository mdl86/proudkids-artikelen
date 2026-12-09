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
			var m = methode();
			cyclusVeld.hidden = m !== 'menstruatie';
			labelDatum.textContent = m === 'menstruatie' ? 'Eerste dag laatste menstruatie'
				: (m === 'eisprong' ? 'Datum van de eisprong of bevruchting' : 'Je uitgerekende datum');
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
			var m = methode();
			var start; // dag 0 van de zwangerschap (rekenkundig: eerste dag laatste menstruatie)
			if (m === 'menstruatie') {
				var cyclus = parseInt(form.cyclus.value, 10);
				if (!(cyclus >= 21 && cyclus <= 45)) { return fout('Vul een cycluslengte tussen 21 en 45 dagen in.'); }
				start = plus(datum, cyclus - 28);
			} else if (m === 'eisprong') {
				start = plus(datum, -14);
			} else {
				start = plus(datum, -280); // de uitgerekende datum is 40 weken na dag 0
			}
			var vandaag = new Date(); vandaag.setHours(12, 0, 0, 0);
			var duur = verschil(start, vandaag);
			if (m === 'uitgerekend') {
				if (duur < 0) { return fout('Die uitgerekende datum ligt meer dan 40 weken vooruit. Kijk de datum nog eens na.'); }
				if (duur > 43 * 7) { return fout('Die uitgerekende datum ligt meer dan 3 weken terug. Kijk de datum nog eens na.'); }
			} else {
				if (verschil(datum, vandaag) < 0) { return fout('Die datum ligt in de toekomst. Kies een datum die al geweest is.'); }
				if (duur > 44 * 7) { return fout('Die datum ligt meer dan 44 weken terug. Kies een recentere datum.'); }
			}

			var ad = plus(start, 280);
			var dagNa = plus(ad, 1);
			var rijen = [];
			// Volgens het RIVM kun je nog tot 1 januari 2028 voor de 13 wekenecho kiezen; daarna vervalt deze regel vanzelf.
			var stop13 = new Date(2028, 0, 1, 12);
			var van13 = plus(start, 12 * 7 + 3), tot13 = plus(start, 14 * 7 + 3);
			if (verschil(van13, stop13) > 0) {
				if (verschil(tot13, stop13) <= 0) { tot13 = plus(stop13, -1); }
				rijen.push(['13 wekenecho (als je die wilt)', kort(van13) + ' t/m ' + kort(tot13)]);
			}
			rijen = rijen.concat([
				['20 wekenecho', kort(plus(start, 18 * 7)) + ' t/m ' + kort(plus(start, 21 * 7))],
				['Zwangerschapsverlof gaat in', 'tussen ' + kort(plus(dagNa, -42)) + ' en ' + kort(plus(dagNa, -28))],
				['Normale periode om te bevallen (37 tot 42 weken)', kort(plus(start, 37 * 7)) + ' t/m ' + kort(plus(start, 42 * 7))],
				['41 weken zwanger', kort(plus(start, 41 * 7))]
			]);

			var nodes = [];
			var notatie = Math.floor(duur / 7) + '+' + (duur % 7);
			var rest = verschil(vandaag, ad); // dagen tot de uitgerekende datum
			var resttekst = rest > 1 ? 'Het is nog ' + rest + ' dagen tot je uitgerekende datum'
				: (rest === 1 ? 'Morgen is je uitgerekende datum'
				: (rest === 0 ? 'Vandaag is je uitgerekende datum'
				: 'Je uitgerekende datum was ' + (-rest) + (rest === -1 ? ' dag' : ' dagen') + ' geleden'));
			if (m === 'uitgerekend') {
				nodes.push(el('p', 'Vandaag ben je', 'ev-rekenhulp__label'));
				nodes.push(el('p', weken(duur) + ' zwanger', 'ev-rekenhulp__datum'));
				nodes.push(el('p', 'Dat schrijf je als ' + notatie + '. ' + resttekst + (rest > 1 || rest < 0 ? ', ' + lang(ad) : '') + '.', 'ev-rekenhulp__nu'));
			} else {
				nodes.push(el('p', 'Je uitgerekende datum', 'ev-rekenhulp__label'));
				nodes.push(el('p', lang(ad), 'ev-rekenhulp__datum'));
				if (duur >= 0) {
					nodes.push(el('p', 'Vandaag ben je ' + weken(duur) + ' zwanger (' + notatie + '). ' + resttekst + '.', 'ev-rekenhulp__nu'));
				}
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

	/* Zelfde dag een aantal maanden later; bestaat die dag niet (31 augustus + 6 maanden), dan de laatste dag van de maand. */
	function plusMaanden(datum, maanden) {
		var d = new Date(datum.getFullYear(), datum.getMonth() + maanden, 1, 12);
		var laatste = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
		d.setDate(Math.min(datum.getDate(), laatste));
		return d;
	}
	function tabel(rijen) {
		var t = el('table'), kop = el('thead'), rij = el('tr');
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
		t.append(kop, lijf);
		var figuur = el('figure', '', 'wp-block-table ev-stapel');
		figuur.append(t);
		return figuur;
	}

	/*
	 * Zwangerschaps- en bevallingsverlof (regels UWV en Rijksoverheid, werknemers):
	 * - verlof gaat in tussen 6 en 4 weken (meerling: 10 en 8) voor de dag na de uitgerekende datum;
	 * - zwangerschapsverlof loopt tot en met de dag van de bevalling;
	 * - bevallingsverlof begint de dag na de geboorte en duurt minstens 10 weken;
	 * - samen minstens 16 weken (meerling: 20): wat voor de geboorte niet is opgenomen, komt erachteraan.
	 * ad = uitgerekende datum, keuze = 0, 1 of 2 weken later dan de vroegste dag, geboren = geboortedatum of null.
	 */
	function berekenVerlof(ad, meerling, keuze, geboren) {
		var voor = meerling ? 10 : 6;
		var totaal = meerling ? 20 : 16;
		var dagNa = plus(ad, 1);
		var vroegst = plus(dagNa, -voor * 7);
		var laatst = plus(dagNa, -(voor - 2) * 7);
		var gekozen = plus(vroegst, keuze * 7);
		var b = geboren || ad;
		var eersteNa = plus(b, 1);
		var voorVerlofGeboren = verschil(eersteNa, gekozen) >= 0;
		var start = voorVerlofGeboren ? eersteNa : gekozen;
		var eindA = plus(start, totaal * 7);
		var eindB = plus(eersteNa, 70);
		var einde = plus(verschil(eindA, eindB) > 0 ? eindB : eindA, -1);
		var zwDagen = voorVerlofGeboren ? 0 : verschil(start, b) + 1;
		var bevDagen = verschil(eersteNa, einde) + 1;
		return {
			vroegst: vroegst, laatst: laatst, gekozen: gekozen, start: start, geboorte: b,
			eersteNa: eersteNa, einde: einde, zwDagen: zwDagen, bevDagen: bevDagen,
			voorVerlofGeboren: voorVerlofGeboren
		};
	}

	function verlof(blok) {
		var form = blok.querySelector('form');
		var uit = blok.querySelector('.ev-rekenhulp__uitkomst');
		var labelGeboren = blok.querySelector('[data-label-geboren]');

		function meerling() { return form.querySelector('input[name="aantal"]:checked').value === 'meerling'; }
		function wissel() {
			var voor = meerling() ? 10 : 6;
			var teksten = [
				voor + ' weken van tevoren (zo vroeg mogelijk)',
				(voor - 1) + ' weken van tevoren',
				(voor - 2) + ' weken van tevoren (zo laat mogelijk)'
			];
			blok.querySelectorAll('[data-start]').forEach(function (s) {
				s.textContent = teksten[+s.getAttribute('data-start')];
			});
			labelGeboren.textContent = meerling()
				? 'Geboortedatum van het laatste kind (alleen als je kinderen er al zijn)'
				: 'Geboortedatum (alleen als je kind er al is)';
		}
		form.querySelectorAll('input[name="aantal"]').forEach(function (r) { r.addEventListener('change', wissel); });
		wissel();

		function fout(tekst) {
			uit.hidden = false;
			uit.replaceChildren(el('p', tekst, 'ev-rekenhulp__fout'));
		}

		form.addEventListener('submit', function (e) {
			e.preventDefault();
			var ad = datumUit(form.datum.value);
			if (!ad) { return fout('Vul je uitgerekende datum in.'); }
			var vandaag = new Date(); vandaag.setHours(12, 0, 0, 0);
			if (verschil(vandaag, ad) > 45 * 7) { return fout('Die uitgerekende datum ligt meer dan 45 weken vooruit. Kijk de datum nog eens na.'); }
			if (verschil(ad, vandaag) > 366) { return fout('Die uitgerekende datum ligt meer dan een jaar terug. Kijk de datum nog eens na.'); }
			var geboren = null;
			if (form.geboren.value) {
				geboren = datumUit(form.geboren.value);
				if (!geboren) { return fout('Vul een geldige geboortedatum in, of laat het veld leeg.'); }
				if (verschil(geboren, vandaag) < 0) { return fout('Die geboortedatum ligt in de toekomst. Laat het veld leeg als je kind er nog niet is.'); }
				if (verschil(geboren, ad) > 16 * 7 || verschil(ad, geboren) > 4 * 7) { return fout('De geboortedatum ligt ver van de uitgerekende datum. Kijk beide data nog eens na.'); }
			}
			var m = meerling();
			var keuze = parseInt(form.querySelector('input[name="start"]:checked').value, 10) || 0;
			var v = berekenVerlof(ad, m, keuze, geboren);
			var kind = m ? 'je kinderen' : 'je kind';

			var nodes = [];
			nodes.push(el('p', v.voorVerlofGeboren ? 'Je bevallingsverlof gaat in op' : 'Je zwangerschapsverlof gaat in op', 'ev-rekenhulp__label'));
			nodes.push(el('p', lang(v.start), 'ev-rekenhulp__datum'));
			var totaalTekst = 'Samen is dat ' + weken(v.zwDagen + v.bevDagen) + ' verlof.';
			nodes.push(el('p', geboren
				? 'Je verlof loopt tot en met ' + lang(v.einde) + '. ' + totaalTekst
				: 'Word' + (m ? 'en ' : 't ') + kind + ' op de uitgerekende datum geboren, dan loopt je verlof tot en met ' + lang(v.einde) + '. ' + totaalTekst, 'ev-rekenhulp__nu'));

			var rijen = [];
			if (!v.voorVerlofGeboren) {
				rijen.push(['Vroegste dag om met verlof te gaan', kort(v.vroegst)]);
				rijen.push(['Uiterste dag om met verlof te gaan', kort(v.laatst)]);
				rijen.push(['Verlof aanvragen bij je werkgever', 'uiterlijk ' + kort(plus(v.gekozen, -21))]);
				rijen.push(['Zwangerschapsverlof', kort(v.start) + ' t/m ' + kort(v.geboorte) + ' (' + weken(v.zwDagen) + ')']);
			}
			rijen.push(['Bevallingsverlof', kort(v.eersteNa) + ' t/m ' + kort(v.einde) + ' (' + weken(v.bevDagen) + ')']);
			nodes.push(tabel(rijen));

			nodes.push(el('p', 'Verlof voor je partner en ouderschapsverlof', 'ev-rekenhulp__kop'));
			nodes.push(tabel([
				['Geboorteverlof voor je partner (1 werkweek)', 'opnemen uiterlijk ' + kort(plus(v.geboorte, 28))],
				['Aanvullend geboorteverlof voor je partner (maximaal 5 weken)', 'opnemen binnen 6 maanden, tot ' + kort(plusMaanden(v.geboorte, 6))],
				['Betaald ouderschapsverlof (9 weken per ouder)', 'opnemen in het eerste jaar, tot ' + kort(plusMaanden(v.geboorte, 12))],
				['Ouderschapsverlof in totaal (26 weken per ouder, per kind)', 'opnemen tot de achtste verjaardag, ' + kort(plusMaanden(v.geboorte, 96))]
			]));
			if (!geboren) {
				nodes.push(el('p', 'Alle data gaan uit van een geboorte op de uitgerekende datum. Vul na de geboorte de echte datum in, dan reken je opnieuw.', 'ev-rekenhulp__let-op'));
			}
			uit.hidden = false;
			uit.replaceChildren.apply(uit, nodes);
		});
	}

	var hulpen = { 'uitgerekende-datum': uitgerekendeDatum, 'verlof': verlof };
	document.querySelectorAll('[data-rekenhulp]').forEach(function (blok) {
		var f = hulpen[blok.getAttribute('data-rekenhulp')];
		if (f) { f(blok); }
	});
})();
