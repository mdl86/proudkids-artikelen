<form class="ev-zoekform" role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>">
	<label class="screen-reader-text" for="ev-zoekveld">Zoek op de site</label>
	<input id="ev-zoekveld" type="search" name="s" value="<?php echo esc_attr( get_search_query() ); ?>" placeholder="Bijvoorbeeld: zindelijk worden">
	<button class="ev-knop ev-knop--donker" type="submit">Zoeken</button>
</form>
