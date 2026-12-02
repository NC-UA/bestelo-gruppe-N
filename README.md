# Projekt-Bestelo

**Gruppe 1**

## Projektbeschreibung

Bestelo ist ein Shopsystem, das mit Python entwickelt wird.

Das Programm verwaltet verschiedene Kundentypen, Produkte und Bestellungen. Dabei werden je nach Kundentyp unterschiedliche Rabatte sowie die Mehrwertsteuer berücksichtigt. Außerdem können Produkte aus einer CSV-Datei eingelesen werden.

Ziel ist es, die Programmierung in Python praktisch anzuwenden und die Funktionen mithilfe von pytest zu überprüfen.

## Team
| Name |GitHub-Name | Aufgabe | Verantwortung |
|---|---|---|---|
| Nazar Chaika | NC-UA| Person 1 | Kunde und Privatkunde; Teamleitung; Phase 2: Rabattregeln und api.py
| Karen Johanna Cosic | karco96 |Person 2 | Geschaeftskunde, Verein, UML-Diagramm und README, Phase 2: Zahlungsmittel mit zugehörigen Tests; Aktualisierung der README, UML-Diagramme, API-Dokumentation und KI-Log |
| Elliot Keil | Elliot-Joshua | Person 3 | Produkt und CSV-Datei,Phase 2: Fehlerhierachie, Warenkorb und Umsetzung der Kür
| Lucca Kloiber | Kloiber | Person 4 | Bestellposition, Bestellung und Integrationstests,Phase 2: Speicherung und API-Test

## UML-Klassendiagramm

```mermaid
classDiagram
    class Kunde {
        +kundennummer: int
        +name: str
        +email: str
        +begruessung() str
        +rabattsatz() float
        +ist_gueltige_email() bool
        +__init__() 
        +__str__() str
        +__repr__() str
        +__eq__() bool
        +als_dict() dict 

    }

    class Privatkunde {
        +geburtsjahr: int
        +stammkunde: bool
        +alter() int
        +__init__()
        +rabattsatz() float
        +als_dict() dict

    }

    Kunde <|-- Privatkunde

    class Geschaeftskunde {
        +firmenname: str
        +ust_id: str
        +zahlungsziel_tage: int
        +begruessung() str
        +rabattsatz() float
        +__str__() str
        +__init__()
        +als_dict() dict
    }
    Kunde <|-- Geschaeftskunde

    class Verein {
        +registernummer: str
        +gemeinnuetzig: bool
        +begruessung() str
        +rabattsatz() float 
        +__init__()
        +als_dict() dict
    }
    Kunde <|-- Verein 

    class Produkt{
        +KATEGORIEN: tuple
        +ERMAESSIGTE_KATEGORIEN: tuple
        +MWST_ERMAESSIGT: float
        +MWST_REGULAER: float
        +artikelnummer: str
        +bezeichnung: str
        +nettopreis: float
        +kategorie: str
        +mwst_satz: float
        +bruttopreis: float
        +__init__()
        +aus_csv_zeile() Produkt
        +aus_csv_datei() list
        +__str__() str
        +__repr__() str
        +__eq__() bool
        +__hash__() int
        +__lt__() bool
    }

    class Bestellposition {
        +produkt: Produkt
        +menge: int
        +netto: float
        +mwst: float
        +brutto: float
        +__init__()
        +__str__() str

    }
    class Bestellung{
        -_naechste_nummer: int
        +bestellnummer: str
        +kunde: Kunde
        +status: str
        +positionen: list
        +netto_summe: float
        +rabatt_betrag: float
        +netto_nach_rabatt: float 
        +mwst_betrag: float
        +brutto_summe: float
        +rabattregel: Rabattregel
        +stueckzahl: int
        +rabattsatz: float
        +__init__()
        +hinzufuegen() None
        +abschliessen() None
        +__len__() int
        +__str__() str
        +bezahlen(zahlungsmittel) str

    }

    class Rabattregel {
        <<abstract>>
        +rabattsatz(bestellung) float
        +beschreibung() str
        +rabatt_betrag(bestellung) float
    }

    class KundenRabatt {
        +rabattsatz(bestellung) float
        +beschreibung() str
    }
    class Mengenrabatt {
        +ab_stueck: int
        +satz: float
        +__init__(ab_stueck, satz)
        +rabattsatz(bestellung) float
        +beschreibung() str
    }
     class BesterRabatt {
        +regeln: list
        +__init__(regeln)
        +rabattsatz(bestellung) float
        +beschreibung() str
    }

    class Zahlungsmittel {
        <<Protocol>>
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }

    class Rechnung {
        +HOECHSTBETRAG: float
        +zahlungsziel_tage: int
        +__init__()
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }

    class Kreditkarte {
        +GEBUEHRENSATZ: float
        +karteninhaber: str
        -_nummer: str
        +maskiert: str
        +__init__()
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }

    class Warenkorb {
        -_artikel: dict
        +stueckzahl: int
        +netto: float
        +__init__()
        +hinzufuegen(produkt, menge) None
        +entfernen(produkt) None
        +__len__() int
        +__contains__(produkt) bool
        +__iter__() Iterator
        +bestellen(kunde, rabattregel) Bestellung
    }

    class KundenRepository {
        +__init__(pfad)
        +hinzufuegen(kunde) None
        +holen(kundennummer) Kunde
        +alle() list
        +naechste_kundennummer() int
        +__len__() int
        +__contains__(kundennummer) bool
        +sichern() None
        +laden() int
    }
     class Sortiment {
        +aus_csv(pfad) Sortiment
        +holen(artikelnummer) Produkt
        +alle() list
        +__len__() int
        +__iter__() Iterator
    }

    Zahlungsmittel <|.. Rechnung
    Zahlungsmittel <|.. Kreditkarte

    Bestellung "0..*" -->"1" Kunde : kunde
    Bestellung "1" *-- "0..*" Bestellposition : positionen
    Bestellposition --> Produkt : produkt 
    Bestellung ..> Zahlungsmittel : bezahlen
    Bestellung --> Rabattregel : rabattregel
    Rabattregel <|-- KundenRabatt
    Rabattregel <|-- Mengenrabatt
    Rabattregel <|-- BesterRabatt
    BesterRabatt o-- Rabattregel : regeln
    Warenkorb ..> Bestellung : bestellen
    KundenRepository "1" o-- "0..*" Kunde : kunden
    Sortiment "1" o-- "0..*" Produkt : produkte

```
## Fehlerhierarchie (Phase 2)

