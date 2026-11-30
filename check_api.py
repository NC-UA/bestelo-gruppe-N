""" Dieser Code soll ausgeführt werden, um zu prüfen, ob api.py korrekt läuft"""

from fastapi.testclient import TestClient
from bestelo.api import app
 
client = TestClient(app)
antwort = client.get("/kunden/1002")
print(antwort.status_code, antwort.json()["firmenname"])
print(client.get("/kunden/4711").json())
 
antwort = client.post("/bestellungen", json={
    "kundennummer": 1002,
    "positionen": [{"artikelnummer": "P-1001", "menge": 3},
                   {"artikelnummer": "P-1002", "menge": 6}]})
daten = antwort.json()
print(antwort.status_code, daten["bestellnummer"], daten["status"], daten["brutto_summe"])
 
antwort = client.post("/bestellungen", json={"kundennummer": 1002, "positionen": []})
print(antwort.status_code)


"""Erwartete Ausgabe:
200 Schmidt IT GmbH
{'detail': 'Kunde 4711 nicht gefunden'}
201 B-0001 abgeschlossen 79.66
422 """