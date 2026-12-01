"""Kür (KI-gestützt): Tests für die Sammelbestellung."""

import pytest

from bestelo.fehler import (BesteloError, WarenkorbLeerError,
                            ZahlungAbgelehntError)
from bestelo.kunden import Verein
from bestelo.produkte import Produkt
from bestelo.kuer.sammelbestellung import Sammelbestellung, SammelbestellungError
from bestelo.zahlung import Kreditkarte, Rechnung


@pytest.fixture
def verein() -> Verein:
    """Ein gemeinnütziger Verein mit 5 % Rabatt."""
    return Verein(1003, "SV Musterstadt", "info@sv-musterstadt.de", "VR 1234")


@pytest.fixture
def trikot() -> Produkt:
    """Ein Vereinstrikot für 60.00 € netto."""
    return Produkt("P-2001", "Vereinstrikot", 60.00, "Sonstiges")


@pytest.fixture
def schal() -> Produkt:
    """Ein Fanschal für 40.00 € netto."""
    return Produkt("P-2002", "Fanschal", 40.00, "Sonstiges")


def test_wuensche_werden_pro_mitglied_gesammelt(verein, trikot, schal) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    sammel.hinzufuegen(" Ben ", schal)
    sammel.hinzufuegen("Anna", schal)
    assert len(sammel) == 2
    assert sammel.mitglieder == ["Anna", "Ben"]


def test_bestellen_ueber_den_verein(verein, trikot, schal) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    sammel.hinzufuegen("Ben", schal)
    bestellung = sammel.bestellen()
    assert bestellung.kunde == verein
    assert bestellung.status == "offen"
    assert bestellung.netto_summe == 100.0
    assert bestellung.rabatt_betrag == 5.0
    assert bestellung.brutto_summe == 113.05
    assert sammel.ist_bestellt


def test_anteile_der_mitglieder(verein, trikot, schal) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    sammel.hinzufuegen("Ben", schal)
    sammel.bestellen()
    assert sammel.anteile() == {"Anna": 67.83, "Ben": 45.22}


def test_anteile_ergeben_genau_die_bruttosumme(verein, trikot, schal) -> None:
    kaffee = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot, 2)
    sammel.hinzufuegen("Ben", schal)
    sammel.hinzufuegen("Clara", kaffee, 3)
    bestellung = sammel.bestellen()
    assert round(sum(sammel.anteile().values()), 2) == bestellung.brutto_summe


def test_leere_sammelbestellung_kann_nicht_bestellt_werden(verein) -> None:
    with pytest.raises(WarenkorbLeerError):
        Sammelbestellung(verein).bestellen()


def test_anteile_erst_nach_dem_bestellen(verein, trikot) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    with pytest.raises(SammelbestellungError):
        sammel.anteile()


def test_nach_dem_bestellen_nichts_mehr_hinzufuegen(verein, trikot) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    sammel.bestellen()
    with pytest.raises(SammelbestellungError):
        sammel.hinzufuegen("Ben", trikot)
    with pytest.raises(SammelbestellungError):
        sammel.bestellen()


def test_leerer_name_ist_ungueltig(verein, trikot) -> None:
    with pytest.raises(ValueError):
        Sammelbestellung(verein).hinzufuegen("   ", trikot)


def test_sammelbestellung_error_ist_bestelo_error() -> None:
    assert issubclass(SammelbestellungError, BesteloError)


def test_positionen_und_bestellung(verein, trikot, schal) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot, 2)
    sammel.hinzufuegen("Ben", schal)
    assert sammel.positionen() == [("Anna", trikot, 2), ("Ben", schal, 1)]
    assert sammel.bestellung is None
    bestellung = sammel.bestellen()
    assert sammel.bestellung is bestellung


@pytest.fixture
def bestellt(verein, trikot, schal) -> Sammelbestellung:
    """Anna (Trikot) und Ben (Schal), schon über den Verein bestellt."""
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    sammel.hinzufuegen("Ben", schal)
    sammel.bestellen()
    return sammel


def test_bezahlen_per_rechnung_ohne_gebuehr(bestellt) -> None:
    beleg = bestellt.bezahlen(Rechnung())
    assert beleg == "Rechnung über 113.05 €, zahlbar innerhalb von 14 Tagen"
    assert bestellt.ist_bezahlt
    assert bestellt.bestellung.status == "bezahlt"
    assert bestellt.gebuehr == 0.0
    assert bestellt.anteile() == {"Anna": 67.83, "Ben": 45.22}


def test_kreditkartengebuehr_tragen_die_mitglieder(bestellt) -> None:
    karte = Kreditkarte("SV Musterstadt", "4111 1111 1111 4242")
    bestellt.bezahlen(karte)
    assert bestellt.gebuehr > 0
    gesamt = round(bestellt.bestellung.brutto_summe + bestellt.gebuehr, 2)
    anteile = bestellt.anteile()
    assert round(sum(anteile.values()), 2) == gesamt
    assert anteile["Anna"] > 67.83 and anteile["Ben"] > 45.22


def test_bezahlen_erst_nach_bestellen_und_nur_einmal(verein, trikot) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot)
    with pytest.raises(SammelbestellungError):
        sammel.bezahlen(Rechnung())
    sammel.bestellen()
    sammel.bezahlen(Rechnung())
    with pytest.raises(SammelbestellungError):
        sammel.bezahlen(Rechnung())


def test_abgelehnte_zahlung_kann_wiederholt_werden(verein, trikot) -> None:
    sammel = Sammelbestellung(verein)
    sammel.hinzufuegen("Anna", trikot, 100)       # über 5000 €
    sammel.bestellen()
    with pytest.raises(ZahlungAbgelehntError):
        sammel.bezahlen(Rechnung())
    assert not sammel.ist_bezahlt
    sammel.bezahlen(Kreditkarte("SV Musterstadt", "4111 1111 1111 4242"))
    assert sammel.ist_bezahlt