```mermaid
classDiagram
    class Exception
    class BesteloError

    class KundeNichtGefundenError
    class KundeExistiertBereitsError
    class ProduktNichtGefundenError
    class BestellstatusError
    class WarenkorbLeerError
    class ZahlungAbgelehntError
    class DatenfehlerError

    BesteloError <|-- KundeNichtGefundenError
    BesteloError <|-- KundeExistiertBereitsError
    BesteloError <|-- ProduktNichtGefundenError
    BesteloError <|-- BestellstatusError
    BesteloError <|-- WarenkorbLeerError
    BesteloError <|-- ZahlungAbgelehntError
    BesteloError <|-- DatenfehlerError
    Exception <|-- BesteloError
```

## So wird das Projekt gestartet 

Für die Ausführung des Projekts wird eine Python-Installation ab Version 3.10 benötigt. Die erforderlichen Pakete werden über die Datei requirements.txt installiert.

Die folgenden Befehle werden im Terminal im Hauptverzeichnis des Projekts ausgeführt.

1. Benötigte Pakete installieren:

python -m pip install -r requirements.txt

2. Anwendung starten:

python -m bestelo

3. Automatisierte Tests ausführen:

python -m pytest

4. Web-API starten:

uvicorn bestelo.api:app

Nach dem Start der Web-API kann die automatische API-Dokumentation im Browser unter http://127.0.0.1:8000/docs aufgerufen werden.

## Vereinsshop starten (Kür)

Die grafische Benutzeroberfläche des Vereinsshops wird mit Streamlit gestartet.

Dazu im Hauptverzeichnis des Projekts folgenden Befehl ausführen:

```bash

python -m streamlit run app.py

```

Anschließend öffnet sich die Benutzeroberfläche im Browser, normalerweise unter http://localhost:8501.

Die Kür-Tests können separat mit folgendem Befehl ausgeführt werden:

python -m pytest tests/kuer

## API-Endpunkte

| Methode | API-Endpunkt | Beschreibung |
|---|---|---|
| GET | `/produkte` | Gibt alle verfügbaren Produkte zurück. |
| GET | `/kunden` | Zeigt alle gespeicherten Kunden an. |
| GET | `/kunden/{kundennummer}` | Gibt einen bestimmten Kunden anhand seiner Kundennummer zurück. |
| POST | `/kunden` | Legt einen neuen Privatkunden an. |
| POST | `/bestellungen` | Erstellt eine neue Bestellung. |
| GET | `/bestellungen/{bestellnummer}` | Ruft eine bestimmte Bestellung anhand ihrer Bestellnummer ab. |

## Ideen für Phase 2

Spendenfunktion: Kunden könnten beim Abschluss einer Bestellung freiwillig einen zusätzlichen Betrag an einen gemeinnützigen Verein spenden.
Bestellhistorie: Kunden könnten ihre bisherigen Bestellungen einsehen und Produkte erneut bestellen.
Gemeinsame Bestellungen: Mehrere Vereinsmitglieder könnten Produkte zusammen bestellen, sodass größere Sammelbestellungen einfacher organisiert werden können.
Spezialisierung auf einen Vereinsshop: Das Shopsystem könnte für Sport- oder Kulturvereine erweitert werden, beispielsweise für den Verkauf von Vereinskleidung und Zubehör

## Kür – Unser Vereinsshop

