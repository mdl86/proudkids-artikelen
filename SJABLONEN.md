# Blokopmaak

Vervang alleen de tekst. Toegestane blokken: group, paragraph, heading, list, list-item, table, details.

## In het kort (bovenaan)

```
<!-- wp:group {"className":"ev-kort"} -->
<div class="wp-block-group ev-kort"><!-- wp:paragraph {"className":"ev-kort__titel"} -->
<p class="ev-kort__titel">In het kort</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul class="wp-block-list"><!-- wp:list-item -->
<li>Punt.</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>Punt.</li>
<!-- /wp:list-item --></ul>
<!-- /wp:list --></div>
<!-- /wp:group -->
```

## Tussenkop

```
<!-- wp:heading -->
<h2 class="wp-block-heading">Kop</h2>
<!-- /wp:heading -->
```

## Alinea

```
<!-- wp:paragraph -->
<p>Tekst met eventueel <a href="https://proudkids.nl/tijd-voor-zindelijkheid/">een link</a>.</p>
<!-- /wp:paragraph -->
```

## Lijst met opsommingstekens

```
<!-- wp:list -->
<ul class="wp-block-list"><!-- wp:list-item -->
<li>Punt.</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>Punt.</li>
<!-- /wp:list-item --></ul>
<!-- /wp:list -->
```

## Genummerde lijst

```
<!-- wp:list {"ordered":true} -->
<ol class="wp-block-list"><!-- wp:list-item -->
<li>Stap.</li>
<!-- /wp:list-item -->

<!-- wp:list-item -->
<li>Stap.</li>
<!-- /wp:list-item --></ol>
<!-- /wp:list -->
```

## Tabel

De eerste kolom is het onderwerp van de rij. Op een telefoon wordt elke rij een kaartje.

```
<!-- wp:table -->
<figure class="wp-block-table"><table class="has-fixed-layout"><thead><tr><th>Kop 1</th><th>Kop 2</th></tr></thead><tbody><tr><td>Cel</td><td>Cel</td></tr><tr><td>Cel</td><td>Cel</td></tr></tbody></table></figure>
<!-- /wp:table -->
```

## Veelgestelde vraag

```
<!-- wp:details -->
<details class="wp-block-details"><summary>De vraag?</summary><!-- wp:paragraph -->
<p>Het antwoord.</p>
<!-- /wp:paragraph --></details>
<!-- /wp:details -->
```

## Affiliatelink (alleen links uit AFFILIATE.md)

```
<!-- wp:paragraph -->
<p>Tekst met <a href="https://voorbeeld-uit-affiliate-md/" rel="sponsored nofollow">de naam van de aanbieder</a>.</p>
<!-- /wp:paragraph -->
```

## Melding bij affiliatelinks (direct onder "In het kort", alleen als er een affiliatelink in het artikel staat)

```
<!-- wp:paragraph {"className":"ev-melding"} -->
<p class="ev-melding">In dit artikel staan gesponsorde links. Als je via zo'n link iets koopt of afsluit, kan proudkids.nl een vergoeding krijgen. Dat verandert niets aan de inhoud.</p>
<!-- /wp:paragraph -->
```

## Bronnen (helemaal onderaan)

```
<!-- wp:group {"className":"ev-bronnen"} -->
<div class="wp-block-group ev-bronnen"><!-- wp:paragraph {"className":"ev-bronnen__titel"} -->
<p class="ev-bronnen__titel">Bronnen</p>
<!-- /wp:paragraph -->

<!-- wp:list {"ordered":true} -->
<ol class="wp-block-list"><!-- wp:list-item -->
<li><a href="https://www.rijksoverheid.nl/">Naam bron – titel van de pagina</a></li>
<!-- /wp:list-item --></ol>
<!-- /wp:list -->

<!-- wp:paragraph -->
<p>Alle bronnen geraadpleegd op 1 december 2026.</p>
<!-- /wp:paragraph --></div>
<!-- /wp:group -->
```
