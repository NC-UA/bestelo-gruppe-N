"""Kür (KI-gestützt): Tests für die Spende durch Aufrunden."""

import pytest

from bestelo.kuer.spende import spende_durch_aufrunden, spendentext


@pytest.mark.parametrize("betrag, spende", [
    (36.75, 0.25),
    (79.66, 0.34),
    (104.36, 0.64),
    (37.00, 0.0),
])
def test_spende_bis_zum_vollen_euro(betrag: float, spende: float) -> None:
    assert spende_durch_aufrunden(betrag) == spende


def test_negativer_betrag_ist_ungueltig() -> None:
    with pytest.raises(ValueError):
        spende_durch_aufrunden(-1.0)


def test_spendentext() -> None:
    assert spendentext(36.75, "Jugendabteilung") == (
        "Aufgerundet auf 37.00 € – 0.25 € gehen an: Jugendabteilung")
    assert spendentext(37.0, "Jugendabteilung") == (
        "37.00 € – keine Aufrunde-Spende nötig")
