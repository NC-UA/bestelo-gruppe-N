"""Kür (KI-gestützt): Sammelbestellung für Vereine.

Mehrere Vereinsmitglieder sammeln ihre Wünsche. Bestellt wird einmal
über den Verein (mit Vereinsrabatt). Der Verein bezahlt die Bestellung,
danach wird ausgerechnet, wie viel jedes Mitglied an den Verein zahlen muss.
Eine Zahlungsgebühr (z. B. Kreditkarte) tragen die Mitglieder anteilig mit.
"""

from bestelo.bestellungen import Bestellung
from bestelo.fehler import BesteloError, WarenkorbLeerError
from bestelo.kunden import Verein
from bestelo.produkte import Produkt
from bestelo.rabatte import Rabattregel
from bestelo.warenkorb import Warenkorb
from bestelo.zahlung import Zahlungsmittel


class SammelbestellungError(BesteloError):
    """Die Sammelbestellung ist im falschen Zustand für diesen Vorgang."""


class Sammelbestellung:
    """Eine gemeinsame Bestellung mehrerer Mitglieder über ihren Verein."""

    def __init__(self, verein: Verein) -> None:
        """Legt eine leere Sammelbestellung für den Verein an."""
        self._verein = verein
        self._koerbe: dict[str, Warenkorb] = {}   # Mitglied → eigener Korb
        self._bestellung: Bestellung | None = None
        self._beleg: str | None = None            # Text vom Bezahlen
        self._gebuehr = 0.0                       # Zahlungsgebühr in €

    @property
    def verein(self) -> Verein:
        """Liefert den Verein, über den bestellt wird."""
        return self._verein

    @property
    def mitglieder(self) -> list[str]:
        """Liefert die Namen aller Mitglieder, die etwas wünschen."""
        return list(self._koerbe)

    @property
    def bestellung(self) -> Bestellung | None:
        """Liefert die erzeugte Bestellung oder None, solange nicht bestellt."""
        return self._bestellung

    @property
    def ist_bestellt(self) -> bool:
        """Liefert True, sobald die Sammelbestellung bestellt wurde."""
        return self._bestellung is not None

    @property
    def ist_bezahlt(self) -> bool:
        """Liefert True, sobald der Verein die Bestellung bezahlt hat."""
        return self._beleg is not None

    @property
    def beleg(self) -> str | None:
        """Liefert den Zahlungsbeleg oder None, solange nicht bezahlt."""
        return self._beleg

    @property
    def gebuehr(self) -> float:
        """Liefert die Zahlungsgebühr (0.0, solange nicht bezahlt)."""
        return self._gebuehr

    def __len__(self) -> int:
        """Liefert die Anzahl der beteiligten Mitglieder."""
        return len(self._koerbe)

    def positionen(self) -> list[tuple[str, Produkt, int]]:
        """Liefert alle Wünsche als (Mitglied, Produkt, Menge)."""
        return [(mitglied, produkt, menge)
                for mitglied, korb in self._koerbe.items()
                for produkt, menge in korb]

    def hinzufuegen(self, mitglied: str, produkt: Produkt,
                    menge: int = 1) -> None:
        """Legt ein Produkt in den Korb eines Mitglieds."""
        if self.ist_bestellt:
            raise SammelbestellungError(
                "Die Sammelbestellung wurde schon bestellt")
        mitglied = mitglied.strip()
        if not mitglied:
            raise ValueError("Name des Mitglieds darf nicht leer sein")
        if mitglied not in self._koerbe:          # neues Mitglied
            self._koerbe[mitglied] = Warenkorb()
        self._koerbe[mitglied].hinzufuegen(produkt, menge)

    def bestellen(self, rabattregel: Rabattregel | None = None) -> Bestellung:
        """Fasst alle Wünsche zusammen und bestellt über den Verein."""
        if self.ist_bestellt:
            raise SammelbestellungError(
                "Die Sammelbestellung wurde schon bestellt")
        if not self._koerbe:
            raise WarenkorbLeerError()
        gesamt = Warenkorb()                      # ein Korb für alle
        for korb in self._koerbe.values():
            for produkt, menge in korb:
                gesamt.hinzufuegen(produkt, menge)
        self._bestellung = gesamt.bestellen(self._verein, rabattregel)
        return self._bestellung

    def bezahlen(self, zahlungsmittel: Zahlungsmittel) -> str:
        """Schließt die Bestellung ab, bezahlt sie und liefert den Beleg."""
        if self._bestellung is None:
            raise SammelbestellungError(
                "Die Sammelbestellung wurde noch nicht bestellt")
        if self.ist_bezahlt:
            raise SammelbestellungError(
                "Die Sammelbestellung wurde schon bezahlt")
        if self._bestellung.status == "offen":
            self._bestellung.abschliessen()
        beleg = self._bestellung.bezahlen(zahlungsmittel)  # kann Fehler werfen
        self._gebuehr = zahlungsmittel.gebuehr(self._bestellung.brutto_summe)
        self._beleg = beleg
        return beleg

    def anteile(self) -> dict[str, float]:
        """Liefert, wie viel jedes Mitglied an den Verein zahlt.

        Verteilt wird der Bruttobetrag plus eine eventuelle Zahlungsgebühr.
        Jedes Mitglied zahlt denselben Anteil seines eigenen Einkaufs,
        Rabatt und Gebühr treffen also alle gleichmäßig. Ein Rundungsrest
        von wenigen Cent geht an das zuletzt hinzugekommene Mitglied.
        """
        if self._bestellung is None:
            raise SammelbestellungError(
                "Die Sammelbestellung wurde noch nicht bestellt")
        werte = {mitglied: self._bruttowert(korb)
                 for mitglied, korb in self._koerbe.items()}
        gesamtwert = sum(werte.values())
        brutto = round(self._bestellung.brutto_summe + self._gebuehr, 2)

        anteile: dict[str, float] = {}
        for mitglied, wert in werte.items():
            anteile[mitglied] = round(brutto * wert / gesamtwert, 2)

        rest = round(brutto - sum(anteile.values()), 2)   # Cent-Ausgleich
        letztes = self.mitglieder[-1]
        anteile[letztes] = round(anteile[letztes] + rest, 2)
        return anteile

    @staticmethod
    def _bruttowert(korb: Warenkorb) -> float:
        """Liefert den Bruttowert eines Korbs ohne Rabatt."""
        return sum(produkt.bruttopreis * menge for produkt, menge in korb)
