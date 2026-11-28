
from fastapi.testclient import TestClient
from bestelo import api
import pytest
from pathlib import Path
from bestelo.kunden import Geschaeftskunde
from bestelo.repository import KundenRepository

@pytest.fixture
def client(tmp_path: Path, monkeypatch)->TestClient:
   """Wir erstellen hier für den Ben für alle Test ein Repository"""
   repository=KundenRepository(tmp_path/"kunden.json")

   ben=Geschaeftskunde(1002, "Ben Schmidt", "ben@schmidt-it.de", "Schmidt IT GmbH", "DE123456789", 30)
   repository.hinzufuegen(ben)

   monkeypatch.setattr(api, "kunden", repository)
   monkeypatch.setattr(api, "bestellungen", {})
   client=TestClient(api.app)
   return client

def test_produkte_anzeigen(client)->None:
    """Wir prüfen wir ob die 6 Produkte und die einzelnen Angaben zum Kaffe stimmen"""
    antwort=client.get("/produkte")
    assert antwort.status_code==200

    produkte=antwort.json()
    assert len(produkte)==6

    kaffee=produkte[0]
    assert len(kaffee)== 5
    assert kaffee["artikelnummer"]== "P-1001"
    assert kaffee["bezeichnung"]== "Kaffeebohnen 500 g"
    assert kaffee["kategorie"]== "Lebensmittel"
    assert kaffee["nettopreis"]== 8.90
    assert kaffee["bruttopreis"]== 9.52

def test_kunde_unbekannt(client)->None:
    """Wir schauen wir, das der StatusCode und der Fehlertext vom Kunde (4711) zusammenpasst"""
    antwort=client.get("/kunden/4711")
    assert antwort.status_code==404

    fehlermeldung=antwort.json()
    assert len(fehlermeldung)==1
    assert fehlermeldung["detail"]=="Kunde 4711 nicht gefunden"

def test_kunde_anzeigen(client)->None:
    """Hier schauen wir ob der Kunde (1002) die Schmidt IT GmbH ist"""
    antwort=client.get("/kunden/1002")
    assert antwort.status_code==200

    kunde=antwort.json()
    assert kunde["kundennummer"]==1002
    assert kunde["name"]=="Ben Schmidt"
    assert kunde["firmenname"]=="Schmidt IT GmbH"

def test_kunde_ohne_geburtsjahr(client)->None:
    """Hier schauen wir, das unsere API auch wirklich Personen ohne Geburtsjahr ablehnt oder eben nicht"""
    antwort=client.get("/kunden")
    assert antwort.status_code==200
    kunden_vorher=antwort.json()

    neuer_kunde={ "kundennummer": 1004, "name": "Mia Sommer", "email": "mia@example.com"}
    antwort=client.post("/kunden", json=neuer_kunde)
    assert antwort.status_code==422

    antwort=client.get("/kunden")
    assert antwort.status_code==200
    assert antwort.json()==kunden_vorher

def test_bestellung_anlegen_und_holen(client)->None:
    """Hier schauen wir, das Bens Bestellung so aussieht wie es ausshene sollte (3malKaffee und 6Mineralswasser)"""
    eingabe={ "kundennummer":1002, "positionen": [{"artikelnummer": "P-1001", "menge": 3}, {"artikelnummer": "P-1002", "menge": 6},],}
    antwort=client.post("/bestellungen", json=eingabe)
    assert antwort.status_code==201
 
    bestellung=antwort.json()
    assert bestellung["kundennummer"]==1002
    assert bestellung["status"]=="abgeschlossen"
    assert len(bestellung["positionen"])==2
    assert bestellung["netto_summe"]==71.70
    assert bestellung["rabatt_betrag"]==2.15
    assert bestellung["mwst_betrag"]==10.11
    assert bestellung["brutto_summe"]==79.66

    bestellnummer=bestellung["bestellnummer"]
    antwort=client.get(f"/bestellungen/{bestellnummer}")
    assert antwort.status_code==200
    assert antwort.json()==bestellung

def test_kunde_anlegen_und_speichern(client, tmp_path: Path)->None:
    """Hier schauen wir, ob Mia gespeichert wird und die doppelte Nummer erkannt wird"""
    neuer_kunde={"kundennummer": 1004, "name": "Mia Sommer", "email": "mia@example.com", "geburtsjahr":2000}

    antwort=client.post("/kunden", json=neuer_kunde)
    assert antwort.status_code==201
    mia=antwort.json()
    assert mia["kundennummer"]==1004
    assert mia["name"]=="Mia Sommer"
    assert mia["stammkunde"] is False

    antwort=client.get("/kunden")
    assert antwort.status_code==200
    assert len(antwort.json())==2

    repository=KundenRepository(tmp_path/"kunden.json")
    assert repository.laden()==2
    assert repository.holen(1004).als_dict()==mia

    antwort=client.post("/kunden", json=neuer_kunde)
    assert antwort.status_code==409
