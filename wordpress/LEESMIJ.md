# WordPress-onderdelen van proudkids.nl

- `thema/`: het thema (versie 1.0.0). Zip de map als `proudkids.zip` en upload via Weergave > Thema's. Bij activeren maakt het zelf de onderwerpen, de homepage en de pagina "Hoe wij werken" aan, zet de taal op Nederlands en de adressen op `/titel/`. Het neemt ook de 18 artikelen van de oude site (JouwWeb) over, verwijst de oude adressen door en haalt de beelden van de oude site binnen (twee per keer, op de achtergrond).
- `plugin/`: de plugin die artikelen uit deze repository ophaalt en plaatst, en de beheerder buiten beeld houdt (geen auteurspagina, geen gebruikerslijst, geen gebruikers in de sitemap). De bron staat bovenin het bestand (`EV_BRON_BASIS`).

De plugin werkt ook de overgenomen oude artikelen bij als er in `artikelen/` een herziene versie met dezelfde slug staat.

De geplande taak mag deze map niet wijzigen.
