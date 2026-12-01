"""Kür (KI-gestützt): Spende durch Aufrunden auf den vollen Euro."""

import math


def spende_durch_aufrunden(betrag: float) -> float:
    """Liefert die Differenz bis zum nächsten vollen Euro."""
    if betrag < 0:
        raise ValueError("Betrag darf nicht negativ sein")
    return round(math.ceil(betrag) - betrag, 2)


def spendentext(betrag: float, zweck: str) -> str:
    """Liefert den Belegtext zur Aufrunde-Spende."""
    spende = spende_durch_aufrunden(betrag)
    if spende == 0:
        return f"{betrag:.2f} € – keine Aufrunde-Spende nötig"
    gesamt = round(betrag + spende, 2)
    return (f"Aufgerundet auf {gesamt:.2f} € – "
            f"{spende:.2f} € gehen an: {zweck}")