Im Rahmen der zweiten Projektphase wurde Bestelo zu einem Vereinsshop erweitert. Ziel ist es, gemeinsame Bestellungen von Vereinsmitgliedern zu ermöglichen.

Mehrere Mitglieder können ihre gewünschten Produkte aus einem eigenen Vereinssortiment auswählen. Die Wünsche werden zu einer Sammelbestellung zusammengefasst, die der Verein mit Vereinsrabatt bezahlt. Anschließend werden die Kosten auf die beteiligten Mitglieder verteilt.

Zusätzlich können Mitglieder freiwillig ihren Zahlungsbetrag auf den nächsten vollen Euro aufrunden und die Differenz an die Jugendabteilung spenden.

Die Bedienung erfolgt über eine grafische Benutzeroberfläche mit Streamlit. Für die Bezahlung werden die Zahlungsmittel Rechnung und Kreditkarte aus dem Pflicht-Kern verwendet.

## KI-Log – Einsatz von Claude

Für die Umsetzung der Kür in Phase 2 wurde die KI-Anwendung Claude eingesetzt. Als Grundlage dienten die Aufgabenbeschreibungen beider Projektphasen sowie die gemeinsam erarbeiteten Ideen unserer Gruppe.

Die technische Umsetzung der Kür wurde von einem Teammitglied betreut, das die Anforderungen an Claude übermittelte. Der gesamte Programmcode der Kür wurde von Claude generiert. Auch bei späteren Erweiterungen und Fehlerbehebungen wurde Claude eingesetzt.

1. Vereinsshop und Benutzeroberfläche

Prompt-Idee: Umsetzung unserer Kür-Ideen als möglichst einfaches und verständliches Shopsystem mit grafischer Benutzeroberfläche und eigenen Beispielartikeln.

Übernommen: Der von Claude generierte Code für den Vereinsshop und die Benutzeroberfläche.

Geändert: Aufgrund eines Problems mit der Bibliothek pyarrow unter Windows wurde st.dataframe durch Markdown-Tabellen ersetzt.

Gelernt: Bei der Entwicklung einer Benutzeroberfläche müssen auch die verwendeten Bibliotheken und ihre Kompatibilität berücksichtigt werden.

2. Spendenfunktion und gemeinsame Bestellungen

Prompt-Idee: Ergänzung einer Spendenfunktion sowie der Möglichkeit, dass mehrere Vereinsmitglieder an gemeinsamen Bestellungen teilnehmen und sich an den Zahlungen beteiligen können.

Übernommen: Die von Claude generierte Umsetzung dieser Funktionen.

Geändert: Die Spendenfunktion wurde auf unsere Anforderung hin als freiwillige Auswahlmöglichkeit gestaltet.

Gelernt: Zusätzliche Funktionen müssen klar definiert werden, damit beispielsweise freiwillige Spenden nicht automatisch verpflichtend werden.


3. Kreditkartenzahlung in der Benutzeroberfläche

Prompt-Idee: Ergänzung der Kreditkartenzahlung in der grafischen Benutzeroberfläche (app.py).

Übernommen: Die von Claude generierte Einbindung der bereits vorhandenen Kreditkartenzahlung.

Geändert: Die Auswahlmöglichkeit zur Kreditkartenzahlung wurde nachträglich ergänzt, nachdem ihr Fehlen aufgefallen war.

Gelernt: Bereits vorhandene Funktionen des Pflicht-Kerns müssen bei der Entwicklung der Benutzeroberfläche berücksichtigt und richtig eingebunden werden.

4. Technische Fehlerbehebung

Während der Umsetzung traten mehrere technische Probleme auf, bei deren Lösung Claude eingesetzt wurde.

Dateifehler: Die Datei sortiment_verein.csv konnte zunächst nicht gefunden werden. Sie wurde in das Verzeichnis bestelo/daten/ verschoben. Eine Änderung am Programmcode war hierfür nicht notwendig.

Importfehler: Nach dem Verschieben der Kür-Dateien in das Verzeichnis kuer/ wurden die Importpfade auf bestelo.kuer.… angepasst.

Testprobleme: Aufgrund von Zeitüberschreitungen wurde die Einstellung default_timeout auf 30 gesetzt.

Gelernt: Die richtige Ordnerstruktur, korrekte Importpfade und passende Testeinstellungen sind wichtig für das Zusammenspiel der Programmteile.

5. Überprüfung und Verantwortlichkeit

KI-Umsetzung betreut von: Elliot Keil

Überprüfung/Review: Gesamte Projektgruppe (Nazar Chaika, Karen Johanna Cosic, Elliot Keil und Lucca Kloiber)

Testergebnisse: Die Benutzeroberfläche und die Kür-Funktionen wurden manuell getestet. Der Vereinsshop, die freiwillige Spendenfunktion, gemeinsame Bestellungen und die Auswahl der Kreditkartenzahlung funktionierten bei der Überprüfung.
