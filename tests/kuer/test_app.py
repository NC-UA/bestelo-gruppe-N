"""Kür (KI-gestützt): Klicktest für die Streamlit-Oberfläche."""

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402


def neue_app() -> AppTest:
    """Startet die App für einen Test."""
    return AppTest.from_file("../../app.py", default_timeout=30).run()


def wunsch(app: AppTest, mitglied: str, artikel_nr: int) -> None:
    """Füllt das Formular aus und klickt auf Hinzufügen."""
    app.text_input(key="mitglied").input(mitglied)
    app.selectbox[0].set_value(app.selectbox[0].options[artikel_nr])
    app.button[0].click().run()


def test_bestellen_bezahlen_und_spenden() -> None:
    app = neue_app()
    assert not app.exception
    wunsch(app, "Anna", 0)
    wunsch(app, "Ben", 3)
    assert len(app.session_state.sammel) == 2

    app.button[1].click().run()                      # abschicken
    assert app.session_state.sammel.ist_bestellt

    app.radio(key="zahlungsart").set_value("Kreditkarte").run()
    app.text_input(key="nummer").input("4111 1111 1111 4242")
    app.button[0].click().run()                      # Bezahlen
    assert not app.exception
    assert app.session_state.sammel.ist_bezahlt
    assert app.session_state.sammel.gebuehr > 0

    app.multiselect(key="spender").select("Anna").run()
    assert any("Danke!" in m.value for m in app.markdown)


def test_ungueltige_kartennummer_wird_angezeigt() -> None:
    app = neue_app()
    wunsch(app, "Anna", 0)
    app.button[1].click().run()
    app.radio(key="zahlungsart").set_value("Kreditkarte").run()
    app.text_input(key="nummer").input("1234")
    app.button[0].click().run()
    assert not app.exception
    assert len(app.error) == 1
    assert not app.session_state.sammel.ist_bezahlt
