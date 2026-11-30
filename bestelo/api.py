from fastapi import FastAPI, HTTPException
from bestelo.repository import KundenRepository, Sortiment
from bestelo.bestellungen import Bestellung
from pydantic import BaseModel, Field
from bestelo.kunden import Privatkunde
from bestelo.fehler import KundeNichtGefundenError, ProduktNichtGefundenError
from pathlib import Path


"""Modulweite Objekte"""
app = FastAPI(title="Bestelo")

DATEN_ORDNER = Path(__file__).parent / "daten"

produkt = Sortiment.aus_csv(DATEN_ORDNER / "produkte.csv")
kunden = KundenRepository(DATEN_ORDNER / "kunden.json")
kunden.laden()
bestellungen: dict[str, Bestellung] = {}


"""Pydantic-Modelle"""
class PrivatkundeEingabe(BaseModel):
    kundennummer: int = Field(ge=1000)
    name: str = Field(min_length=1)
    email: str
    geburtsjahr: int
    stammkunde: bool = False


class PositionEingabe(BaseModel):
    artikelnummer: str
    menge: int = Field(ge=1)


class BestellungEingabe(BaseModel):
    kundennummer: int = Field(ge=1000)
    positionen: list[PositionEingabe] = Field(min_length=1)


"""Hilfsfunktion 'bestellung_als_dict(b)'. Wurde mit teilweiser Unterstützung von KI gemacht"""
def bestellung_als_dict(b: Bestellung) -> dict:
    return {
        "bestellnummer": b.bestellnummer,
        "kundennummer": b.kunde.kundennummer,
        "status": b.status,
        "positionen": [
            {
                "artikelnummer": p.produkt.artikelnummer,
                "bezeichnung": p.produkt.bezeichnung,
                "menge": p.menge,
                "netto": p.netto,
            }
            for p in b.positionen
        ],
        "netto_summe": b.netto_summe,
        "rabatt_betrag": b.rabatt_betrag,
        "mwst_betrag": b.mwst_betrag,
        "brutto_summe": b.brutto_summe,
    }


"""Endpunkte mit GET und POST"""
@app.get("/produkte", status_code=200)
def produkte_anzeigen():
    return [p.produkt_als_dict() for p in produkt.alle()] #p.produkt_als_dict()

@app.get("/kunden", status_code=200)
def kunden_anzeigen():
    return [k.als_dict() for k in kunden.alle()]

@app.get("/kunden/{kundennummer}", status_code=200)
def kunde_holen(kundennummer: int):
    try:
        kunde = kunden.holen(kundennummer)
    except KundeNichtGefundenError as fehler:
        raise HTTPException(status_code=404, detail=str(fehler)) from fehler
    return kunde.als_dict()

@app.get("/bestellungen/{bestellnummer}", status_code=200)
def bestellung_holen(bestellnummer: str):
    try:
        bestellung = bestellungen[str(bestellnummer)]
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Bestellung mit der Nummer {bestellnummer} nicht gefunden")
    return bestellung_als_dict(bestellung)


"""Der Rest vom Code wurde größtenteils mit Unterstützung von KI gemacht"""
@app.post("/kunden", status_code=201)
def kunde_anlegen(eingabe: PrivatkundeEingabe):
    """Wird geprüft, ob Kundennummer bereits vergeben ist"""
    if eingabe.kundennummer in kunden:
        raise HTTPException(status_code=409, detail="Kundennummer bereits vergeben")

    """Neuer Privatkunde wird erstellt"""
    try:
        kunde = Privatkunde(
            eingabe.kundennummer,
            eingabe.name,
            eingabe.email,
            eingabe.geburtsjahr,
            eingabe.stammkunde,
        )

    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler

    """Kunden zur Repository hinzufügen und speichern"""
    kunden.hinzufuegen(kunde)
    kunden.sichern()
    return kunde.als_dict()


@app.post("/bestellungen", status_code=201)
def bestellung_anlegen(eingabe: BestellungEingabe):
    """Kunde wird gesucht"""
    try:
        kunde = kunden.holen(eingabe.kundennummer)
    except KundeNichtGefundenError as fehler:
        raise HTTPException(status_code=404, detail=str(fehler)) from fehler

    """Neue Bestellung wird hinzugefügt"""
    bestellung = Bestellung(kunde)
    
    for position in eingabe.positionen:
        try:
            artikel = produkt.holen(position.artikelnummer)
        except ProduktNichtGefundenError as fehler:
            raise HTTPException(status_code=404, detail=str(fehler)) from fehler

        bestellung.hinzufuegen(artikel, position.menge)

    bestellung.abschliessen()
    bestellungen[bestellung.bestellnummer] = bestellung
    return bestellung_als_dict(bestellung)