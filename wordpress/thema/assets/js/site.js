(function () {
	// Zoekbalk en mobiel menu open- en dichtklappen.
	document.querySelectorAll('[data-ev-toggle]').forEach(function (knop) {
		var doel = document.getElementById(knop.getAttribute('data-ev-toggle'));
		if (!doel) { return; }
		knop.addEventListener('click', function () {
			var open = doel.hasAttribute('hidden');
			document.querySelectorAll('[data-ev-toggle]').forEach(function (andere) {
				var d = document.getElementById(andere.getAttribute('data-ev-toggle'));
				if (d && d !== doel) { d.setAttribute('hidden', ''); andere.setAttribute('aria-expanded', 'false'); }
			});
			doel.toggleAttribute('hidden', !open);
			knop.setAttribute('aria-expanded', open ? 'true' : 'false');
			if (open) {
				var veld = doel.querySelector('input[type=search]');
				if (veld) { veld.focus(); }
			}
		});
	});
	document.addEventListener('keydown', function (e) {
		if (e.key !== 'Escape') { return; }
		document.querySelectorAll('[data-ev-toggle][aria-expanded="true"]').forEach(function (knop) { knop.click(); knop.focus(); });
	});

	// Tabellen met een kopregel: op een telefoon wordt elke rij een kaartje met labels.
	document.querySelectorAll('.wp-block-table').forEach(function (figuur) {
		var koppen = figuur.querySelectorAll('thead th');
		if (!koppen.length) { return; }
		figuur.classList.add('ev-stapel');
		figuur.querySelectorAll('tbody tr').forEach(function (rij) {
			Array.prototype.forEach.call(rij.children, function (cel, i) {
				var label = koppen[i] ? koppen[i].textContent.trim() : '';
				if (i > 0 && label && cel.tagName === 'TD' && !(cel.children.length === 1 && cel.children[0].tagName === 'A' && i === rij.children.length - 1)) {
					cel.setAttribute('data-label', label);
				}
			});
		});
	});

	// Knoppen naar de keuzehulp: erheen scrollen en de keuzehulp laten oplichten (op een groot scherm staat hij al in beeld).
	function keuzehulp(e) {
		var doel = document.getElementById('keuzehulp');
		if (!doel) { return; }
		if (e) { e.preventDefault(); }
		var rustig = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		doel.scrollIntoView({ behavior: rustig ? 'auto' : 'smooth', block: 'center' });
		doel.classList.remove('ev-keuze--aandacht');
		void doel.offsetWidth;
		doel.classList.add('ev-keuze--aandacht');
		var eerste = doel.querySelector('a');
		if (eerste) { setTimeout(function () { eerste.focus({ preventScroll: true }); }, rustig ? 0 : 450); }
	}
	document.querySelectorAll('a[href$="#keuzehulp"]').forEach(function (a) {
		a.addEventListener('click', function (e) {
			if (document.getElementById('keuzehulp')) { keuzehulp(e); }
		});
	});
	if (location.hash === '#keuzehulp') { setTimeout(keuzehulp, 300); }
})();
