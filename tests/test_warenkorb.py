import pytest
from bestelo.produkte import Produkt
from bestelo.kunden import Privatkunde
from bestelo.warenkorb import Warenkorb
from bestelo.fehler import WarenkorbLeerError, KundeNichtGefundenError, ProduktNichtGefundenError, BestellstatusError, BesteloError
from bestelo.bestellungen import Bestellung

def test_fehlerklassen() -> None:
    """Testet die Fehlermeldungen."""
    fehler_kunde = KundeNichtGefundenError(4711)
    assert str(fehler_kunde) == "Kunde 4711 nicht gefunden"
    assert fehler_kunde.kundennummer == 4711
    assert isinstance(fehler_kunde, KundeNichtGefundenError)
    assert issubclass(KundeNichtGefundenError, BesteloError)


def test_hash() -> None:
    """Prüft, ob gleiche Produkte gleich hashen."""
    produkt1 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    produkt2 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    assert hash(produkt1) == hash(produkt2)
    assert len({produkt1, produkt2}) == 1


def test_hinzufuegen() -> None:
    """Prüft, ob man Produkte in den Warenkorb hinzufügen kann"""
    warenkorb = Warenkorb()
    warenkorb.hinzufuegen(Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"))
    warenkorb.hinzufuegen(Produkt("P-1002", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"))
    assert len(warenkorb) == 2
    assert Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel") in warenkorb


def test_entfernen() -> None:
    """Prüft, ob man Produkte entfernen kann."""
    warenkorb = Warenkorb()
    warenkorb.hinzufuegen(Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"))
    warenkorb.entfernen(Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"))
    assert Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel") not in warenkorb
    with pytest.raises(ProduktNichtGefundenError):
        warenkorb.entfernen(Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"))


def test_bestellen() -> None:
    """Prüft, ob die Bestellung den Warenkorb leert und diese auch funktioniert"""
    kunde = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=True)
    warenkorb = Warenkorb()
    warenkorb.hinzufuegen(Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel"), 3) 
    warenkorb.hinzufuegen(Produkt("P-1002", "Mineralwasser 12 × 1 l", 7.50, "Getränke"))
    bestellung = warenkorb.bestellen(kunde)
    assert bestellung.status == "offen"
    assert bestellung.brutto_summe == 36.75
    assert len(warenkorb) == 0


def test_leerer_korb() -> None:
    """Prüft, ob ein Leerer Warenkorb einen Fehler auswirft"""
    kunde = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=True)
    warenkorb = Warenkorb()
    with pytest.raises(WarenkorbLeerError):
        warenkorb.bestellen(kunde)